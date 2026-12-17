#!/usr/bin/env python3
"""第一步：每页找正文区（大致框）和页码框。A 版 827×1170 二值。
用法: JM_JP2=<jp2目录> step1_frame.py <输出目录> <下标...>   输出 NNN_step1.json 与叠图（绿=正文框，橙=页码框）"""
import os, sys, json, glob, numpy as np, cv2
from PIL import Image, ImageDraw
def runs(v, gap):
    idx = np.where(v)[0]
    if not len(idx): return []
    out = [[idx[0], idx[0]]]
    for i in idx[1:]:
        if i - out[-1][1] <= gap: out[-1][1] = i
        else: out.append([i, i])
    return out
def frame(a):
    H, W = a.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= 12            # 去掉 <12 墨点的噪点
    a = keep[lab]
    a[:15] = a[-15:] = 0; a[:, :15] = a[:, -15:] = 0                   # 扫描边缘
    if a.mean() > 0.5:                                            # 全黑填充页
        return a, None, []
    # 页码先找：竖向并字（25×9 膨胀）后，矮窄（宽≤32、高≤80）、在页面下部（中心 y>850）的一团
    m = cv2.dilate(a.astype(np.uint8), np.ones((25, 9), np.uint8))
    n2, l2, s2, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    cands = []
    for k in range(1, n2):
        x, y, w, h, _ = s2[k]
        ink = int(a[y:y+h, x:x+w][l2[y:y+h, x:x+w] == k].sum())
        if ink >= 60 and w <= 32 and h <= 80 and y + h/2 > 850:
            cands.append(dict(box=[int(x+4), int(y+12), int(w-8), int(h-24)], ink=ink, k=k))
    # 多个候选时取离页面左右边最近的（页码在书口一侧）
    cands.sort(key=lambda c: min(c['box'][0], W - c['box'][0] - c['box'][2]))
    # 正文框：同一膨胀图里高 >80 的团（一列列正文）合起来的外框；零星墨点、页码都不算
    tall = [k for k in range(1, n2) if s2[k][3] > 80 and not any(c['k'] == k for c in cands[:1])]
    if not tall: return a, None, cands
    xs0 = min(s2[k][0] for k in tall); ys0 = min(s2[k][1] for k in tall)
    xs1 = max(s2[k][0] + s2[k][2] for k in tall); ys1 = max(s2[k][1] + s2[k][3] for k in tall)
    body = [int(xs0 + 4), int(ys0 + 12), int(xs1 - xs0 - 8), int(ys1 - ys0 - 24)]
    for c in cands: c.pop('k')
    return a, body, cands
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    fs = {i: f"/tmp/w2/jp2dir/hongloumeng-jimao_jp2/hongloumeng-jimao_{i:04d}.jp2" for i in range(1000)}
    for i in map(int, sys.argv[2:]):
        a0 = np.array(Image.open(fs[i]).convert('L')) < 128
        a, body, cands = frame(a0)
        pn = cands[0] if cands else None
        im = Image.fromarray(np.where(a0, 0, 255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
        if body is None: d.text((300, 500), '空白页（只有页码）', fill=(255, 0, 0))
        else:
          x, y, w, h = body; d.rectangle([x, y, x+w, y+h], outline=(0, 170, 0), width=3)
        for c in cands[1:]:
            x, y, w, h = c['box']; d.rectangle([x, y, x+w, y+h], outline=(160, 160, 160), width=1)
        if pn:
            x, y, w, h = pn['box']; d.rectangle([x-3, y-3, x+w+3, y+h+3], outline=(255, 120, 0), width=3)
        d.text((10, 10), str(i), fill=(255, 0, 0))
        im.save(f'{out}/{i:03d}_step1.png')
        json.dump(dict(page=i, body=body, page_no=pn['box'] if pn else None, other_outside=[c['box'] for c in cands[1:]]), open(f'{out}/{i:03d}_step1.json', 'w'))
        print(i, 'body', body, 'pageno', pn['box'] if pn else None, 'others', len(cands)-1)
