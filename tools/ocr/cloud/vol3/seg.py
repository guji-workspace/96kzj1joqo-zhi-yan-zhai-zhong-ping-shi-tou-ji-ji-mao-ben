import sys; sys.path.insert(0,'/home/user/open-guji/open-guji-cv')
import cv2, numpy as np, json
from open_guji_cv.impl.plain.gap_layout import detect_gaps
import os
def _pg():
    out=[]
    for part in os.environ.get('PAGES','172-201,206-236').split(','):
        a,b=map(int,part.split('-')); out+=list(range(a,b+1))
    return out
PAGES=_pg()
out={}
for i in PAGES:
    g=cv2.imread(f'A/{i:03d}.png',0)
    l=detect_gaps(g)
    out[i]=dict(blank=l.blank,body=l.body,pageno=l.pageno,pitch=l.pitch,kinds=l.col_kinds,gaps=l.gaps,band_y=l.band_y,col_ink=l.col_ink)
    print(i,l.blank,l.body,round(l.pitch or 0,1),len(l.col_kinds),''.join('b' if k=='body' else 'e' for k in l.col_kinds),l.pageno is not None)
json.dump(out,open('seg.json','w'))
