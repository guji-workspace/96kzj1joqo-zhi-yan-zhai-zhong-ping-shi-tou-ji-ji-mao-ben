import json
exec(open('/work/evalv.py').read())
from collections import Counter
D=json.load(open('/work/D.json')); V6=json.load(open('/work/run/v6proj.json'))
KEEP={('代','黛'),('到','倒'),('代','帶'),('菊','蓮'),('爺','爹')}
REF={('了','丫'),('回','因'),('省','著'),('自','著'),('有','著'),('看','著'),('兩','雨'),('李','學'),('旧','舅'),('目','因'),('曰','因'),('云','曰')}
# 'ref' for ('云','曰') questionable -> removed below
REF.discard(('云','曰'))
res={}   # key "col-i" -> (char, tier)
tiers=Counter()
for k,v in D['cols'].items():
    for i,x in enumerate(v['chars']):
        c,f,ref,alt,_=x; a=V6[k][i]; ac=a; a=(c if a==Ns(c) else (ref if ref and a==Ns(ref) else a)); key=f'{k}#{i}'
        t=None
        if f=='ok': t=('A',c)
        else:
            same= ref!='' and ref==c
            if f=='疑' and same and a==c: t=('B',c)
            elif f=='异' and ref=='' and a==c: t=('B',c)
            elif f=='异' and (c,ref) in KEEP: t=('G',c)
            elif f=='异' and (c,ref) in REF: t=('G',ref)
            elif f=='疑' and ref!='' and ref!=c and a==ref: t=('B2',ref)
        if t: res[key]=t; tiers[t[0]]+=1
        else: tiers['R']+=1
print(tiers)
json.dump(res,open('/work/res1.json','w'),ensure_ascii=False)
