import sys; sys.path.insert(0,'/work/lib')
from tier import *
wd='/work/v3'
chap={'第九回':list(range(172,189)),'第十回':list(range(190,202)),'第十一回':list(range(206,223)),'第十二回':list(range(224,237))}
cells=build(wd,chap)
st=collections.Counter(); per=collections.defaultdict(collections.Counter)
for k,cs in cells.items():
    p=int(k.split('-')[0])
    for x in cs:
        t,ch=tier2(x); x['tier']=t; x['ch']=ch; st[t]+=1; per[p][t]+=1
n=sum(st.values()); print(n,dict(st),'X %.3f'%(st['X']/n))
json.dump(cells,open(wd+'/run/cells.json','w'),ensure_ascii=False)
# ref coverage per page: fraction of cells with ref
for p in sorted(per): print(p,dict(per[p]),end=' | ')
