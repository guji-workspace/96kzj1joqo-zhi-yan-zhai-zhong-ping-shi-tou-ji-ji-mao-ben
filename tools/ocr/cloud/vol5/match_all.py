import json,sys
from match import *
res={}
for p in range(313,420):
    e=193+(p-340)//2
    b=match(p,set(range(e-4,e+5)))
    if b: res[p]=dict(inl=b[0][0],nlc=b[0][2],side=b[0][3],H=b[0][4].tolist(),second=b[1][0] if len(b)>1 else 0)
    print(p,[(x[0],x[2],x[3]) for x in b[:2]],flush=True)
    json.dump(res,open('nlc_match.json','w'))
