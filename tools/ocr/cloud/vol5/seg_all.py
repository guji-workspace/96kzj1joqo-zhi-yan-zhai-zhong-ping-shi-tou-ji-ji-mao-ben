import sys,json,cv2
sys.path.insert(0,'gl')
from gap_layout import detect_gaps
out={}; odd=[]
for p in range(312,420):
    g=cv2.imread(f'imgs/{p:03d}.png',0)
    L=detect_gaps(g)
    n0=len(L.col_kinds)
    if not L.blank and n0!=10:
        L2=detect_gaps(g,expected_cols=10)
        if len(L2.col_kinds)==10: L=L2
    out[p]=dict(blank=L.blank,body=L.body,pageno=L.pageno,pitch=L.pitch,band_y=L.band_y,gaps=L.gaps,kinds=L.col_kinds,ink=L.col_ink)
    if not L.blank and len(L.col_kinds)!=10: odd.append((p,len(L.col_kinds),L.col_kinds.count('body')))
json.dump(out,open('layout.json','w'))
print('non10',odd)
