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
class LoRA(nn.Module):
    def __init__(s, base, r=8):
        super().__init__(); s.base = base
        s.a = nn.Parameter(torch.randn(r, base.in_features, device='cuda') * .01); s.b = nn.Parameter(torch.zeros(base.out_features, r, device='cuda'))
    def forward(s, x): return s.base(x) + ((x.float() @ s.a.T) @ s.b.T).to(x.dtype)
targets = [(n, m) for n, m in model.named_modules() if isinstance(m, nn.Linear) and 'visual' not in n and '.layers.' in n and 'vision' not in n and 'mlp_AR' not in n]
for n, m in targets:
    parent = model.get_submodule(n.rsplit('.', 1)[0]); setattr(parent, n.rsplit('.', 1)[1], LoRA(m))
params = [p for p in model.parameters() if p.requires_grad]
print('LoRA 层', len(targets), targets[0][0], '可训练参数', sum(p.numel() for p in params), flush=True)
kw = {"images_kwargs": {"size": {"shortest_edge": proc.image_processor.size["shortest_edge"], "longest_edge": 1280*28*28}}}
def enc(img, text=None):
    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": "OCR:"}]}]
    return proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt", processor_kwargs=kw).to('cuda')
def test(tag):
    model.eval(); out = []
    with torch.inference_mode():
        for r in cols:
            im = Image.open(f"cols_nlcraw/p{r['page']:04d}c{r['col']:02d}.png").convert('RGB')
            inp = enc(im); o = model.generate(**inp, max_new_tokens=80, do_sample=False, use_cache=True)
            out.append(proc.decode(o[0, inp['input_ids'].shape[-1]:], skip_special_tokens=True))
    score([C(t) for t in out], tag)
    json.dump(out, open(f'run/vlft_{tag}.json', 'w', encoding='utf-8'), ensure_ascii=False)
EPOCHS, ACC = 1, 4
opt = torch.optim.AdamW(params, 2e-4)
sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-4, total_steps=EPOCHS * len(data) // ACC + 2, pct_start=.1)
eos = proc.tokenizer.eos_token_id
for ep in range(EPOCHS):
    model.train(); random.shuffle(data); tot = 0; t = time.time()
    for it, (f, text, _) in enumerate(data):
        inp = enc(Image.open(f).convert('RGB'))
        ids = torch.tensor([proc.tokenizer(text, add_special_tokens=False)['input_ids'] + [eos]], device='cuda')
        n = inp['input_ids'].shape[1]
        inp['input_ids'] = torch.cat([inp['input_ids'], ids], 1); inp['attention_mask'] = torch.ones_like(inp['input_ids'])
        if 'mm_token_type_ids' in inp: inp['mm_token_type_ids'] = torch.cat([inp['mm_token_type_ids'], torch.zeros_like(ids)], 1)
        labels = inp['input_ids'].clone(); labels[:, :n] = -100
        logits = model(**inp, use_cache=False).logits; loss = torch.nn.functional.cross_entropy(logits[0, :-1].float(), labels[0, 1:], ignore_index=-100)
        (loss / ACC).backward(); tot += loss.item()
        if (it + 1) % ACC == 0:
            torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sch.step(); opt.zero_grad()
        if it % 100 == 99: print('ep', ep, it + 1, round(tot / (it + 1), 4), round(time.time() - t), 's peakMB', torch.cuda.max_memory_allocated() // 2**20, flush=True)
    test('nlc')
    torch.save({n: p.detach().cpu() for n, p in model.named_parameters() if p.requires_grad}, f'run/vl_lora_nlc.pt')
