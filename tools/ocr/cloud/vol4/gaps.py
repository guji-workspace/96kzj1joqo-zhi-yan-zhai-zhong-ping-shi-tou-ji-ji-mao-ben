import json,sys,os,collections
sys.path.insert(0,'.')
from common import *
from sheets import *
A=json.load(open('readA_ref.json'))
RT=reftext(['十三','十四','十五','十六'])
def gaps():
    out=[]
    for ps,pg in sorted(A.items(),key=lambda kv:int(kv[0])):
        for k,cs in sorted(pg['cols'].items(),key=lambda kv:int(kv[0])):
            prev=None
            for i,x in enumerate(cs):
                ri=x.get('ri')
                if ri is not None:
                    if prev is not None and 1<ri-prev[1]<40:
                        a=cs[prev[0]]; 
                        # require adjacent A cells (consecutive idx) for visual gap
                        out.append(dict(p=int(ps),col=int(k),i0=prev[0],i1=i,skip=RT[prev[1]+1:ri],n=ri-prev[1]-1,
                          S=bool(any(cs[j].get('par') or cs[j].get('small') for j in range(prev[0],i+1))),ctx=RT[prev[1]-1:prev[1]+1]+'|'+RT[ri:ri+2],
                          a=a,b=x,between=i-prev[0]-1))
                    prev=(i,ri)
    return out
if __name__=='__main__':
    g=gaps(); print(len(g),collections.Counter(x['n'] for x in g).most_common(12),sum(x['S'] for x in g),collections.Counter(x['between'] for x in g))
