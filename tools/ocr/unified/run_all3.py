import json, numpy as np, multiprocessing as mp, time
from refit3 import *
def work(k):
    p,ci=map(int,k.split('-'))
    try:
        r=refit3(p,ci)
    except Exception as e:
        return k,None
    l=json.load(open(LAY%p)); x0,x1=colrange(l,ci); g=pg(p)
    prof=(g[:,x0:x1]<140).sum(1).astype(float)
    bd=[r['top']]+r['cuts']+[r['bot']]
    ch=D1['cols'][k]['chars']
    empty=[j for j in range(len(ch)) if prof[max(0,int(bd[j])):max(0,int(bd[j+1]))].sum()<25]
    a0=l['body'][1]-22.5
    old=[a0+c[4][0]*918 for c in ch[1:]]
    pitch=(r['bot']-r['top'])/len(ch)
    off=np.array(old)-np.array(r['cuts']) if len(old) else np.array([0.])
    return k,dict(bd=[round(x,1) for x in bd],x=[int(x0),int(x1)],n=len(ch),empty=empty,
        sc=r['sc'],dy=r['dy'],score=r['score'],pitch=pitch,off_mean=float(np.mean(np.abs(off))),off_max=float(np.max(np.abs(off))))
if __name__=='__main__':
    t=time.time()
    with mp.Pool(4) as pool: res=dict(pool.map(work,list(D1['cols']),chunksize=8))
    json.dump(res,open('refit3_v1.json','w'))
    ok=[v for v in res.values() if v]
    print('cols',len(ok),'/',len(res),'time',time.time()-t)
    print('old-vs-new mean offset >0.3 pitch:',sum(v['off_mean']>0.3*v['pitch'] for v in ok),' >0.5 pitch:',sum(v['off_mean']>0.5*v['pitch'] for v in ok))
    print('cols with empty cells',sum(len(v['empty'])>0 for v in ok),'cells',sum(len(v['empty']) for v in ok),'of',sum(v['n'] for v in ok))
