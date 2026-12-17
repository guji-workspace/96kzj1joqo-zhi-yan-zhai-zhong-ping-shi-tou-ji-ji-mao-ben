import pickle,sys,os,json,shutil
sys.path.insert(0,'/home/user/w5')
from sheets import *
cols,cells,R=pickle.load(open('cells5.pkl','rb'))
led=json.load(open('out/ledger.json'))
cmap={(c['page'],c['col']):c for c in cols}
view=[d for d in cells if led[str(d['gid'])]['level']=='pending' and led[str(d['gid'])]['why']=='夹批区' and d['t'] in('D','X') and (d['o'] or d['r']) and d['x'].strip()]
view.sort(key=lambda d:(d['t'],(d['rn'] or '~'),d['xn'],d['page'],d['col'],d['i']))
shutil.rmtree('sh2',ignore_errors=True); os.makedirs('sh2')
meta=[]
for k,d in enumerate(view):
    c=cmap[(d['page'],d['col'])]; B=c['B']; i=d['i']
    ctx=B[max(0,i-2):i]+'['+B[i]+']'+B[i+1:i+3]
    meta.append(dict(vid=k,gid=d['gid'],page=d['page'],col=d['col'],i=i,x=d['x'],o=d['o'],r=d['r'],t=d['t'],ctx=ctx,rnote=d['rnote']))
json.dump(meta,open('view2.json','w'),ensure_ascii=False)
for s0 in range(0,len(view),36):
    items=[]
    for k in range(s0,min(s0+36,len(view))):
        d=view[k]; c=cmap[(d['page'],d['col'])]; pos=cell_pos(c,d['i'])
        items.append(dict(id=k,page=d['page'],xc=pos[0],yc=pos[1],label=f"{d['x']}/{d['o'] or '-'}/{d['r'] or '-'}"+('n' if d['rnote'] else ''),ctx=meta[k]['ctx']))
    sheet(items,f'sh2/s{s0//36:03d}.png')
print(len(view),(len(view)+35)//36)
