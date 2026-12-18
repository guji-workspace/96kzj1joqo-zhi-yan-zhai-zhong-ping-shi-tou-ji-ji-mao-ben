import json, numpy as np
from reseg import *
def refit2(p,ci,wide=True):
    l=json.load(open(LAY%p)); g=pg(p); x0,x1=colrange(l,ci); k='%d-%d'%(p,ci)
    ch=D1['cols'][k]['chars']; N=len(ch)
    a0=l['body'][1]-22.5; H0=918.0
    prof=(g[:,x0:x1]<140).sum(1).astype(float); sm=np.convolve(prof,np.ones(7)/7,'same')
    ex=extent(prof)
    f0=ch[0][4][0]; fl=ch[-1][4][1]
    fb=np.array([c[4][0] for c in ch][1:])
    best=None
    for sc in np.arange(0.88,1.12,0.004):
        for dy in range(-45,46):
            a=a0+dy; H=H0*sc
            y=a+fb*H
            if len(y)==0 or y.min()<0 or y.max()>=len(sm)-1: continue
            val=sm[y.astype(int)].mean()
            pen=0
            if ex is not None:
                top_err=abs((a+f0*H)-ex[0]); bot_err=abs((a+fl*H)-ex[1])
                pen=0.04*min(top_err,60)+0.04*min(bot_err,60)   # px -> score units
            s_=val+pen
            if best is None or s_<best[0]: best=(s_,sc,dy,val,pen)
    return dict(score=best[3],pen=best[4],sc=best[1],dy=best[2],a=a0+best[2],H=H0*best[1],ex=ex)
if __name__=='__main__':
    for p,ci in ((31,7),(31,8),(31,6),(42,3),(17,1),(70,5)):
        r=refit2(p,ci); print(p,ci,{k:(round(float(v),3) if not isinstance(v,(tuple,list)) and v is not None else v) for k,v in r.items()})
