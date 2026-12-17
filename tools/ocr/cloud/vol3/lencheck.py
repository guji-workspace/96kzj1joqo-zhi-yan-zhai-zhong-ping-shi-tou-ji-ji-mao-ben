import sys; sys.path.insert(0,'/work/lib')
import json, cv2, numpy as np, re, collections
wd=sys.argv[1] if len(sys.argv)>1 else '/work/v3'
cells=json.load(open(wd+'/run/cells.json'))
rows=[]
for k,cs in cells.items():
    p,c=map(int,k.split('-')); im=cv2.imread(f'{wd}/cols/p{p:04d}c{c:02d}.png',0)
    w=im.shape[1]; ink=im[:,int(w*.12):int(w*.88)]<128; nz=np.nonzero(ink.sum(1)>1)[0]
    L=(nz[-1]-nz[0]+1) if len(nz) else 0
    rows.append((k,len(cs),L,L/max(len(cs),1)))
med=np.median([r[3] for r in rows if r[1]>=15]); print('median pitch/char',med)
dev=[(k,n,L,round(L/n/med,2)) for k,n,L,r in rows if n>=15 and abs(L/n/med-1)>0.12]
print(len(rows),'cols; deviating>12%:',len(dev)); print(dev[:60])
