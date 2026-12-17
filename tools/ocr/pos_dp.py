# 把一列切成正好 n 格（定位用）：返回 n 个 (y0,y1)，现图 1× 列图坐标
import numpy as np
def boxes_n(im, n):
    h, w = im.shape
    ink = im[:, int(w * .12):int(w * .88)] < 128
    v = ink.mean(1); nz = np.nonzero(ink.sum(1) > 1)[0]
    if not len(nz) or n < 1: return []
    y0, y1 = nz[0], nz[-1] + 1; L = y1 - y0; p = L / n; v = np.append(v[y0:y1], 0)
    lo, hi = max(1, int(.4 * p)), int(1.8 * p) + 2
    best = np.full(L + 1, np.inf); best[0] = 0; back = np.zeros((n, L + 1), int)
    for k in range(n):
        new = np.full(L + 1, np.inf)
        for j in range(lo, L + 1):
            i = np.arange(max(0, j - hi), j - lo + 1)
            if not len(i): continue
            c = best[i] + 4 * ((j - i - p) / p) ** 2
            m = int(np.argmin(c)); new[j] = c[m] + (v[j] * 6 if j < L else 0); back[k, j] = i[m]
        best = new
    if not np.isfinite(best[L]): return [(int(y0 + p * i), int(y0 + p * (i + 1))) for i in range(n)]
    out = []; j = L
    for k in range(n - 1, -1, -1):
        i = back[k, j]; out.append((int(y0 + i), int(y0 + j))); j = i
    return out[::-1]
