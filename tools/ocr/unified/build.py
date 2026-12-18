#!/usr/bin/env python3
"""Build unified review items + sprite sheets for 己卯本 vol1-4.
Run with: python3 -I build.py   (reads /mnt/project-files/hlm-jimao, /home/user/work/{v1a,v1b,v2cur,v2clear})
Output: /home/user/work/out/{data.json, sheets/sNN.jpg}
"""
import csv, json, os, sys, collections, hashlib
from PIL import Image, ImageDraw

P = '/mnt/project-files/hlm-jimao'
W0 = '/home/user/work'
OUT = W0 + '/out'
os.makedirs(OUT + '/sheets', exist_ok=True)
TW, TH = 360, 300          # tile size
COLS, ROWS = 4, 6          # tiles per sheet

def tsv(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))

def getD(p):
    s = open(p, encoding='utf-8').read()
    i = s.index('const D=') + 8
    d, _ = json.JSONDecoder().raw_decode(s[i:])
    return d

items = []

def add(vol, sec, col, pos, ch, ref, tier, lv, tile, extra=None):
    it = dict(vol=vol, sec=sec, col=col, pos=int(pos), ch=ch, ref=ref or '', tier=tier, lv=lv, tile=tile)
    if extra: it.update(extra)
    items.append(it)

# ---------------- v1 ----------------
D1 = getD(P + '/jimao-v1-review2/index.html')
dec1 = json.load(open(P + '/jimao-v1-wrapup/decisions_v3.json'))
def v1_img(col):
    pg, c = col.split('-')
    name = 'p%04dc%02d.jpg' % (int(pg), int(c))
    for d in ('v1a', 'v1b'):
        f = '%s/%s/img/%s' % (W0, d, name)
        if os.path.exists(f): return f
    return None
def tile_col(vol, col, pos, D, imgs, sz=None):
    return dict(kind='col', vol=vol, col=col, pos=int(pos), imgs=imgs)

for k, v in dec1.items():
    if v.get('src') in ('待人审', '字形待定'):
        col, pos = k.split('#')
        if col == '75-4': continue          # 切图是错的，见收尾说明
        ch = v.get('c') or v.get('ch')
        add(1, 'P', col, pos, ch, v.get('ref'), v.get('src'), 'pending', dict(kind='v1col', vol=1, col=col, pos=int(pos)))
for r in tsv(P + '/jimao-v1-review2/抽检A-黄格随机100.tsv'):
    add(1, 'V', r['列'], r['位(从0数,同待人审清单)'], r['终字'], r['参校字'], '黄格抽检', 'ai', dict(kind='v1col', vol=1, col=r['列'], pos=int(r['位(从0数,同待人审清单)'])), dict(orig=r['原识别字']))
for r in tsv(P + '/jimao-v1-review2/抽检B-改取参校字100.tsv'):
    add(1, 'V', r['列'], r['位(从0数,同待人审清单)'], r['终字'], r['参校字'], '改取参校字抽检', 'ai', dict(kind='v1col', vol=1, col=r['列'], pos=int(r['位(从0数,同待人审清单)'])), dict(orig=r['原识别字']))

# ---------------- v2 ----------------
D2 = getD(P + '/jimao-v2-ai/index.html')
dec2 = json.load(open(P + '/jimao-v2-ai/decisions.json'))
orig2 = collections.defaultdict(list)   # (col, orig) -> [pos]
for k, v in dec2.items():
    if '#' not in k: continue
    col, pos = k.split('#')
    if v.get('orig') is not None:
        orig2[(col, int(v['orig']))].append(int(pos))
for r in tsv(P + '/jimao-v2-ai/待人审清单.tsv'):
    col = '%s-%s' % (r['页'], r['列'])
    pos = int(r['位(从0数,按看图后的列)'])
    add(2, 'P', col, pos, r['当前字'], r['参校本'], '待人审', 'pending', dict(kind='col', vol=2, col=col, pos=pos), dict(clear=r['清晰图读']))
def v2_pos(col, o):
    L = orig2.get((col, int(o)))
    return L[0] if L else None
miss = 0
for r in tsv(P + '/jimao-v2-ai/抽检-助手看图改字100.tsv'):
    col = '%s-%s' % (r['页'], r['列']); pos = v2_pos(col, r['原位'])
    if pos is None: miss += 1; continue
    add(2, 'V', col, pos, r['看图后'], r['参校本'], '改字抽检', 'ai', dict(kind='col', vol=2, col=col, pos=pos), dict(orig=r['机器字']))
for r in tsv(P + '/jimao-v2-ai/抽检-助手看图确认100.tsv'):
    col = '%s-%s' % (r['页'], r['列']); pos = v2_pos(col, r['原位'])
    if pos is None: miss += 1; continue
    add(2, 'V', col, pos, r['字'], r['参校本'], '确认抽检', 'ai', dict(kind='col', vol=2, col=col, pos=pos))
for r in tsv(P + '/jimao-v2-review/抽检A-自动档随机100.tsv'):
    col = '%s-%s' % (r['页'], r['列']); pos = v2_pos(col, r['位(从0数)'])
    if pos is None: miss += 1; continue
    add(2, 'A', col, pos, r['字'], r['参校字'], '自动档抽检', 'auto', dict(kind='col', vol=2, col=col, pos=pos))
print('v2 unmapped', miss, file=sys.stderr)

# ---------------- v3 ----------------
idx3 = json.load(open(P + '/jimao-v3-review/助手看图图册/index.json'))
pan3 = json.load(open(P + '/jimao-v3-review/待审整列图册/index.json'))
led3 = json.load(open(P + '/jimao-v3-review/逐字账本.json'))
pmap = {}
for si, L in enumerate(pan3):
    for pi, c in enumerate(L): pmap[c] = (si, pi)
for r in tsv(P + '/jimao-v3-review/待人审清单.tsv'):
    col = r['列']; pos = int(r['位'])
    si, pi = pmap[col]
    add(3, 'P', col, pos, r['当前字'], r['参校本'].replace('参校:', ''), '待人审', 'pending', dict(kind='v3panel', sheet=si, panel=pi, pos=pos, n=len(led3[col])))
smap = {}
for si, L in enumerate(idx3):
    for gi, (c, p) in enumerate(L): smap[(c, p)] = (si, gi)
for r in tsv(P + '/jimao-v3-review/抽检V-助手看图随机100.tsv'):
    col = r['列']; pos = int(r['位'])
    if (col, pos) not in smap or not r['图册'].startswith('sheetsX'): continue
    # first-round sheets only; colsheets (second round) have no index -> skipped
    si, gi = smap[(col, pos)]
    if r['图册'] != 'sheetsX/%d' % si: continue
    add(3, 'V', col, pos, r['终字'], r['参校字'], '助手看图抽检', 'ai', dict(kind='v3sheet', sheet=si, gi=gi), dict(orig=r['原识别字']))

# ---------------- v4 ----------------
def v4rows(dirname, idxname, sec, tier, lv):
    rows = tsv(P + '/jimao-v4-review/' + idxname)
    cnt = collections.Counter()
    for r in rows:
        f = r['图']; gi = cnt[f]; cnt[f] += 1
        col = r['页-列']
        add(4, sec, col, r['位'], r['终字'] if r['终字'] != '?' else r['原图读'], r['参校本'], r['档'], lv,
            dict(kind='v4sheet', dir=dirname, file=f, gi=gi, rows=(7 if sec == 'P' else 5)), dict(orig=r['原图读'], clear=r['清晰图读']))
v4rows('待审图册', '待审图册_索引.tsv', 'P', '待人审', 'pending')
v4rows('抽检V-助手看图随机100', '抽检V-助手看图随机100_索引.tsv', 'V', '助手看图抽检', 'ai')
v4rows('抽检A-自动档随机100', '抽检A-自动档随机100_索引.tsv', 'A', '自动档抽检', 'auto')


# ---------------- v5 ----------------
V5 = P + '/jimao-v5-review'
dec5 = json.load(open(V5 + '/第二轮/decisions_v2.json'))
def v5cell(posstr):
    d = dec5.get(posstr) or {}
    col, pos = posstr.split('#')
    return col, int(pos), d.get('ch', ''), (d.get('r') or ''), d
def v5old(n):
    return dict(kind='v5sheet', path=V5 + '/sheets/待审图册/p%02d.png' % (n // 36), gi=n % 36)
for r in tsv(V5 + '/第二轮/待审清单_第二轮.tsv'):
    col, pos, ch, ref, d = v5cell(r['位置'])
    add(5, 'P', col, pos, ch, ref, '待人审', 'pending', v5old(int(list(r.values())[-1])), dict(orig=d.get('x', ''), clear=d.get('o', '')))
for r in tsv(V5 + '/第二轮/低把握_建议优先抽检.tsv'):
    col, pos, ch, ref, d = v5cell(r['位置'])
    add(5, 'V', col, pos, ch, ref, '低把握(优先抽检)', 'ai', v5old(int(list(r.values())[-1])), dict(orig=d.get('x', ''), clear=d.get('o', '')))
import re as _re
for fn, sec, tier, lv in (('抽检_V黄格.tsv', 'V', '黄格抽检', 'ai'), ('抽检_A三方一致.tsv', 'A', 'A三方一致抽检', 'auto'), ('抽检_B二方一致.tsv', 'A', 'B二方一致抽检', 'auto'), ('抽检_C仅AN一致.tsv', 'A', 'C仅两读一致抽检', 'auto')):
    for r in tsv(V5 + '/' + fn):
        m = _re.match(r'(\S+) 第(\d+)格', r['图册'])
        col, pos, ch, ref, d = v5cell(r['位置'])
        add(5, sec, col, pos, ch, ref, tier, lv, dict(kind='v5sheet', path=V5 + '/sheets/' + m.group(1), gi=int(m.group(2)) - 1), dict(orig=d.get('x', ''), clear=d.get('o', '')))

# ---------------- v5 夹批小字（整列）----------------
import random as _rnd
NM = json.load(open(V5 + '/夹批小字/nmeta.json'))
NT = tsv(V5 + '/夹批小字/夹批小字_三稿.tsv')
NP = tsv(V5 + '/夹批小字/夹批小字_待审.tsv')
def _txt(s): return ' / '.join(x for x in s.split('/') if x)
def note_add(k, text, sec, tier, lv):
    m = NM[k]
    ref = ''
    add(5, sec, '%d-%d' % (m['page'], m['col'] + 1), 0, _txt(text), ref, tier, lv, dict(kind='note', k=k), dict(nt=1))
pend_k = set()
for r in NP:
    k = int(r['序号']); pend_k.add(k)
    note_add(k, r['助手读法'], 'P', '夹批待人审(整列)', 'pending')
TXT = '夹批小字(/分隔各段，按图上所写)'
_ai = [r for r in NT if r['级别'] == 'ai' and r['状态'].startswith('助手看图') and int(r['序号']) not in pend_k and r[TXT].strip()]
_au = [r for r in NT if r['级别'] == 'auto']
_rg = _rnd.Random(20261217)
for r in sorted(_rg.sample(_ai, 60), key=lambda r: int(r['序号'])):
    note_add(int(r['序号']), r[TXT], 'V', '夹批看图抽检(整列)', 'ai')
for r in sorted(_rg.sample(_au, 30), key=lambda r: int(r['序号'])):
    note_add(int(r['序号']), r[TXT], 'A', '夹批机器一致抽检(整列)', 'auto')

# ---------------- tiles ----------------
cache = {}
def load(p):
    if p not in cache: cache[p] = Image.open(p).convert('L')
    return cache[p]

def fit(im):
    s = min(TW / im.width, TH / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

import pymupdf
_pdf = None
_pgcache = {}
def v1_page(pg):
    global _pdf
    if _pdf is None: _pdf = pymupdf.open(W0 + '/jimao.pdf')
    if pg not in _pgcache:
        z = 827 / 595.0
        pix = _pdf[pg].get_pixmap(matrix=pymupdf.Matrix(z, z), colorspace=pymupdf.csGRAY)
        _pgcache[pg] = Image.frombytes('L', (pix.width, pix.height), pix.samples)
        if len(_pgcache) > 6: _pgcache.pop(next(iter(_pgcache)))
    return _pgcache[pg]
_lay = {}
def v1_layout(pg):
    if pg not in _lay: _lay[pg] = json.load(open('/home/user/jimao/版面/第1册/第二步-分列/%03d_step2.json' % pg))
    return _lay[pg]
SEGBAD = set(json.load(open(W0 + '/segbad.json'))['cols'])
RS1 = {k: v for k, v in json.load(open(W0 + '/refit3_v1.json')).items() if v}
A_PAD, B_PAD = 18, 22
def v1_tile(it):
    t = it['tile']; col = t['col']; pos = t['pos']
    pg, ci = [int(x) for x in col.split('-')]
    c = D1['cols'][col]; ch = c['chars']
    if pos >= len(ch): return None
    lay = v1_layout(pg); cc = lay['cols_right_to_left'][ci - 1]
    im = v1_page(pg)
    a = lay["body"][1] - 22.5; H = 918.0
    f0, f1 = ch[pos][4]
    hs = sorted(y1 - y0 for y0, y1 in (x[4] for x in ch)); pitch = hs[len(hs) // 2] * H
    y0 = a + f0 * H; y1 = a + f1 * H; cy = (y0 + y1) / 2
    rs = RS1.get(col)
    if rs and len(rs['bd']) == len(ch) + 1:   # 12-18: ink-aligned cell boxes (refit3)
        y0, y1 = rs['bd'][pos], rs['bd'][pos + 1]; cy = (y0 + y1) / 2; pitch = rs['pitch']
    top = cy - pitch * 3.6; bot = cy + pitch * 3.6
    x0 = int(min(cc['left'])) - 8; x1 = int(max(cc['right'])) + 8
    top_i, bot_i = int(top), int(bot)
    canvas = Image.new('L', (x1 - x0, bot_i - top_i), 255)
    canvas.paste(im.crop((x0, max(top_i, 0), x1, min(bot_i, im.height))), (0, max(0, -top_i)))
    comp = canvas.convert('RGB'); d = ImageDraw.Draw(comp)
    d.rectangle((1, int(y0 - top_i), comp.width - 2, int(y1 - top_i)), outline=(220, 30, 30), width=1)
    return fit(comp.resize((comp.width * 3, comp.height * 3), Image.LANCZOS)) if False else fit(comp)

def col_tile(it):
    t = it['tile']; vol = t['vol']; col = t['col']; pos = t['pos']
    D = D1 if vol == 1 else D2
    c = D['cols'][col]; ch = c['chars']
    if pos >= len(ch): return None
    y0, y1 = ch[pos][4]
    hs = sorted(b - a for a, b in (x[4] for x in ch))
    pitch = hs[len(hs) // 2]
    cy = (y0 + y1) / 2
    win = pitch * 7.2
    top, bot = cy - win / 2, cy + win / 2
    name = c['img']
    srcs = []
    if vol == 1:
        f = v1_img(col)
        if not f: return None
        srcs.append(load(f))
    else:
        srcs.append(load('%s/v2cur/imgA/%s.jpg' % (W0, name)))
        srcs.append(load('%s/v2clear/img/%s.jpg' % (W0, name)))
    pieces = []
    for im in srcs:
        H = im.height
        crop = im.crop((0, int(top * H), im.width, int(bot * H))) if True else None
        # pad if window outside
        a = int(top * H); b = int(bot * H)
        canvas = Image.new('L', (im.width, b - a), 255)
        canvas.paste(im.crop((0, max(a, 0), im.width, min(b, H))), (0, max(0, -a)))
        pieces.append(canvas)
    w = sum(p.width for p in pieces) + 6 * (len(pieces) - 1)
    comp = Image.new('L', (w, pieces[0].height), 255)
    x = 0
    for p in pieces:
        comp.paste(p, (x, 0)); x += p.width + 6
    H0 = srcs[0].height
    ry0 = int((y0 - top) * H0); ry1 = int((y1 - top) * H0)
    comp = comp.convert('RGB')
    d = ImageDraw.Draw(comp)
    d.rectangle((1, ry0, comp.width - 2, ry1), outline=(220, 30, 30), width=3)
    return fit(comp)

def v3panel_tile(it):
    t = it['tile']
    f = P + '/jimao-v3-review/待审整列图册/c%02d.png' % t['sheet']
    im = load(f)
    pw = im.width / 6.0
    x0 = int(t['panel'] * pw); x1 = int((t['panel'] + 1) * pw)
    pitch = (1418 - 59) / float(t['n'])
    cy = 59 + (t['pos'] + 0.5) * pitch
    top = int(cy - pitch * 3.6); bot = int(cy + pitch * 3.6)
    comp = Image.new('L', (x1 - x0, bot - top), 255)
    comp.paste(im.crop((x0, max(top, 0), x1, min(bot, im.height))), (0, max(0, -top)))
    comp = comp.convert('RGB')
    d = ImageDraw.Draw(comp)
    d.rectangle((1, int(cy - pitch / 2 - top), comp.width - 2, int(cy + pitch / 2 - top)), outline=(220, 30, 30), width=3)
    return fit(comp)

def v3sheet_tile(it):
    t = it['tile']
    im = load(P + '/jimao-v3-review/助手看图图册/s%03d.png' % t['sheet'])
    gx, gy = t['gi'] % 6, t['gi'] // 6
    tw, th = im.width / 6.0, im.height / 8.0
    x0 = int(gx * tw) + 2; y0 = int(gy * th) + 26
    comp = im.crop((x0, y0, int((gx + 1) * tw) - 3, int((gy + 1) * th) - 3)).convert('RGB')
    d = ImageDraw.Draw(comp)
    d.rectangle((1, 104 - 26, comp.width - 2, 166 - 26), outline=(220, 30, 30), width=2)
    return fit(comp)

def v4sheet_tile(it):
    t = it['tile']
    im = load('%s/jimao-v4-review/%s/%s' % (P, t['dir'], t['file']))
    gx, gy = t['gi'] % 10, t['gi'] // 10
    tw = im.width / 10.0; th = im.height / float(t['rows'])
    x0 = int(gx * tw); y0 = int(gy * th)
    comp = im.crop((x0, y0, int(x0 + tw), int(y0 + th - 32)))
    return fit(comp.convert('RGB'))


def v5sheet_tile(it):
    t = it['tile']
    im = load(t['path'])
    gx, gy = t['gi'] % 6, t['gi'] // 6
    tw, th = im.width / 6.0, 248
    x0 = int(gx * tw) + 1; y0 = gy * th + 44
    comp = im.crop((x0, y0, int((gx + 1) * tw) - 1, (gy + 1) * th)).convert('RGB')
    import numpy as _np
    a = _np.array(comp)[:, :14].astype(int)
    red = ((a[:, :, 0] > 170) & (a[:, :, 1] < 90) & (a[:, :, 2] < 90)).sum(1) > 0
    ys = _np.where(red)[0]
    if len(ys) >= 2:
        d = ImageDraw.Draw(comp)
        d.rectangle((1, int(ys.min()), comp.width - 2, int(ys.max())), outline=(220, 30, 30), width=2)
    return fit(comp)


import math
sys.path.insert(0, W0)
import notegrid
NTW, NTH, NCOLS, NROWS = 780, 470, 2, 5
SPECIAL = {313, 367, 369, 401, 408, 419}
def note_tile(it):
    m = NM[it['tile']['k']]; p = m['page']
    g = notegrid.page(p)
    if p in SPECIAL:
        xa, xb = 0, 827
    else:
        x1, pt = notegrid.grid(g)
        xc = x1 - pt * m['col']; hw = 1.6 * pt
        xa, xb = int(xc - hw), int(xc + hw)
    ya, yb = int(max(0, m['y0'] - 6)), int(min(g.height, m['y1'] + 6))
    w, H = xb - xa, yb - ya
    best = None
    for k in range(1, 5):
        s_ = min(2.2, (NTW - 6 * (k - 1)) / (k * w), (NTH - 22) * k / (H + 4 * k))
        if best is None or s_ > best[0] + 1e-6: best = (s_, k)
    sc, k = best
    segh = int(math.ceil(H / k))
    sw = int(w * sc); sh = int(segh * sc)
    tile = Image.new('RGB', (NTW, NTH), (255, 255, 255)); d = ImageDraw.Draw(tile)
    for i in range(k):
        y0 = ya + i * segh; y1 = min(yb, y0 + segh)
        crop = Image.new('L', (w, segh), 255)
        sub = g.crop((max(xa, 0), y0, min(xb, g.width), y1))
        crop.paste(sub, (max(0, -xa), 0))
        crop = crop.resize((sw, sh), Image.LANCZOS).convert('RGB')
        ox = i * (sw + 6)
        tile.paste(crop, (ox, 20))
        d.text((ox + 2, 3), '第%d段' % (i + 1) if k > 1 else '', fill=(0, 0, 160))
        d.rectangle((ox, 20, ox + sw - 1, 20 + sh - 1), outline=(190, 190, 190))
        for yy in (m['y0'] + 20, m['y1'] - 20):
            if y0 <= yy <= y1:
                Y = 20 + int((yy - y0) * sc)
                d.line((ox, Y, ox + 8, Y), fill=(220, 30, 30), width=2); d.line((ox + sw - 9, Y, ox + sw - 1, Y), fill=(220, 30, 30), width=2)
    return tile

# ---- 12-18: high-res tiles for vol1 from 国图 jp2 spreads (aligned, 3x of A coords) ----
sys.path.insert(0, '/tmp/ia')
import align_hi, numpy as _np
MAP1 = {int(k): v for k, v in json.load(open(W0 + '/map_v1.json')).items() if v[1]}
HTW, HTH, HCOLS, HROWS = 400, 500, 3, 4
_nc = {}
def n_page(p):
    if p not in _nc:
        _nc.clear()
        n, idx, side = MAP1[p]
        out, inl, A = align_hi.align(p, idx, side, 3.0)
        _nc[p] = (out, inl)
    return _nc[p]
def hi_tile(it):
    t = it['tile']; col = t['col']; pos = t['pos']
    pg, ci = [int(x) for x in col.split('-')]
    if pg not in MAP1: return None
    rs = RS1.get(col)
    ch = D1['cols'][col]['chars']
    lay = v1_layout(pg); cc = lay['cols_right_to_left'][ci - 1]
    if rs and len(rs['bd']) == len(ch) + 1:
        y0, y1 = rs['bd'][pos], rs['bd'][pos + 1]; pitch = rs['pitch']
    else:
        a = lay['body'][1] - 22.5; f0, f1 = ch[pos][4]; y0 = a + f0 * 918; y1 = a + f1 * 918; pitch = 29.0
    out, inl = n_page(pg)
    if inl < 60: return None
    x0 = float(_np.median(cc['left'])); x1 = float(_np.median(cc['right'])); cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    pitch = min(max(pitch, 26.0), 34.0)
    hw, hh = 76, pitch * 3.6
    S = 3.0
    xa, xb, ya, yb = int((cx - hw) * S), int((cx + hw) * S), int((cy - hh) * S), int((cy + hh) * S)
    canvas = _np.full((yb - ya, xb - xa), 255, _np.uint8)
    sx0, sx1, sy0, sy1 = max(0, xa), min(out.shape[1], xb), max(0, ya), min(out.shape[0], yb)
    if sx1 > sx0 and sy1 > sy0: canvas[sy0 - ya:sy1 - ya, sx0 - xa:sx1 - xa] = out[sy0:sy1, sx0:sx1]
    comp = Image.fromarray(canvas).convert('RGB'); d = ImageDraw.Draw(comp)
    d.rectangle((int((x0 + 3 - (cx - hw)) * S), int((y0 - (cy - hh)) * S), int((x1 - 3 - (cx - hw)) * S), int((y1 - (cy - hh)) * S)), outline=(220, 30, 30), width=2)
    sc = min(HTW / comp.width, HTH / comp.height)
    return comp.resize((max(1, int(comp.width * sc)), max(1, int(comp.height * sc))), Image.LANCZOS)

fns = dict(note=note_tile, v5sheet=v5sheet_tile, col=col_tile, v1col=v1_tile, v3panel=v3panel_tile, v3sheet=v3sheet_tile, v4sheet=v4sheet_tile)
# v4 sheets are jpg RGB with red boxes -> load as RGB not L; handle
def load(p, _c=cache):
    if p not in _c:
        im = Image.open(p)
        _c[p] = im.convert('RGB') if ((p.endswith('.jpg') and '/jimao-v4-review/' in p) or '/jimao-v5-review/' in p) else im.convert('L')
    return _c[p]

# order: section P first (vol order), then V, then A
secord = {'P': 0, 'V': 1, 'A': 2}
items.sort(key=lambda it: (secord[it['sec']], it.get('nt', 0), it['vol'], it['col'].split('-')[0].zfill(4), it['col'].split('-')[1].zfill(3), it['pos']))
seen = set(); uniq = []
for it in items:
    key = (it['sec'], it['vol'], it['col'], it['pos'], it['tier'])
    if key in seen: continue
    seen.add(key); uniq.append(it)
items = uniq

tiles = []; ok = []
for it in items:
    try:
        im = fns[it['tile']['kind']](it)
    except Exception as e:
        print('ERR', it['vol'], it['col'], it['pos'], e, file=sys.stderr); im = None
    if im is None: continue
    tiles.append(im); ok.append(it)
    if it['vol'] == 1 and it['tile'].get('kind') == 'v1col':
        try: it['_hi'] = hi_tile(it)
        except Exception as e: print('HIERR', it['col'], it['pos'], e, file=sys.stderr); it['_hi'] = None
print('items', len(items), 'tiled', len(ok), file=sys.stderr)

per = COLS * ROWS
main = [(im, it) for im, it in zip(tiles, ok) if not it.get('nt')]
nts = [(im, it) for im, it in zip(tiles, ok) if it.get('nt')]
nsheets = (len(main) + per - 1) // per
for si in range(nsheets):
    sh = Image.new('RGB', (COLS * TW, ROWS * TH), (255, 255, 255))
    for k in range(per):
        i = si * per + k
        if i >= len(main): break
        im = main[i][0]; gx, gy = k % COLS, k // COLS
        sh.paste(im, (gx * TW + (TW - im.width) // 2, gy * TH))
    sh.save('%s/sheets/s%02d.jpg' % (OUT, si), quality=72, optimize=True)
nper = NCOLS * NROWS
for si in range((len(nts) + nper - 1) // nper):
    sh = Image.new('RGB', (NCOLS * NTW, NROWS * NTH), (255, 255, 255))
    for k in range(nper):
        i = si * nper + k
        if i >= len(nts): break
        sh.paste(nts[i][0], ((k % NCOLS) * NTW, (k // NCOLS) * NTH))
    sh.save('%s/sheets/n%02d.jpg' % (OUT, si), quality=80, optimize=True)
his = [it for it in ok if it.get('_hi') is not None]
hper = HCOLS * HROWS
for si in range((len(his) + hper - 1) // hper):
    sh = Image.new('RGB', (HCOLS * HTW, HROWS * HTH), (255, 255, 255))
    for k in range(hper):
        i = si * hper + k
        if i >= len(his): break
        im = his[i]['_hi']; sh.paste(im, ((k % HCOLS) * HTW + (HTW - im.width) // 2, (k // HCOLS) * HTH))
    sh.save('%s/sheets/h%02d.jpg' % (OUT, si), quality=82, optimize=True)
HI = {id(it): divmod(i, hper) for i, it in enumerate(his)}
def mkid(it):
    return '%d_%s_%d_%s' % (it['vol'], it['col'], it['pos'], hashlib.md5((it['sec'] + it['tier']).encode()).hexdigest()[:3])
data = []
for i, (im, it) in enumerate(main):
    si, k = divmod(i, per)
    d = {k2: v for k2, v in it.items() if k2 not in ('tile', '_hi')}
    d['id'] = mkid(it); d['s'] = si; d['k'] = k
    if it['vol'] == 1 and it['tile'].get('kind') == 'v1col' and it['col'] in RS1: d['rv'] = 1
    if '%d:%s' % (it['vol'], it['col']) in SEGBAD: d['seg'] = 1
    if id(it) in HI: d['hs'], d['hk'] = HI[id(it)]
    data.append(d)
for i, (im, it) in enumerate(nts):
    si, k = divmod(i, nper)
    d = {k2: v for k2, v in it.items() if k2 not in ('tile', '_hi')}
    d['id'] = mkid(it); d['s'] = si; d['k'] = k
    data.append(d)
ids = [d['id'] for d in data]; assert len(ids) == len(set(ids)), 'dup ids'
json.dump(dict(rv_t='2026-12-18T03:44:00Z', htw=HTW, hth=HTH, hcols=HCOLS, tw=TW, th=TH, cols=COLS, rows=ROWS, ntw=NTW, nth=NTH, ncols=NCOLS, nrows=NROWS, items=data), open(OUT + '/data.json', 'w'), ensure_ascii=False)
print(collections.Counter((d['vol'], d['sec'], bool(d.get('nt'))) for d in data), file=sys.stderr)
