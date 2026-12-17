import sys; sys.path.insert(0,'/work/lib')
from tier import *
wd='/work/v1cal'
chap={'第一回':list(range(4,16)),'第二回':list(range(20,32))}
cells=build(wd,chap)
g={};cur=None
for line in open('/mnt/project-files/hlm-jimao/jimao-v1-review2/正文二稿.txt',encoding='utf-8'):
    line=line.rstrip('\n')
    m=re.match(r'【页(\d+)】',line)
    if m: cur=int(m.group(1)); g[cur]=[]
    elif cur is not None and line: g[cur].append(line)
tot=collections.Counter(); bad=collections.Counter(); badn=collections.Counter(); ex=[]
for k,cs in cells.items():
    p,c=map(int,k.split('-'))
    if p not in g or c>len(g[p]): continue
    gl=g[p][c-1]; b=''.join(x['c'] for x in cs)
    idx=project(b,gl)
    for i,x in enumerate(cs):
        t=tier(x); tot[t]+=1
        if idx[i] is None: bad[t]+=1; badn[t]+=1; continue
        gc=gl[idx[i]]
        if gc!=x['c']: bad[t]+=1
        if Ns(gc)!=Ns(x['c']): badn[t]+=1
        if t=='A' and Ns(gc)!=Ns(x['c']): ex.append((k,i,x['c'],gc,x['ref']))
print('tot',dict(tot)); print('bad(exact)',dict(bad)); print('bad(norm)',dict(badn)); print(ex[:20])
n=sum(tot.values()); print('A frac',tot['A']/n)
pairs=collections.Counter()
for k,cs in cells.items():
    p,c=map(int,k.split('-'))
    if p not in g or c>len(g[p]): continue
    gl=g[p][c-1]; b=''.join(x['c'] for x in cs); idx=project(b,gl)
    for i,x in enumerate(cs):
        if tier(x)=='A' and idx[i] is not None and gl[idx[i]]!=x['c'] and Ns(gl[idx[i]])==Ns(x['c']): pairs[(x['c'],gl[idx[i]])]+=1
print(pairs.most_common(40))
