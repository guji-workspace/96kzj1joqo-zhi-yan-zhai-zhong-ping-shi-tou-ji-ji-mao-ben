# 全册投票分流：图像三路（现图大模型、清晰图大模型、清晰图微调版）＋参校本
import json, glob, re, difflib, sys
from collections import Counter
exec(open('score.py', encoding='utf-8').read())
def keep(s):   # 保留原字形，只去掉标点和非汉字
    return clean(s.replace('</s>', ''))
def Ns(s):     # 逐字归一，保证和原字一一对应
    return ''.join((N(c) or c)[0] for c in s)
keys = sorted((tuple(map(int, re.search(r'p(\d+)c(\d+)', f).groups())) for f in glob.glob('ws/cache/hlm1/column_image/*.png')))
keys = [f'{p}-{c}' for p, c in keys]
test = [f"{r['page']}-{r['col']}" for r in cols]; ti = {k: i for i, k in enumerate(test)}
load = lambda f: json.load(open(f, encoding='utf-8'))
def vlc(k):
    p, c = map(int, k.split('-'))
    return load(f'run/vlcol/_cols3x_p{p:04d}c{c:02d}.json')['text']
base, ft = load('run/full_nlcbase.json'), load('run/full_nlcft.json')
tb, tf = load('run/nlc_清晰图-原灰度.json'), load('run/vlft_nlc.json')
raw = {k: dict(cur=keep(vlc(k)), clr=keep(tb[ti[k]] if k in ti else base[k]), ft=keep(tf[ti[k]] if k in ti else ft[k])) for k in keys}
def project(b, o):   # o 的字投到 b 的位置上，返回下标
    out = [None] * len(b)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, b, o, autojunk=False).get_opcodes():
        if tag in ('equal', 'replace'):
            for x in range(min(i2 - i1, j2 - j1)): out[i1 + x] = j1 + x
    return out
W = dict(ft=1.6, clr=1.2, cur=1.0)
def vote(k, ref_at=None, wref=1.0):
    r = raw[k]; b = Ns(r['cur']); P = {n: project(b, Ns(r[n])) for n in r}; out = []
    for i in range(len(b)):
        got = {n: r[n][P[n][i]] for n in r if P[n][i] is not None}
        v = Counter()
        for n, ch in got.items(): v[Ns(ch)] += W[n]
        if ref_at and ref_at[i]: v[Ns(ref_at[i])] += wref
        top = max(v.items(), key=lambda kv: (kv[1], kv[0] == Ns(got.get('ft', ' '))))[0]
        img = [n for n in ('ft', 'clr', 'cur') if n in got and Ns(got[n]) == top]
        ch = got[img[0]] if img else ref_at[i]
        out.append(dict(c=ch, img=img, got=got, top=top))
    return out
# 参校本对齐：先用图像投票的全文对回一到回四
R = reftext(); NR = Ns(R)
first = {k: vote(k) for k in keys}
flat = ''.join(x['top'] for k in keys for x in first[k])
amap_ = project(flat, NR)
o = 0; refat = {}
for k in keys:
    n = len(first[k]); refat[k] = [R[j] if j is not None else '' for j in amap_[o:o + n]]; o += n
res = {}
for k in keys:
    v = vote(k, refat[k]); chars = []
    for x, rc in zip(v, refat[k]):
        same = rc and Ns(rc) == x['top']
        n = len(x['img'])
        agree_all = n == len(x['got']) == 3
        if same and 'ft' in x['img'] and n >= 2: f = 'ok'
        elif agree_all and not same: f = '异'      # 三路图像一致而参校本不同：异文或俗字
        else: f = '疑'
        chars.append(dict(c=x['c'], f=f, ref=rc, alt=sorted({ch for ch in list(x['got'].values()) + [rc] if ch and Ns(ch) != x['top']})))
    res[k] = chars
json.dump(res, open('run/full_vote.json', 'w', encoding='utf-8'), ensure_ascii=False)
tot = sum(map(len, res.values())); cnt = Counter(x['f'] for v in res.values() for x in v)
print('全册', len(res), '列', tot, '字；', dict(cnt), f"需人看 {1 - cnt['ok'] / tot:.1%}")
# 10 页考卷上核对同一套做法
hyps = [''.join(Ns(x['c']) for x in res[k]) for k in test]
score(hyps, '全册做法·考卷 95 列')
stat = Counter(); wrong = Counter()
for ci, k in enumerate(test):
    g = GOLD[ci]; h = hyps[ci]; gm = project(h, ''.join(x[0] for x in g))
    for i, x in enumerate(res[k]):
        stat[x['f']] += 1; wrong[x['f']] += gm[i] is None or (h[i] not in g[gm[i]] and '*' not in g[gm[i]])
for f in stat: print(f'  {f}: {stat[f]} 字，其中错 {wrong[f]} = {wrong[f]/stat[f]:.2%}')
