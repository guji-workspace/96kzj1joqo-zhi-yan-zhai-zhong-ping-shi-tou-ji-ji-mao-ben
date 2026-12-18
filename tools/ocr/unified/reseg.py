import json, numpy as np
import notegrid
s=open('/mnt/project-files/hlm-jimao/jimao-v1-review2/index.html').read(); i=s.index('const D=')+8
D1,_=json.JSONDecoder().raw_decode(s[i:])
LAY='/home/user/jimao/版面/第1册/第二步-分列/%03d_step2.json'
_pg={}
def pg(p):
    if p not in _pg: _pg[p]=np.array(notegrid.page(p))
    return _pg[p]
def colrange(l,ci):
    c=l['cols_right_to_left'][ci-1]
    return int(np.median(c['left']))+5,int(np.median(c['right']))-5
def extent(prof,gap=45):
    ink=np.where(prof>=3)[0]
    if len(ink)==0: return None
    # clusters
    cl=[[ink[0],ink[0]]]
    for y in ink[1:]:
        if y-cl[-1][1]<=gap: cl[-1][1]=y
        else: cl.append([y,y])
    cl=[c for c in cl if c[1]-c[0]>=25]
    if not cl: return None
    c=max(cl,key=lambda c:prof[c[0]:c[1]+1].sum())
    return c
def reseg(p,ci,N):
    l=json.load(open(LAY%p)); g=pg(p); x0,x1=colrange(l,ci)
    ink=(g[:,x0:x1]<140)
    prof=ink.sum(1).astype(float)
    ex=extent(prof)
    if ex is None: return None
    top,bot=ex
    sm=np.convolve(prof,np.ones(5)/5,'same')
    pitch=(bot-top+1)/N
    # DP for N-1 interior cuts
    lo=int(top+pitch*0.5); hi=int(bot-pitch*0.5)
    K=N-1
    if K<=0: return dict(top=top,bot=bot,cuts=[],pitch=pitch,x=(x0,x1))
    ys=np.arange(top,bot+1)
    INF=1e18
    cost=np.full((K,len(ys)),INF); back=np.zeros((K,len(ys)),int)
    lam=0.35
    for j,y in enumerate(ys):
        e=top+pitch*1.0
        if abs(y-(top+pitch))<=pitch*0.45: cost[0,j]=sm[y]+lam*((y-top)-pitch)**2/pitch*0.1
    for k in range(1,K):
        for j,y in enumerate(ys):
            exp=top+pitch*(k+1)
            if abs(y-exp)>pitch*0.45+k*0.3: continue
            best=INF;bj=0
            for jj in range(max(0,j-int(pitch*1.4)),max(0,j-int(pitch*0.6))):
                if cost[k-1,jj]<INF:
                    d=(y-ys[jj])-pitch
                    c=cost[k-1,jj]+lam*d*d/pitch*0.1
                    if c<best: best=c;bj=jj
            if best<INF: cost[k,j]=best+sm[y];back[k,j]=bj
    # final cut then must be within pitch of bottom
    j=int(np.argmin(cost[K-1]+np.where(np.abs(ys-(bot-pitch))<=pitch*0.5,0,INF)))
    if cost[K-1,j]>=INF: return dict(top=top,bot=bot,cuts=None,pitch=pitch,x=(x0,x1))
    cuts=[ys[j]]
    for k in range(K-1,0,-1):
        j=back[k,j];cuts.append(ys[j])
    cuts=cuts[::-1]
    return dict(top=top,bot=bot,cuts=[int(c) for c in cuts],pitch=pitch,x=(x0,x1))
def existing(p,ci):
    l=json.load(open(LAY%p)); k='%d-%d'%(p,ci); ch=D1['cols'][k]['chars']
    a=l['body'][1]-22.5;H=918
    return [(a+c[4][0]*H,a+c[4][1]*H) for c in ch]
if __name__=='__main__':
    import sys
    for p,ci in ((31,6),(42,3),(17,1)):
        N=len(D1['cols']['%d-%d'%(p,ci)]['chars']); r=reseg(p,ci,N); e=existing(p,ci)
        print(p,ci,N,r['top'],r['bot'],round(r['pitch'],1),'exist',round(e[0][0]),round(e[-1][1]))
        if r['cuts']: print([int(c-b[0]) for c,b in zip(r['cuts'],e[1:])])
