import json, numpy as np
from refit2 import *
def refit3(p,ci):
    r=refit2(p,ci); l=json.load(open(LAY%p)); g=pg(p); x0,x1=colrange(l,ci); k='%d-%d'%(p,ci)
    ch=D1['cols'][k]['chars']; N=len(ch)
    prof=(g[:,x0:x1]<140).sum(1).astype(float); sm=np.convolve(prof,np.ones(5)/5,'same')
    a,H=r['a'],r['H']
    top=a+ch[0][4][0]*H; bot=a+ch[-1][4][1]*H
    e=np.array([a+c[4][0]*H for c in ch][1:])
    if N<2: return dict(r,cuts=[],top=top,bot=bot)
    R=10; offs=np.arange(-R,R+1)
    K=len(e); INF=1e18
    cost=np.full((K,len(offs)),INF); back=np.zeros((K,len(offs)),int)
    mu=0.02; nu=0.15
    pitch=(bot-top)/N
    for j,o in enumerate(offs):
        y=int(e[0]+o); cost[0,j]=sm[y]+mu*o*o
    for k in range(1,K):
        for j,o in enumerate(offs):
            y=int(e[k]+o); best=INF;bj=0
            for jj,o2 in enumerate(offs):
                if cost[k-1,jj]>=INF: continue
                d=(e[k]+o)-(e[k-1]+o2)-(e[k]-e[k-1])
                c=cost[k-1,jj]+nu*d*d
                if c<best: best=c;bj=jj
            cost[k,j]=best+sm[y]+mu*o*o; back[k,j]=bj
    j=int(np.argmin(cost[K-1])); cuts=[e[K-1]+offs[j]]
    for k in range(K-1,0,-1):
        j=back[k,j]; cuts.append(e[k-1]+offs[j])
    cuts=cuts[::-1]
    return dict(r,cuts=[float(c) for c in cuts],top=float(top),bot=float(bot))
