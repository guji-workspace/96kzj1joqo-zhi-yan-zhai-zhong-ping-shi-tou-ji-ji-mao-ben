# 旁改框：清晰图上裁小字，大模型自由认一次，再在参校本附近的字里排序
import json, numpy as np, cv2, torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor
from pos_dp import boxes_n
exec(open('score.py', encoding='utf-8').read())
side = json.load(open('run/full_side.json')); vote = json.load(open('run/full_vote.json', encoding='utf-8'))
ti = {f"{r['page']}-{r['col']}" for r in cols}
MP = 'PaddlePaddle/PaddleOCR-VL-1.8'
model = AutoModelForImageTextToText.from_pretrained(MP, dtype=torch.bfloat16, attn_implementation='sdpa').cuda().eval()
proc = AutoProcessor.from_pretrained(MP)
kw = {"images_kwargs": {"size": {"shortest_edge": proc.image_processor.size["shortest_edge"], "longest_edge": 1280*28*28}}}
def crop(col, g, b):
    y0, y1 = max(0, b[1] - 25), min(col.shape[0], b[3] + 25)
    seg = cv2.resize(col[y0:y1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC); Y = y0 * 3 + 24; P = 40
    win = np.pad(255 - g.astype(np.float32), P)[max(0, Y):Y + seg.shape[0] + 2 * P, 24:24 + seg.shape[1] + 2 * P]
    dx = dy = 0
    if win.shape[0] >= seg.shape[0] and win.shape[1] >= seg.shape[1]:
        r = cv2.matchTemplate(win.astype(np.float32), (255 - seg).astype(np.float32), cv2.TM_CCOEFF_NORMED)
        _, _, _, (x, y) = cv2.minMaxLoc(r); dx, dy = x - P, y - P
    m = np.zeros(g.shape, np.uint8)
    nb = cv2.resize((col[b[1]:b[3], b[0]:b[2]] < 128).astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
    ox, oy = max(0, b[0] * 3 + 24 + dx), max(0, b[1] * 3 + 24 + dy)
    h, w = max(0, min(nb.shape[0], m.shape[0] - oy)), max(0, min(nb.shape[1], m.shape[1] - ox))
    m[oy:oy + h, ox:ox + w] = nb[:h, :w]
    m = cv2.dilate(m, np.ones((13, 13), np.uint8))
    out = np.where(m > 0, g, 255).astype(np.uint8)
    k, lb, st, cen = cv2.connectedComponentsWithStats((out < 215).astype(np.uint8), 8)
    xs0 = np.nonzero(out < 215)[1]
    if len(xs0):
        left, right = xs0.min(), xs0.max()
        for j in range(1, k):
            if np.percentile(out[lb == j], 30) < 95 and cen[j][0] < left + .45 * (right - left): out[lb == j] = 255
    ys, xs = np.nonzero(out < 225)
    c = np.full((60, 60), 255, np.uint8) if len(xs) < 30 else out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    lo = np.percentile(c, 3); c = np.clip((c.astype(float) - lo) * 255 / max(235 - lo, 1), 0, 255).astype(np.uint8)
    return cv2.copyMakeBorder(c, 24, 24, 24, 24, cv2.BORDER_CONSTANT, value=255)
items = []
for k, bs in side.items():
    if not bs: continue
    p, c = map(int, k.split('-')); name = f'p{p:04d}c{c:02d}.png'
    col = cv2.imread(f'ws/cache/hlm1/column_image/{name}', 0)
    g = cv2.imread(('cols_nlcraw/' if k in ti else 'cols_nlc_train/') + name, 0)
    chars = vote[k]; pos = boxes_n(col, len(chars))
    for b in sorted(bs, key=lambda b: b[1]):
        yc = (b[1] + b[3]) / 2
        at = min(range(len(pos)), key=lambda i: abs(sum(pos[i]) / 2 - yc)) if pos else 0
        im = Image.fromarray(crop(col, g, b)).convert('RGB')
        inp = proc.apply_chat_template([{"role": "user", "content": [{"type": "image", "image": im}, {"type": "text", "text": "OCR:"}]}], add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt", processor_kwargs=kw).to('cuda')
        n0 = inp['input_ids'].shape[1]
        ref = ''.join(x['ref'] for x in chars[max(0, at - 3):at + 4])
        cands = sorted({ref[a:a + l] for l in (1, 2) for a in range(len(ref) - l + 1)})
        with torch.inference_mode():
            o = model.generate(**inp, max_new_tokens=10, do_sample=False)
            free = clean(proc.decode(o[0, n0:], skip_special_tokens=True))
            scored = []
            for cd in cands:
                ids = torch.tensor([proc.tokenizer(cd, add_special_tokens=False)['input_ids'] + [proc.tokenizer.eos_token_id]], device='cuda')
                x = dict(inp); x['input_ids'] = torch.cat([inp['input_ids'], ids], 1); x['attention_mask'] = torch.ones_like(x['input_ids'])
                if 'mm_token_type_ids' in x: x['mm_token_type_ids'] = torch.cat([inp['mm_token_type_ids'], torch.zeros_like(ids)], 1)
                lp = torch.log_softmax(model(**x, use_cache=False).logits[0, n0 - 1:-1].float(), -1)
                scored.append((float(lp.gather(1, ids[0, :, None]).mean()), cd))
        scored.sort(reverse=True)
        items.append(dict(key=k, box=b, at=at, free=free, cands=[cd for _, cd in scored[:4]]))
        cv2.imwrite(f'run/sidec/{len(items) - 1:03d}.png', np.array(im.convert('L')))
        if len(items) % 50 == 0: print(len(items), flush=True)
json.dump(items, open('run/full_side_cands.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('旁改条目', len(items))
