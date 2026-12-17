#!/usr/bin/env python3
"""第二步：在第一步的正文框里定列。A 版 827×1170 二值。
做法：正文框内列投影；假设等距列（列距 p、相位 φ），在 p∈[48,64]、φ 全扫，使「列缝位置」墨最少；列缝＝相邻列的分界。
列从右往左编号（第 1 列在最右）。
用法: JM_JP2=<jp2目录> step2_cols.py <第一步json目录> <输出目录> <下标...>"""
import os, sys, json, glob, numpy as np
from PIL import Image, ImageDraw
def fit(prof, x0, x1):
    best = None
    sm = np.convolve(prof, np.ones(3)/3, 'same')
    for p in np.arange(48, 64.01, 0.25):
        for ph in np.arange(0, p, 0.5):
            gaps = np.arange(x1 + ph, x0 - p, -p)                 # 从右边往左的缝位
            gaps = gaps[(gaps >= x0 - 2) & (gaps <= x1 + 2)]
            if len(gaps) < 3: continue
            g = np.clip(np.round(gaps).astype(int), 0, len(sm)-1)
            score = sm[g].mean()
            if best is None or score < best[0] - 1e-9: best = (score, p, ph)
    return best
if __name__ == '__main__':
    s1, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    fs = {i: f"/tmp/w2/jp2dir/hongloumeng-jimao_jp2/hongloumeng-jimao_{i:04d}.jp2" for i in range(1000)}
    for i in map(int, sys.argv[3:]):
        d = json.load(open(f'{s1}/{i:03d}_step1.json'))
        a = np.array(Image.open(fs[i]).convert('L')) < 128
        im = Image.fromarray(np.where(a, 0, 255).astype(np.uint8)).convert('RGB'); dr = ImageDraw.Draw(im)
        if d['body'] is None:
            im.save(f'{out}/{i:03d}_step2.png'); json.dump(dict(page=i, cols=[]), open(f'{out}/{i:03d}_step2.json', 'w')); print(i, '空白页'); continue
        bx, by, bw, bh = d['body']
        prof = np.zeros(a.shape[1]); prof[:] = a[by:by+bh].sum(0)
        x0, x1 = bx - 30, bx + bw + 30                                 # 框外各留 30px，容框边的缝
        score, p, ph = fit(prof, x0, x1)
        gaps = np.arange(x1 + ph, x0 - p, -p); gaps = [g for g in gaps if x0 - 2 <= g <= x1 + 2]
        # 细调：每条缝分上中下三段，各在 ±R px 内找该段列投影最低处（抄本列不完全等距、略有歪斜）
        R = 13; bands = [(by + bh*k//3, by + bh*(k+1)//3) for k in range(3)]
        bprof = [np.convolve(a[y0:y1].sum(0).astype(float), np.ones(5)/5, 'same') for y0, y1 in bands]
        lines = []
        for g in gaps:
            pts = []
            for pr in bprof:
                lo, hi = int(max(0, g - R)), int(min(len(pr) - 1, g + R))
                seg = pr[lo:hi+1]; mn = seg.min(); cand = np.where(seg <= mn + 0.5)[0]
                pts.append(float(lo + cand[np.argmin(np.abs(lo + cand - g))]))   # 并列最低时取离原位最近的
            lines.append(pts)
        ys = [(y0 + y1) / 2 for y0, y1 in bands]
        def xat(L, y):                                                   # 三点折线插值
            return float(np.interp(y, ys, L))
        cols = []
        for r, l in zip(lines[:-1], lines[1:]):
            m = np.zeros(bh, bool); ink = 0
            for yy in range(by, by + bh, 4):
                xl, xr = int(xat(l, yy)), int(xat(r, yy)); ink += int(a[yy, xl:xr].sum())
            if ink > 80: cols.append([l, r, ink])
        for k, (l, r, ink) in enumerate(cols, 1):
            for L in (l, r):
                dr.line([(xat(L, by), by), (L[0], ys[0]), (L[1], ys[1]), (L[2], ys[2]), (xat(L, by + bh), by + bh)], fill=(0, 90, 255), width=2)
            dr.text(((l[0] + r[0]) / 2 - 4, by - 16), str(k), fill=(0, 90, 255))
        dr.text((10, 10), f'{i} p={p:.2f} cols={len(cols)}', fill=(255, 0, 0))
        im.save(f'{out}/{i:03d}_step2.png')
        json.dump(dict(page=i, body=d['body'], pitch=round(float(p), 2), band_y=ys, cols_right_to_left=[dict(left=[round(v, 1) for v in l], right=[round(v, 1) for v in r]) for l, r, _ in cols], gap_ink=round(float(score), 2)), open(f'{out}/{i:03d}_step2.json', 'w'))
        print(i, f'p={p:.2f}', 'cols', len(cols), 'gapink', round(float(score), 2))
