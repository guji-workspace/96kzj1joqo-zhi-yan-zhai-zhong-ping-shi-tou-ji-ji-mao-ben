import json, glob, numpy as np, cv2
cols = json.load(open('run/cols.json', encoding='utf-8'))
import glob as G_, re
test_pages = {r['page'] for r in cols}
pages = sorted({int(re.search(r'p(\d+)c', f)[1]) for f in G_.glob('ws/cache/hlm1/column_image/*.png')} - test_pages)
sift = cv2.SIFT_create(6000)
halves = []
for f in sorted(glob.glob('nlc_pages/*.png')):
    im = cv2.imread(f, 0); H, W = im.shape
    if W < H: continue
    for side, x0, x1 in (('R', W//2 - 80, W), ('L', 0, W//2 + 80)):
        h = im[:, x0:x1]; s = cv2.resize(h, None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA)
        k, d = sift.detectAndCompute(s, None)
        if d is not None and len(k) > 300:
            halves.append((int(f[-7:-4]), side, x0, np.float32([p.pt for p in k]) / .4, d))
print('half pages', len(halves))
bf = cv2.BFMatcher()
res = {}
for p in pages:
    im = cv2.imread(f'imgs/{p:03d}.png', 0)
    k, d = sift.detectAndCompute(cv2.resize(im, None, fx=1.5, fy=1.5), None)
    pts = np.float32([q.pt for q in k]) / 1.5
    best = []
    for n, side, x0, hp, hd in halves:
        m = [a for a, b in bf.knnMatch(d, hd, k=2) if a.distance < .8 * b.distance]
        if len(m) < 12: continue
        src = np.float32([pts[a.queryIdx] for a in m]); dst = np.float32([hp[a.trainIdx] for a in m]) + [x0, 0]
        M, mask = cv2.findHomography(src, dst, cv2.RANSAC, 12)
        if M is not None: best.append((int(mask.sum()), len(m), n, side, M))
    best.sort(key=lambda t: -t[0])
    print(p, [(b[0], b[2], b[3]) for b in best[:2]], flush=True)
    if best: res[p] = {'inliers': best[0][0], 'nlc': best[0][2], 'side': best[0][3], 'H': best[0][4].tolist()}
json.dump(res, open('run/nlc_match_train.json', 'w'))
