import json, pickle, random, difflib, time, glob, torch, torch.nn as nn
from pathlib import Path
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor
exec(open('score.py', encoding='utf-8').read())
random.seed(0); torch.manual_seed(0)
MP = 'PaddlePaddle/PaddleOCR-VL-1.8'
C = lambda s: N(clean(s))
lab = {(k, i): c for k, i, c in pickle.load(open('run/pseudo2.pkl', 'rb'))}
rec = json.load(open('run/recall_v6.json', encoding='utf-8'))
hyp = json.load(open('run/selfhyp.json', encoding='utf-8'))
test_pages = {r['page'] for r in cols}
data = []
for k, h in hyp.items():
    p, c = map(int, k.split('-'))
    if p in test_pages or not h: continue
    f = Path(f'run/vlcol/_cols3x_p{p:04d}c{c:02d}.json')
    if not f.exists(): continue
    raw = json.loads(f.read_text(encoding='utf-8'))['text'].replace('</s>', '').strip()
    if not raw or abs(len(raw) - len(h)) > 3: continue
    R = rec['line10'][k]; s = list(raw); fixed = 0
    rv = [''] * len(h)
    cell = ''.join(N(h[i]) or '□' for i in range(len(h)))
    line = C(R)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, cell, line, autojunk=False).get_opcodes():
        if tag == 'equal':
            for x in range(i2 - i1): rv[i1 + x] = line[j1 + x]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ''.join(N(x) for x in raw), cell, autojunk=False).get_opcodes():
        if tag == 'replace':
            for x, y in zip(range(i1, i2), range(j1, j2)):
                if rv[y]: s[x] = h[y]; fixed += 1
    data.append((f'cols_nlc_train/p{p:04d}c{c:02d}.png', ''.join(s), fixed))
print('训练列', len(data), '其中改过的字', sum(d[2] for d in data), flush=True)
model = AutoModelForImageTextToText.from_pretrained(MP, dtype=torch.bfloat16, attn_implementation='sdpa').cuda()
proc = AutoProcessor.from_pretrained(MP)
for p in model.parameters(): p.requires_grad_(False)
kw = {"images_kwargs": {"size": {"shortest_edge": proc.image_processor.size["shortest_edge"], "longest_edge": 1280*28*28}}}
def enc(img, text=None):
    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": "OCR:"}]}]
    return proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt", processor_kwargs=kw).to('cuda')
class LoRA(nn.Module):
    def __init__(s, base, r=8):
        super().__init__(); s.base = base
        s.a = nn.Parameter(torch.randn(r, base.in_features, device='cuda') * .01); s.b = nn.Parameter(torch.zeros(base.out_features, r, device='cuda'))
    def forward(s, x): return s.base(x) + ((x.float() @ s.a.T) @ s.b.T).to(x.dtype)

vote = json.load(open('run/full_vote.json', encoding='utf-8'))
allc = sorted(tuple(map(int, k.split('-'))) for k in vote)
pages = sorted({p for p, c in allc}); fold = {p: i % 2 for i, p in enumerate(pages)}
def path_of(p, c): return ('cols_nlcraw/' if p in test_pages else 'cols_nlc_train/') + f'p{p:04d}c{c:02d}.png'
def read(keys, out, path):
    model.eval(); t = time.time()
    with torch.inference_mode():
        for n, (p, c) in enumerate(keys):
            inp = enc(Image.open(path_of(p, c)).convert('RGB'))
            o = model.generate(**inp, max_new_tokens=80, do_sample=False, use_cache=True)
            out[f'{p}-{c}'] = proc.decode(o[0, inp['input_ids'].shape[-1]:], skip_special_tokens=True)
            if n % 100 == 99 or n == len(keys) - 1:
                json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False); print(path, n + 1, len(keys), round(time.time() - t), 's', flush=True)
targets = [(n, m) for n, m in model.named_modules() if isinstance(m, nn.Linear) and 'visual' not in n and '.layers.' in n and 'vision' not in n and 'mlp_AR' not in n]
for n, m in targets:
    setattr(model.get_submodule(n.rsplit('.', 1)[0]), n.rsplit('.', 1)[1], LoRA(m))
params = [p for p in model.parameters() if p.requires_grad]
init = [p.detach().clone() for p in params]
eos = proc.tokenizer.eos_token_id
ft = {}
for k in (0, 1):
    with torch.no_grad():
        for p, v in zip(params, init): p.copy_(v)
    torch.manual_seed(k); random.seed(k)
    tr = [x for x in allc if fold[x[0]] != k]
    print('折', k, '训练列', len(tr), flush=True)
    EP = 2
    opt = torch.optim.AdamW(params, 2e-4)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-4, total_steps=EP * len(tr) // 4 + 4, pct_start=.1)
    model.train(); step = 0; t0 = time.time()
    for ep in range(EP):
        random.shuffle(tr)
        for p, c in tr:
            chars = vote[f'{p}-{c}']
            # 只监督自动通过的字；待看的字照样作为前文输入，但不算损失
            toks, keepm = [], []
            for x in chars:
                t = proc.tokenizer(x['c'], add_special_tokens=False)['input_ids']; toks += t; keepm += [x['f'] == 'ok'] * len(t)
            if not any(keepm): continue
            inp = enc(Image.open(path_of(p, c)).convert('RGB'))
            ids = torch.tensor([toks + [eos]], device='cuda'); n = inp['input_ids'].shape[1]
            inp['input_ids'] = torch.cat([inp['input_ids'], ids], 1); inp['attention_mask'] = torch.ones_like(inp['input_ids'])
            if 'mm_token_type_ids' in inp: inp['mm_token_type_ids'] = torch.cat([inp['mm_token_type_ids'], torch.zeros_like(ids)], 1)
            labels = torch.full_like(inp['input_ids'], -100)
            labels[0, n:] = torch.tensor([t if m else -100 for t, m in zip(toks, keepm)] + [eos], device='cuda')
            logits = model(**inp, use_cache=False).logits
            (torch.nn.functional.cross_entropy(logits[0, :-1].float(), labels[0, 1:], ignore_index=-100) / 4).backward()
            step += 1
            if step % 4 == 0:
                torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sch.step(); opt.zero_grad()
            if step % 200 == 0: print('  step', step, round(time.time() - t0), 's', flush=True)
    opt.zero_grad()
    torch.save({n: p.detach().cpu() for n, p in model.named_parameters() if p.requires_grad}, f'run/vl_lora_st{k}.pt')
    read([x for x in allc if fold[x[0]] == k], ft, 'run/full_st.json')
print('完成')
