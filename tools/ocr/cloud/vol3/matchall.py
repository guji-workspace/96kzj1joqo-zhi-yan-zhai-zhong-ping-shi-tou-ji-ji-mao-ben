import json, sys
from multiprocessing import Pool
import match as M
import os
TLO,THI=map(int,os.environ.get('TR','98-140').split('-'))
cands=[h for h in M.halves if TLO<=h[0]<=THI]
import os
def _pg():
    out=[]
    for part in os.environ.get('PAGES','172-201,206-236').split(','):
        a,b=map(int,part.split('-')); out+=list(range(a,b+1))
    return out
PAGES=_pg()
def one(p):
    r=M.match(p,cands)
    return p,[(a,b,n,s,m.tolist()) for a,b,n,s,m in r[:3]]
if __name__=='__main__':
    with Pool(4) as pool: out=dict(pool.map(one,PAGES))
    json.dump(out,open('match.json','w'))
    for p in PAGES: print(p,[(a,b,n,s) for a,b,n,s,_ in out[p][:2]])
