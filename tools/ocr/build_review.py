# 生成离线校对页：index.html + img/
import json, glob, re, os, sys, numpy as np, cv2
from collections import defaultdict
from pos_dp import boxes_n
out = sys.argv[1]; os.makedirs(out + '/img', exist_ok=True)
vote = json.load(open('run/full_vote.json', encoding='utf-8'))
cols = json.load(open('run/cols.json', encoding='utf-8')); test = {f"{r['page']}-{r['col']}" for r in cols}
side = json.load(open('run/full_side_cands.json', encoding='utf-8'))
data = {}; txt = defaultdict(list)
for k, chars in vote.items():
    p, c = map(int, k.split('-')); name = f'p{p:04d}c{c:02d}'
    col = cv2.imread(f'ws/cache/hlm1/column_image/{name}.png', 0)
    g = cv2.imread(('cols_nlcraw/' if k in test else 'cols_nlc_train/') + name + '.png', 0)
    cv2.imencode('.jpg', cv2.resize(g, (round(g.shape[1] * 1500 / g.shape[0]), 1500), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tofile(f'{out}/img/{name}.jpg')
    H = col.shape[0] * 3 + 48
    ys = [[round((3 * a + 24) / H, 4), round((3 * b + 24) / H, 4)] for a, b in boxes_n(col, len(chars))]
    data[k] = dict(img=name, ar=round(g.shape[1] / g.shape[0], 5), chars=[[x['c'], x['f'], x['ref'], x['alt'], ys[i] if i < len(ys) else [0, 0]] for i, x in enumerate(chars)])
    txt[p].append((c, ''.join(x['c'] for x in chars)))
notes = []
for i, it in enumerate(side):
    p, c = map(int, it['key'].split('-')); g = cv2.imread(('cols_nlcraw/' if it['key'] in test else 'cols_nlc_train/') + f'p{p:04d}c{c:02d}.png', 0); bx = it['box']
    cv2.imencode('.png', g[max(0, 3 * bx[1] - 40):3 * bx[3] + 90])[1].tofile(f'{out}/img/side{i:03d}.png')
    notes.append(dict(k=it['key'], at=it['at'], free=it['free'], cands=it['cands']))
html = open('review_tpl.html', encoding='utf-8').read()
html = html.replace('/*DATA*/null', json.dumps(dict(cols=data, notes=notes), ensure_ascii=False, separators=(',', ':')))
open(out + '/index.html', 'w', encoding='utf-8').write(html)
with open(out + '/正文初稿.txt', 'w', encoding='utf-8') as f:
    for p in sorted(txt):
        f.write(f'【页{p:03d}】\n' + ''.join(t + '\n' for c, t in sorted(txt[p])))
json.dump(vote, open(out + '/投票结果.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(side, open(out + '/旁改候选.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('页', len(txt), '列', len(data), '旁改', len(notes))
