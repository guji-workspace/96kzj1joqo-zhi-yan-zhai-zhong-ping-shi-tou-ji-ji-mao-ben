import pickle,sys,os,json,shutil
sys.path.insert(0,'/home/user/w5')
from sheets import *
cols,cells,R=pickle.load(open('cells5.pkl','rb'))
cmap={(c['page'],c['col']):c for c in cols}
for n,d in enumerate(cells): d['gid']=n
spec={313,367,369,401,408,419}
view=[d for d in cells if d['t'] in('D','X') and not d['rnote'] and not d['hasnote'] and d['page'] not in spec]
view.sort(key=lambda d:(d['t'],(d['rn'] or '~'),d['xn'],d['page'],d['col'],d['i']))
shutil.rmtree('sh1',ignore_errors=True); os.makedirs('sh1')
meta=[]
for k,d in enumerate(view):
    c=cmap[(d['page'],d['col'])]; B=c['B']; i=d['i']
    ctx=B[max(0,i-2):i]+'['+B[i]+']'+B[i+1:i+3]
    meta.append(dict(vid=k,gid=d['gid'],page=d['page'],col=d['col'],i=i,x=d['x'],o=d['o'],r=d['r'],t=d['t'],ctx=ctx))
json.dump(meta,open('view1.json','w'),ensure_ascii=False)
for s0 in range(0,len(view),36):
    items=[]
    for k in range(s0,min(s0+36,len(view))):
        d=view[k]; c=cmap[(d['page'],d['col'])]; pos=cell_pos(c,d['i'])
        items.append(dict(id=k,page=d['page'],xc=pos[0],yc=pos[1],label=f"{d['x']}/{d['o'] or '-'}/{d['r'] or '-'}",ctx=meta[k]['ctx']))
    sheet(items,f'sh1/s{s0//36:03d}.png')
pickle.dump((cols,cells,R),open('cells5.pkl','wb'))
import collections; print(len(view),collections.Counter(m['t'] for m in meta),(len(view)+35)//36)
