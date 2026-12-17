import json, glob, re, os, numpy as np, cv2
M = json.load(open('run/nlc_match_train.json'))
os.makedirs('cols_nlc_train', exist_ok=True); n = 0; low = 0
pages = {}
for f in sorted(glob.glob('ws/cache/hlm1/column_image/*.png')):
    p, c = map(int, re.search(r'p(\d+)c(\d+)', f).groups())
    if str(p) not in M or M[str(p)]['inliers'] < 100: continue
    page = cv2.imread(f'imgs/{p:03d}.png', 0); col = cv2.imread(f, 0)
    _, s, _, (bx, by) = cv2.minMaxLoc(cv2.matchTemplate(page, col, cv2.TM_CCOEFF_NORMED))
    nlc = cv2.imread(f"nlc_pages/{M[str(p)]['nlc']:03d}.png", 0)
    T = np.array(M[str(p)]['H']) @ np.array([[1/3, 0, bx - 8], [0, 1/3, by - 8], [0, 0, 1]])
    g = cv2.warpPerspective(nlc, T, (col.shape[1] * 3 + 48, col.shape[0] * 3 + 48), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderValue=255)
    cv2.imwrite(f'cols_nlc_train/p{p:04d}c{c:02d}.png', g); n += 1
print('训练列（清晰图）', n)
