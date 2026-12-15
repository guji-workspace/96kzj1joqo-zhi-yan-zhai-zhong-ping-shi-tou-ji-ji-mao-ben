#!/usr/bin/env python3
"""己卯本（1981 复原本 A 版，827×1170 二值）一叶拆两层：正文、修改（插入、涂改、旁改字；本册无侧批无眉批）。
用法: JM_JP2=<jp2目录> layers_a.py <输出目录> <下标...>
输出：NNN.json（列网格＋各层字团外框，原图坐标）、NNN_叠图.png（蓝=正文 红=修改 灰=其他）"""
import os, sys, json, glob, numpy as np, cv2
from PIL import Image
AX = 14       # 小字团中心离列轴不超过 AX px 算正文笔画
BIG = 28      # 字团长边 >BIG 视为正文大字（正文约 40–50px，侧批约 18–26px；待抽查校准）
def load(i):
    fs = sorted(glob.glob(os.path.join(os.environ['JM_JP2'], '*.jp2')))
    return np.array(Image.open(fs[i]).convert('L')) < 128
def split(i):
    a = load(i); H, W = a.shape
    a[:70] = 0; a[-100:] = 0; a[:, :35] = 0; a[:, -35:] = 0           # 去四周噪点与页码
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)), connectivity=8)
    body = np.zeros_like(a); side = np.zeros_like(a); other = np.zeros_like(a)
    big = []
    for k in range(1, n):
        x, y, w, h, c = st[k]
        m = (lab[y:y+h, x:x+w] == k) & a[y:y+h, x:x+w]
        if m.sum() < 6: continue
        if max(w, h) >= BIG and min(w, h) > 12: body[y:y+h, x:x+w] |= m; big.append((x+w/2, y+h/2, w, h))
        else: side[y:y+h, x:x+w] |= m
    bb = np.array([[b[0]-b[2]/2-7, b[1]-b[3]/2-7, b[0]+b[2]/2+7, b[1]+b[3]/2+7] for b in big]) if big else np.zeros((0, 4))
    sn0, sl0, ss0, _ = cv2.connectedComponentsWithStats(side.astype(np.uint8), connectivity=8)
    for k in range(1, sn0):
        x, y, w, h, c = ss0[k]
        cx, cy = x+w/2, y+h/2
        if len(bb) and ((bb[:,0] <= cx) & (cx <= bb[:,2]) & (bb[:,1] <= cy) & (cy <= bb[:,3])).any() and max(w, h) <= 20:
            m = sl0[y:y+h, x:x+w] == k; body[y:y+h, x:x+w] |= m; side[y:y+h, x:x+w] &= ~m
    # 列轴：大字像素的列投影峰（竖排，一列一轴）
    prof = np.convolve(body.sum(0).astype(float), np.ones(9)/9, 'same')
    axes = []
    thr = max(prof.max()*0.3, 1)
    x = 0
    while x < W:
        if prof[x] > thr:
            s0 = x
            while x < W and prof[x] > thr: x += 1
            if x - s0 > 12:
                seg = prof[s0:x]; axes.append(float((np.arange(s0, x)*seg).sum()/seg.sum()))
        x += 1
    axes = sorted(axes, reverse=True)                          # 右起第 1 列
    # 小字团落在列轴上（±AX px）算正文里的小笔画字（一、又、日…），偏离列轴的才是侧批
    sn, sl, ss, _ = cv2.connectedComponentsWithStats(cv2.dilate(side.astype(np.uint8), np.ones((5, 5), np.uint8)), connectivity=8)
    for k in range(1, sn):
        x, y, w, h, c = ss[k]
        m = (sl[y:y+h, x:x+w] == k) & side[y:y+h, x:x+w]
        if not m.any(): continue
        cx = x + w/2
        d = min((abs(cx-ax) for ax in axes), default=999)
        lo, hi = (min(axes)-45, max(axes)+45) if axes else (0, W)
        if cx < lo or cx > hi or m.sum() < 25:                  # 列区之外（页码、书口字）或小于 25 墨点的点：其他
            other[y:y+h, x:x+w] |= m; side[y:y+h, x:x+w] &= ~m
        elif d <= AX and max(w, h) >= 7:                        # 落在列轴上的小笔画：一、又、日、叠字符号（、〻）等，归正文
            body[y:y+h, x:x+w] |= m; side[y:y+h, x:x+w] &= ~m
    cols = [[round(ax, 1), 0] for ax in axes]
    return a, body, side, other, cols
def boxes(mask, dil=9):
    n, _, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(mask.astype(np.uint8), np.ones((dil, dil), np.uint8)), connectivity=8)
    return [[int(x), int(y), int(w), int(h)] for x, y, w, h, _ in st[1:] if w*h > 60]
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i in map(int, sys.argv[2:]):
        a, body, side, other, cols = split(i)
        rgb = np.full(a.shape + (3,), 255, np.uint8)
        rgb[other] = (150, 150, 150); rgb[body] = (30, 60, 220); rgb[side] = (220, 30, 30)
        Image.fromarray(rgb).save(f'{out}/{i:03d}_叠图.png')
        json.dump(dict(page=i, size=list(a.shape[::-1]), cols_x_right_to_left=[[round(c, 1), n] for c, n in cols],
                       layers={'正文': dict(ink_px=int(body.sum()), boxes=boxes(body)), '修改（插入涂改）': dict(ink_px=int(side.sum()), boxes=boxes(side)), '其他(页码等)': dict(ink_px=int(other.sum()), boxes=boxes(other))}),
                  open(f'{out}/{i:03d}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print(i, 'cols', len(cols), 'body', int(body.sum()), 'side', int(side.sum()))
