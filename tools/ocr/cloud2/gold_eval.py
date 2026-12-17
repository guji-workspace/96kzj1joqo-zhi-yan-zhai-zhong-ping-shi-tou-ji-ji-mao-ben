import json, sys, difflib, collections, re
sys.path.insert(0,'/home/user/work')
import lib, vote2
from lib import N
W='/tmp/w2/'; V='/tmp/w2/v1d/'
cols=json.load(open(V+'run/cols.json',encoding='utf-8'))
draft=json.load(open(V+'gold/draft.json',encoding='utf-8'))
fix=dict(l.rstrip('\n').split('\t') for l in open(V+'gold/fix.txt',encoding='utf-8') if l.strip())
GS=[fix.get(str(i),d) for i,d in enumerate(draft)]
def parse(t):
    out=[]
    for m in re.finditer(r'\{([^}]*)\}|(.)',t):
        if m[1]: out.append(tuple(N(x) for x in m[1].split('|')))
        else: out.append(('*',) if m[2]=='*' else (N(m[2]),))
    return out
GOLD={f"p{r['page']:04d}c{r['col']:02d}":parse(GS[i]) for i,r in enumerate(cols)}
keys=sorted(GOLD)
def rd(f): return {k:v['t'] for k,v in json.load(open(f)).items()}
R1=rd(W+'rec_v6_gold.json'); R3=rd(W+'rec_v6_goldclr.json')
import os
R2=rd(W+'rec_v5_gold.json') if os.path.exists(W+'rec_v5_gold.json') else {}
Rraw=lib.reftext(V+'ref','一二三四')
pg=lambda k:int(k[1:5])
print('列数 mine',len([k for k in keys if k in R1]),'gold',len(keys))
out=vote2.run(keys,R1,R2,R3,Rraw,pg)
tot=collections.Counter(); err=collections.Counter(); allerr=0; alln=0
for k in keys:
    ch=out[k]; g=GOLD[k]; bn=vote2.Ns(''.join(x['c'] for x in ch))
    gflat=''.join((a[0] if a[0]!='*' else '*') for a in g)
    sm=difflib.SequenceMatcher(None,bn,gflat,autojunk=False)
    gi=[None]*len(bn)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag in('equal','replace'):
            for x in range(min(i2-i1,j2-j1)): gi[i1+x]=j1+x
    for i,x in enumerate(ch):
        t=x['t']; tot[t]+=1
        j=gi[i]
        ok = (j is not None) and (g[j]==('*',) or bn[i] in g[j])
        alln+=1; allerr+= (not ok)
        if not ok: err[t]+=1
print('base(R1) 对金标 字数',alln,'错',allerr,f'{allerr/alln:.1%}')
for t in tot: print(t,tot[t],f'{tot[t]/alln:.1%}','错',err[t],f'{err[t]/tot[t]:.1%}')
json.dump(out,open(W+'gold_vote.json','w'),ensure_ascii=False)
