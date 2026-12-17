# 单字分类器：清晰图单字格，只用自动通过的字训练，再给待看的字打分
import json, random, numpy as np, cv2, torch, torch.nn.functional as F
from collections import Counter
from open_guji_cv.clustering.cnn_candidates import _build_net
from open_guji_cv.clustering.normalize import normalize_patch
from pos_dp import boxes_n
torch.manual_seed(0); random.seed(0); np.random.seed(0)
vote = json.load(open('run/full_vote.json', encoding='utf-8'))
test = {f"{r['page']}-{r['col']}" for r in json.load(open('run/cols.json', encoding='utf-8'))}
X, meta = [], []
for k, chars in vote.items():
    p, c = map(int, k.split('-')); name = f'p{p:04d}c{c:02d}.png'
    col = cv2.imread('ws/cache/hlm1/column_image/' + name, 0)
    g = cv2.imread(('cols_nlcraw/' if k in test else 'cols_nlc_train/') + name, 0)
    for i, (a, b) in enumerate(boxes_n(col, len(chars))):
        ya, yb = max(0, 3 * a + 24 - 6), 3 * b + 24 + 6
        cell = g[ya:yb, 12:-12]
        dark = (cell < 115).astype(np.uint8)          # 淡墨批注滤掉
        cell = np.where(dark > 0, 0, 255).astype(np.uint8)
        X.append(normalize_patch(cell, strip_lines=False)); meta.append((k, i))
X = np.stack(X); print('单字格', len(X), flush=True)
np.save('run/cell_clear.npy', X); json.dump(meta, open('run/cell_clear.json', 'w'))
ck = torch.load('D:/workplace/open-guji-cv/models/glyph_cnn_r5/best.pt', map_location='cpu', weights_only=False)
classes = list(ck['classes']); n0 = len(classes)
new = sorted({x['c'] for v in vote.values() for x in v} | {x['ref'] for v in vote.values() for x in v if x['ref']} - set(classes)); new = [c for c in new if c not in set(classes)]
classes += new; cidx = {c: i for i, c in enumerate(classes)}
def build():
    net = _build_net(n0, len(ck['comps']), n_struct=len(ck.get('struct_classes') or []), n_slot=len(ck.get('slot_labels') or []))
    net.load_state_dict(ck['state'])
    old = net.cls; net.cls = torch.nn.Linear(old.in_features, len(classes))
    with torch.no_grad():
        net.cls.weight[:n0] = old.weight; net.cls.weight[n0:] = old.weight.mean(0); net.cls.bias[:n0] = old.bias; net.cls.bias[n0:] = old.bias.mean()
    return net.cuda()
ys = [vote[k][i] for k, i in meta]
tr = [j for j, x in enumerate(ys) if x['f'] == 'ok']
data = torch.tensor(X[tr][:, None].astype(np.float32), device='cuda'); Y = torch.tensor([cidx[ys[j]['c']] for j in tr], device='cuda')
if data.max() > 1.5: data = data / 255
Xa = torch.tensor(X[:, None].astype(np.float32), device='cuda')
if Xa.max() > 1.5: Xa = Xa / 255
cnt = Counter(Y.tolist()); w = torch.tensor([cnt[v] ** -0.4 for v in Y.tolist()], device='cuda')
def aug(x):
    n = len(x)
    ang = (torch.rand(n, device='cuda') - .5) * .16; s = 1 + (torch.rand(n, 2, device='cuda') - .5) * .3; t = (torch.rand(n, 2, device='cuda') - .5) * .2
    M = torch.zeros(n, 2, 3, device='cuda')
    M[:, 0, 0] = torch.cos(ang) * s[:, 0]; M[:, 0, 1] = -torch.sin(ang); M[:, 1, 0] = torch.sin(ang); M[:, 1, 1] = torch.cos(ang) * s[:, 1]; M[:, :, 2] = t
    y = F.grid_sample(x, F.affine_grid(M, x.shape, align_corners=False), align_corners=False)
    r = torch.rand(n, device='cuda')
    y = torch.where((r < .2)[:, None, None, None], F.max_pool2d(y, 3, 1, 1), y)
    return (y > .5).float()
P = 0
for seed in (0, 1, 2):
    torch.manual_seed(seed)
    net = build(); E, bs = 14, 256; steps = len(tr) // bs
    opt = torch.optim.AdamW(net.parameters(), 4e-4, weight_decay=.05)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 6e-4, total_steps=steps * E, pct_start=.15)
    for ep in range(E):
        net.train(); perm = torch.randperm(len(tr), device='cuda'); tot = 0
        for s in range(steps):
            b = perm[s * bs:(s + 1) * bs]
            out = net(aug(data[b]))[1]
            loss = (F.cross_entropy(out, Y[b], reduction='none', label_smoothing=.05) * w[b]).sum() / w[b].sum()
            opt.zero_grad(); loss.backward(); opt.step(); sch.step(); tot += loss.item()
        print(seed, ep, round(tot / steps, 3), flush=True)
    net.eval()
    with torch.no_grad(): P = P + torch.cat([net(Xa[i:i + 512])[1].softmax(1).cpu() for i in range(0, len(Xa), 512)]) / 3
pr, ix = P.topk(5)
out = {}
for (k, i), p, j, row in zip(meta, pr.tolist(), ix.tolist(), P):
    x = vote[k][i]
    cand = {c: float(row[cidx[c]]) for c in [x['c'], x['ref'], *x['alt']] if c in cidx}
    out[f'{k}-{i}'] = dict(top=[[classes[a], round(b, 4)] for a, b in zip(j, p)], cand={c: round(v, 4) for c, v in cand.items()})
json.dump(out, open('run/cnn_clear.json', 'w', encoding='utf-8'), ensure_ascii=False)
ok = [out[f'{k}-{i}']['top'][0][0] == vote[k][i]['c'] for k, i in meta if vote[k][i]['f'] != 'ok']
print('待看字上分类器第一与投票一致', sum(ok), '/', len(ok))
