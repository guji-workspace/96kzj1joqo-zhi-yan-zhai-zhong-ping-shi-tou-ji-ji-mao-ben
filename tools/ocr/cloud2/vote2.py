"""无 VLM 版分档：现图 PP-OCRv6 整列(R1)、同图 PP-OCRv5(R2)、清晰图 PP-OCRv6(R3)、参校本(ref)。
档：A＝ref、R1、R3 三者一致（归一后）；B＝该页无清晰图时 ref、R1、R2 一致；异＝R1=R3 而 ref 不同/缺；其余疑。"""
import json, re, difflib, collections
import lib
from lib import N, clean
def Ns(s): return ''.join((N(c) or c)[0] for c in s)
def keep(s): return clean(s.replace('</s>',''))
def project(b, o):
    out=[None]*len(b)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,b,o,autojunk=False).get_opcodes():
        if tag in ('equal','replace'):
            for x in range(min(i2-i1,j2-j1)): out[i1+x]=j1+x
    return out
def locate(flat, NR, n=5, slack=150):
    idx=collections.defaultdict(list)
    for i in range(len(NR)-n+1): idx[NR[i:i+n]].append(i)
    votes=collections.Counter()
    for i in range(len(flat)-n+1):
        for j in idx.get(flat[i:i+n],()):
            if len(idx[flat[i:i+n]])<=3: votes[(j-i)//40]+=1
    if not votes: return None
    b=max(votes,key=votes.get); off=b*40
    return max(0,off-slack), min(len(NR),off+len(flat)+slack+40)
def ref_for_page(flat, NR, Rraw):
    """返回与 flat 等长的参校字列表（''=无）"""
    w=locate(flat,NR)
    if w is None: return ['']*len(flat)
    a,b=w; m=project(flat,NR[a:b])
    return [Rraw[a+j] if j is not None else '' for j in m]
def run(keys, R1, R2, R3, Rraw, pages_of):
    """keys: 'pNNNNcCC' 列表（阅读序）；R1/R2/R3: key->text（R3 缺的页没有该 key）；返回 key->[字dict]"""
    NR=Ns(Rraw); out={}
    bypage=collections.defaultdict(list)
    for k in keys: bypage[pages_of(k)].append(k)
    for p,ks in bypage.items():
        base={k:keep(R1[k]) for k in ks}
        flat=''.join(Ns(base[k]) for k in ks)
        refat=ref_for_page(flat,NR,Rraw); o=0
        for k in ks:
            b=base[k]; n=len(b); bn=Ns(b)
            r2=keep(R2[k]) if k in R2 else None; r3=keep(R3[k]) if k in R3 else None
            P2=project(bn,Ns(r2)) if r2 is not None else [None]*n
            P3=project(bn,Ns(r3)) if r3 is not None else [None]*n
            chars=[]
            for i in range(n):
                c1=b[i]; c2=r2[P2[i]] if P2[i] is not None else ''; c3=r3[P3[i]] if P3[i] is not None else ''
                rf=refat[o+i]; s1=Ns(c1)
                a1=bool(rf) and Ns(rf)==s1
                a3=bool(c3) and Ns(c3)==s1
                a2=bool(c2) and Ns(c2)==s1
                if r3 is not None:
                    t='A' if (a1 and a3) else ('异' if a3 and not a1 else '疑')
                else:
                    t='B' if (a1 and a2) else ('疑')
                chars.append(dict(c=c1,r2=c2,r3=c3,ref=rf,t=t))
            out[k]=chars; o+=n
    return out
