import sys,json,difflib,collections,time
sys.path.insert(0,'/home/user/w5')
from analyze import *
from core import ref_full
def base_of(c):
    A=c['A']; N=c.get('N','')
    return 'N' if (len(A)<0.6*len(N)) else 'A'
def make_cells(cfg,ref_files):
    cols=build(cfg)
    for c in cols:
        c['base']=base_of(c)
        c['B']=c['A'] if c['base']=='A' else c['N']
    R,RM=ref_full(ref_files); NR=Ns(R)
    flat=''.join(Ns(c['B']) for c in cols)
    starts=[];pos=0
    for c in cols: starts.append(pos); pos+=len(Ns(c['B']))
    refpos=[None]*len(flat); cur=0; CH=40
    for i in range(0,len(cols),CH):
        blk=cols[i:i+CH]; s=''.join(Ns(c['B']) for c in blk); base=starts[i]
        w0=max(0,cur-300); win=NR[w0:cur+int(len(s)*1.7)+300]
        sm=difflib.SequenceMatcher(None,s,win,autojunk=False); last=cur
        for tag,i1,i2,j1,j2 in sm.get_opcodes():
            if tag in('equal','replace'):
                for x in range(min(i2-i1,j2-j1)): refpos[base+i1+x]=w0+j1+x
            if tag=='equal' and i2-i1>=4: last=w0+j2
        cur=last
    cells=[]
    for c,s in zip(cols,starts):
        B=c['B']; nb=Ns(B)
        O=(c.get('N','') if c['base']=='A' else c['A'])
        omap=project(nb,Ns(O)) if O else [None]*len(nb)
        for i,ch in enumerate(B):
            r=refpos[s+i]
            cells.append(dict(page=c['page'],col=c['col'],i=i,base=c['base'],x=ch,
                o=(O[omap[i]] if omap[i] is not None else None),
                r=(R[r] if r is not None else None),
                xn=Ns(ch),on=(Ns(O[omap[i]]) if omap[i] is not None else None),rn=(NR[r] if r is not None else None),
                hasnote=bool(c['notesA'] or c.get('notesN')),rnote=(RM[r] if r is not None else False)))
    return cols,cells,R
def tier(c):
    a,o,r=c['xn'],c['on'],c['rn']
    if r is not None and a==r and o==r: return 'ok'
    if r is not None and a==r and o is None: return 'B'
    if r is not None and o is not None and (a==r)!=(o==r): return 'B'
    if r is not None and o is not None and a==o and a!=r: return 'X'
    if r is None and o is not None and a==o: return 'Xr'
    return 'D'
