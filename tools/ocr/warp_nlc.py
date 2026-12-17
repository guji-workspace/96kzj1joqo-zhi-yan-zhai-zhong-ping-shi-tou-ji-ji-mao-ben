import json, numpy as np, cv2, os
cols = json.load(open('run/cols.json', encoding='utf-8'))
M = json.load(open('run/nlc_match.json'))
os.makedirs('cols_nlc', exist_ok=True); os.makedirs('cols_nlcraw', exist_ok=True); os.makedirs('cols_nlcbin', exist_ok=True)
boxes = {}; scores = []; prev = None
for r in cols:
    p, c = r['page'], r['col']; name = f'p{p:04d}c{c:02d}.png'
    page = cv2.imread(f'imgs/{p:03d}.png', 0); col = cv2.imread(f'ws/cache/hlm1/column_image/{name}', 0)
    res = cv2.matchTemplate(page, col[:, :], cv2.TM_CCOEFF_NORMED) if col.shape[0] <= page.shape[0] else None
    _, s, _, (bx, by) = cv2.minMaxLoc(res); scores.append(s); boxes[f'{p}-{c}'] = (bx, by, col.shape[1], col.shape[0], round(float(s), 3))
    H = np.array(M[str(p)]['H']); nlc = cv2.imread(f"nlc_pages/{M[str(p)]['nlc']:03d}.png", 0)
    w, h = col.shape[1] * 3 + 48, col.shape[0] * 3 + 48
    T = H @ np.array([[1/3, 0, bx - 8], [0, 1/3, by - 8], [0, 0, 1]])
    g = cv2.warpPerspective(nlc, T, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderValue=255)
    cv2.imwrite(f'cols_nlcraw/{name}', g)
    out = np.full_like(g, 255); out[12:-12, 12:-12] = g[12:-12, 12:-12]
    # 拉对比度：纸色拉到白，墨拉到黑
    bg = np.percentile(out, 80); ink = np.percentile(out, 3)
    e = np.clip((out.astype(float) - ink) * 255 / max(bg - ink - 15, 1), 0, 255).astype(np.uint8)
    cv2.imwrite(f'cols_nlc/{name}', e)
    cv2.imwrite(f'cols_nlcbin/{name}', cv2.threshold(e, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1])
json.dump(boxes, open('run/colboxes.json', 'w'))
print('定位分数 最低', round(min(scores), 3), '中位', round(float(np.median(scores)), 3))
# 对比图
ids = [6, 17, 32, 35, 51, 56, 76, 91]
tiles = []
for i in ids:
    r = cols[i]; name = f"p{r['page']:04d}c{r['col']:02d}.png"
    a = cv2.imread(f'cols3x/{name}', 0); b = cv2.imread(f'cols_nlcraw/{name}', 0)
    h = min(a.shape[0], 1500); gap = np.full((h, 8), 0, np.uint8); g2 = np.full((h, 30), 160, np.uint8)
    tiles += [a[:h], gap, b[:h], g2]
cv2.imwrite('viz/nlc_cmp.png', np.hstack(tiles))
