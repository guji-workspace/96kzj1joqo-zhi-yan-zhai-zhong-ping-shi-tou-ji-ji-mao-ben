import json,sys,collections
sys.path.insert(0,'.')
from compare import *
def classify():
    A=json.load(open('readA_ref.json')); C=json.load(open('readC.json'))
    cells=compare(A,C)
    # 参校本间隙（A 漏字或参校本多字）：相邻两格不自动放行
    gapadj=set()
    for ps,pg in A.items():
        for k,cs in pg['cols'].items():
            prev=None
            for i,x in enumerate(cs):
                ri=x.get('ri')
                if ri is not None:
                    if prev is not None and 1<ri-prev[1]<40: gapadj.add((int(ps),int(k),i)); gapadj.add((int(ps),int(k),prev[0]))
                    prev=(i,ri)
    for c in cells:
        a=Ns(c['a']); cc=Ns(c['c']) if c['c'] else None; r=Ns(c['r']) if c['r'] else None
        c['gap']=(c['p'],c['col'],c['i']) in gapadj
        if r and cc and a==cc==r: t='A'
        elif r and a==r and cc is None: t='Ar'
        elif r and a==r: t='ar'
        elif r and cc==r: t='cr'
        elif cc and a==cc: t='ac' if r else 'ac0'
        else: t='x'
        c['t0']=t
        c['t']='G' if (t=='A' and c['gap']) else t
    return cells
if __name__=='__main__':
    cells=classify()
    print(len(cells),collections.Counter(c['t'] for c in cells))
    n=collections.Counter()
    for c in cells: n[(c['t'],'S' if (c['par'] or c['small']) else '-')]+=1
    print(sorted(n.items()))
