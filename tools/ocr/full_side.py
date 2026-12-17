# 全册旁改检出（side3.pt），框坐标＝现图 1× 列图
import json, glob, re, numpy as np, cv2, torch, torch.nn as nn, torch.nn.functional as F
src = open('side3.py', encoding='utf-8').read()
W = 80
exec(src[src.index('def pad(im):'):src.index('train = [pad(')])
exec(src[src.index('def blk(i, o)'):src.index('net = U().cuda()')])
exec(src[src.index('def detect(f, thr, minpx):'):src.index('files = [f"ws/cache')])
net = U().cuda(); net.load_state_dict(torch.load('run/side3.pt')); net.eval()
res = {}
for f in sorted(glob.glob('ws/cache/hlm1/column_image/*.png')):
    p, c = map(int, re.search(r'p(\d+)c(\d+)', f).groups())
    res[f'{p}-{c}'] = detect(f, .3, 25)
json.dump(res, open('run/full_side.json', 'w'))
print(len(res), '列，旁改框', sum(map(len, res.values())))
