import sys; sys.path.insert(0,'/work/lib')
from cal2 import *
for name,chap in (('tune 回1 p4-15',{'第一回':list(range(4,16))}),('holdout 回2 p20-31',{'第二回':list(range(20,32))})):
    rows=run(chap); st=collections.Counter(); bad=collections.Counter(); ex=collections.defaultdict(list)
    for k,i,x,gc in rows:
        t,ch=tier2(x); st[t]+=1
        if gc is None or Ns(gc)!=Ns(ch): bad[t]+=1; ex[t].append((k,i,ch,gc,x['ref'],x['clr6']))
    n=sum(st.values()); print(name,n,{t:(st[t],bad[t]) for t in sorted(st)}, 'X frac %.3f'%(st['X']/n))
    for t in ('A','B1','B2','B3','B4'): print(t,ex[t][:8])
