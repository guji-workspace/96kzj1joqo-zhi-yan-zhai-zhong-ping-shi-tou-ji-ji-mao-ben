import json, glob, re, pickle, random, numpy as np, cv2, torch, torch.nn as nn, torch.nn.functional as F
random.seed(0); np.random.seed(0); torch.manual_seed(0)
cols = json.load(open('run/cols.json', encoding='utf-8'))
LAB = """2:540 3:540 6:140 17:390,440 18:510 22:40 24:735 29:860 30:80 32:50,190 33:425,575 34:100 35:80,220,280,410 36:130,800
37:180,210 38:110,150 40:330 41:825 46:660 48:140 49:730 50:220 51:90,160,670 52:700 54:510,590 55:690 56:130,560 57:865 58:370,705
59:690 60:90 65:60 66:790 67:520 68:500,660 69:130,350 71:780 72:40,100 75:510,770 76:620,820 78:30,100 80:470 82:870 83:30,120,230
84:390,830 86:270 87:420 88:540 89:680 91:600,650,870 93:800 94:100"""
lab = {int(a): [int(v) for v in b.split(',')] for a, b in (x.split(':') for x in LAB.split())}
IGN = {43: (640, 920), 44: (0, 130)}
test_pages = {r['page'] for r in cols}
W = 80
def pad(im):
    o = np.zeros((im.shape[0], W), np.uint8); ink = (im < 128).astype(np.uint8)[:, :W]; o[:, :ink.shape[1]] = ink; return o
train = [pad(cv2.imread(f, 0)) for f in sorted(glob.glob('ws/cache/hlm1/column_image/*.png')) if int(re.search(r'p(\d+)c', f)[1]) not in test_pages]
cells = pickle.load(open('run/cells.pkl', 'rb'))
glyphs = []
for k, v in cells.items():
    if int(k.split('-')[0]) in test_pages: continue
    for c in v:
        ys, xs = np.nonzero(c < 128)
        if len(xs) > 80 and ys.max()-ys.min() > 14 and xs.max()-xs.min() > 14: glyphs.append((c[ys.min():ys.max()+1, xs.min():xs.max()+1] < 128).astype(np.uint8))
print(len(train), 'cols', len(glyphs), 'glyphs', flush=True)
import collections, os
POS = collections.defaultdict(list); NEG = collections.defaultdict(list); UNK = collections.defaultdict(list)
key = lambda f: os.path.basename(f)
for f, b in json.load(open('run/pos.json')): POS[key(f)].append(b)
for i, (f, b) in enumerate(json.load(open('run/cand.json'))):
    if i >= 600: UNK[key(f)].append(b)
allf = [f for f in sorted(glob.glob('ws/cache/hlm1/column_image/*.png')) if int(re.search(r'p(\d+)c', f)[1]) not in test_pages]
real = []
for f, t in zip(allf, train):
    m = np.zeros_like(t); v = np.ones_like(t)
    for b in POS[key(f)]: m[b[1]:b[3], b[0]:b[2]] = t[b[1]:b[3], b[0]:b[2]]
    for b in UNK[key(f)]: v[b[1]:b[3], b[0]:b[2]] = 0
    real.append((t, m, v, [(b[1]+b[3])//2 for b in POS[key(f)]]))
withpos = [r for r in real if r[3]]
def rsample():
    t, m, v, ys = random.choice(withpos if random.random() < .7 else real); H = 256
    y = (random.choice(ys) - random.randint(30, 226)) if ys else random.randint(0, t.shape[0]-H)
    y = max(0, min(t.shape[0]-H, y)); dx = random.randint(-4, 4); sy = random.uniform(.9, 1.1)
    out = []
    for a in (t, m, v):
        c = a[y:y+H].copy(); c = np.pad(c, ((0, H-c.shape[0]), (0, 0)))
        M = np.float32([[1, 0, dx], [0, sy, 128*(1-sy)]]); out.append(cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_NEAREST))
    return tuple(out)
def sample():
    im = random.choice(train); H = 256; y = random.randint(0, max(0, im.shape[0]-H))
    x = im[y:y+H].copy(); x = np.pad(x, ((0, H-x.shape[0]), (0, 0))); m = np.zeros_like(x)
    xs = np.nonzero(x.sum(0) > 2)[0]; right = int(np.percentile(np.nonzero(x)[1], 92)) if x.sum() > 50 else 45
    for _ in range(random.choice([0, 1, 1, 2, 2, 3])):
        sc = random.uniform(.36, .6); yy = random.randint(0, H-60)
        xx = min(W-14, max(20, right - random.randint(-6, 14)))
        for n in range(random.choice([1, 1, 1, 2, 2, 3, 5])):
            g = random.choice(glyphs); g = cv2.resize(g*255, None, fx=sc, fy=sc*random.uniform(.85, 1.1), interpolation=cv2.INTER_AREA)
            g = (g > random.randint(70, 140)).astype(np.uint8)
            h, w = g.shape; w = min(w, W-xx)
            if yy+h >= H or w < 5: break
            x[yy:yy+h, xx:xx+w] |= g[:, :w]; m[yy:yy+h, xx:xx+w] |= g[:, :w]; yy += h + random.randint(0, 3)
        if random.random() < .4:
            p0 = (max(0, xx - random.randint(2, 10)), min(H-1, yy + random.randint(0, 14))); p1 = (min(W-1, xx+random.randint(0, 5)), max(0, yy - random.randint(8, 30)))
            cv2.line(x, p0, p1, 1, 1)
    return x, m
def blk(i, o): return nn.Sequential(nn.Conv2d(i, o, 3, 1, 1), nn.BatchNorm2d(o), nn.ReLU(), nn.Conv2d(o, o, 3, 1, 1), nn.BatchNorm2d(o), nn.ReLU())
class U(nn.Module):
    def __init__(s):
        super().__init__(); c = [24, 48, 96, 192]
        s.d = nn.ModuleList([blk(1, c[0]), blk(c[0], c[1]), blk(c[1], c[2]), blk(c[2], c[3])])
        s.u = nn.ModuleList([blk(c[3]+c[2], c[2]), blk(c[2]+c[1], c[1]), blk(c[1]+c[0], c[0])]); s.o = nn.Conv2d(c[0], 1, 1)
    def forward(s, x):
        f = []
        for i, d in enumerate(s.d):
            x = d(F.max_pool2d(x, 2) if i else x); f.append(x)
        for u, skip in zip(s.u, f[-2::-1]): x = u(torch.cat([F.interpolate(x, skip.shape[-2:]), skip], 1))
        return s.o(x)
net = U().cuda(); opt = torch.optim.AdamW(net.parameters(), 1e-3); N = 3000
sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=N)
pool = [sample() for _ in range(30000)]
for it in range(N):
    b = [(a, mm, np.ones_like(a)) for a, mm in random.sample(pool, 24)] + [rsample() for _ in range(24)]
    V = torch.tensor(np.stack([t[2] for t in b])[:, None], dtype=torch.float32, device='cuda'); b = [t[:2] for t in b]
    x = torch.tensor(np.stack([a for a, _ in b])[:, None], dtype=torch.float32, device='cuda'); m = torch.tensor(np.stack([a for _, a in b])[:, None], dtype=torch.float32, device='cuda')
    p = net(x); w = (1 + 4*x) * V
    loss = (F.binary_cross_entropy_with_logits(p, m, reduction='none') * w).mean()
    opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    if it % 500 == 0: print(it, round(loss.item(), 4), flush=True)
torch.save(net.state_dict(), 'run/side3.pt'); net.eval()
def detect(f, thr, minpx):
    im = pad(cv2.imread(f, 0)); H = im.shape[0]; H8 = (H+7)//8*8
    x = np.pad(im, ((0, H8-H), (0, 0)))
    with torch.no_grad(): p = torch.sigmoid(net(torch.tensor(x[None, None], dtype=torch.float32, device='cuda')))[0, 0].cpu().numpy()[:H]
    mask = ((p > thr) & (im > 0)).astype(np.uint8)
    d = cv2.dilate(mask, np.ones((9, 7), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(d, 8)
    out = []
    for k in range(1, n):
        s = mask[lb == k].sum()
        if s >= minpx:
            x0, y0, w, h, _ = st[k]; out.append((int(x0), int(y0), int(x0+w), int(y0+h)))
    return out
files = [f"ws/cache/hlm1/column_image/p{r['page']:04d}c{r['col']:02d}.png" for r in cols]
total = sum(map(len, lab.values()))
for thr, minpx in ((.1, 20), (.3, 25), (.5, 25), (.5, 50), (.8, 50)):
    hit = tp = fp = 0; res = {}
    for i, f in enumerate(files):
        boxes = [b for b in detect(f, thr, minpx) if not (i in IGN and IGN[i][0] < (b[1]+b[3])/2 < IGN[i][1])]
        res[i] = boxes; got = set()
        for b in boxes:
            near = [j for j, y in enumerate(lab.get(i, [])) if b[1]-18 <= y <= b[3]+18]
            if near: tp += 1; got.update(near)
            else: fp += 1
        hit += len(got)
    print(f'thr {thr} min {minpx}: 旁改 {total} 处，找到 {hit} = {hit/total:.1%}；框 {tp+fp}，对的 {tp/(tp+fp+1e-9):.1%}', flush=True)
    json.dump(res, open(f'run/side3_{int(thr*10)}_{minpx}.json', 'w'))
