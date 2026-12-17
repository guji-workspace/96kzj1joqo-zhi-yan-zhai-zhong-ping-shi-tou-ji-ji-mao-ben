import sys; sys.path.insert(0,'/work/lib')
from tier import *
wd='/work/v1cal'
def load_gold():
    g={};cur=None
    for line in open('/mnt/project-files/hlm-jimao/jimao-v1-review2/正文二稿.txt',encoding='utf-8'):
        line=line.rstrip('\n'); m=re.match(r'【页(\d+)】',line)
        if m: cur=int(m.group(1)); g[cur]=[]
        elif cur is not None and line: g[cur].append(line)
    return g
G=load_gold()
def pattern(x):
    names=['c','a','r','v','w']; vals=[x['c'],x['clr6'],x['ref'],x['cur5'],x['clr5']]
    lab={};out=[]
    for n,v in zip(names,vals):
        if not v: out.append('-'); continue
        key=Ns(v)
        if key not in lab: lab[key]=chr(65+len(lab))
        out.append(lab[key])
    return ''.join(out)
def run(chap,pages_ok=None):
    cells=build(wd,chap); rows=[]
    for k,cs in cells.items():
        p,c=map(int,k.split('-'))
        if p not in G or c>len(G[p]): continue
        gl=G[p][c-1]; b=''.join(x['c'] for x in cs); idx=project(b,gl)
        for i,x in enumerate(cs):
            gc=gl[idx[i]] if idx[i] is not None else None
            rows.append((k,i,x,gc))
    return rows
if __name__=='__main__':
    rows=run({'第一回':list(range(4,16))})
    st=collections.defaultdict(lambda:collections.Counter())
    for k,i,x,gc in rows:
        if tier(x)=='A': continue
        pt=pattern(x); 
        # candidate answers by group: c,a,r,v,w
        vals={'c':x['c'],'a':x['clr6'],'r':x['ref'],'v':x['cur5'],'w':x['clr5']}
        res={n:(gc is not None and v and Ns(v)==Ns(gc)) for n,v in vals.items()}
        st[pt]['n']+=1
        for n in vals: st[pt][n]+=bool(res[n])
        st[pt]['none']+= not any(res.values())
    for pt,c in sorted(st.items(),key=lambda t:-t[1]['n'])[:40]:
        print(pt,dict(c))
