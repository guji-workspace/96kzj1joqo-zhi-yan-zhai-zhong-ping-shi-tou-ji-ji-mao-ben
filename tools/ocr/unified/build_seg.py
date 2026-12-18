import json, numpy as np
from PIL import Image
import pymupdf
from reseg import D1,LAY
res=json.load(open('/home/user/work/refit3_v1.json'))
PAGES=[3,9,17,31,41,55,61,68]
Z=1240/827.0
doc=pymupdf.open('/home/user/work/jimao.pdf')
out={'pages':[]}
for p in PAGES:
    pix=doc[p].get_pixmap(matrix=pymupdf.Matrix(1240/595.0,1240/595.0),colorspace=pymupdf.csGRAY)
    im=Image.frombytes('L',(pix.width,pix.height),pix.samples); im.save('seg/img/p%03d.jpg'%p,quality=78)
    l=json.load(open(LAY%p)); a0=l['body'][1]-22.5
    cols=[]
    for ci in range(1,len(l['cols_right_to_left'])+1):
        k='%d-%d'%(p,ci)
        if k not in D1['cols']: continue
        ch=D1['cols'][k]['chars']; r=res.get(k)
        old=[[round(a0+c[4][0]*918,1),round(a0+c[4][1]*918,1)] for c in ch]
        d=dict(ci=ci,chars=[c[0] for c in ch],old=old)
        if r:
            bd=r['bd']; d.update(x=r['x'],new=[[bd[j],bd[j+1]] for j in range(len(ch))],empty=r['empty'],off=round(r['off_mean']/r['pitch'],2))
        cols.append(d)
    out['pages'].append(dict(p=p,w=im.width,h=im.height,z=Z,cols=cols))
# overall stats
ok=[v for v in res.values() if v]
out['stats']=dict(cols=len(ok),n_cells=sum(v['n'] for v in ok),off03=sum(v['off_mean']>0.3*v['pitch'] for v in ok),off05=sum(v['off_mean']>0.5*v['pitch'] for v in ok),empty_cols=sum(len(v['empty'])>0 for v in ok),empty_cells=sum(len(v['empty']) for v in ok))
json.dump(out,open('seg/data.json','w'),ensure_ascii=False)
print(out['stats'],[ (q['p'],len(q['cols'])) for q in out['pages']])
