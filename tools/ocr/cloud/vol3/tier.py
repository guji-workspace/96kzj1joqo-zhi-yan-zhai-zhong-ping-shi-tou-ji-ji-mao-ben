import sys, json, os, re, collections
sys.path.insert(0,'/work/lib')
from jm import *
def load_routes(wd):
    R={}
    for tag,(m,s) in dict(cur6=('PP-OCRv6_medium_rec','cols3x'),clr6=('PP-OCRv6_medium_rec','clr3x'),cur5=('PP-OCRv5_server_rec','cols3x'),clr5=('PP-OCRv5_server_rec','clr3x')).items():
        d=json.load(open(f'{wd}/run/{m}_{s}.json')); R[tag]={k:clean(v['text']) for k,v in d.items()}
    return R
def build(wd,chapters):
    """chapters: {refname: [pages]} -> cells[k] k='p-c' list of dict"""
    R=load_routes(wd); cells={}
    for ch,pages in chapters.items():
        ref=reftext(f'{wd}/ref/{ch}.wiki'); NR=Ns(ref)
        keys=sorted((int(re.search(r'p(\d+)c(\d+)',k).group(1)),int(re.search(r'p(\d+)c(\d+)',k).group(2)),k) for k in R['cur6'] if int(re.search(r'p(\d+)',k).group(1)) in pages)
        flat=''.join(Ns(R['cur6'][k]) for _,_,k in keys)
        am=project(flat,NR); o=0
        for p,c,k in keys:
            b=R['cur6'][k]; n=len(b); refat=[ref[j] if j is not None else '' for j in am[o:o+n]]; o+=n
            pr={}
            for t in ('clr6','cur5','clr5'):
                idx=project(Ns(b),Ns(R[t][k])); pr[t]=[R[t][k][j] if j is not None else '' for j in idx]
            cells[f'{p}-{c}']=[dict(c=b[i],clr6=pr['clr6'][i],cur5=pr['cur5'][i],clr5=pr['clr5'][i],ref=refat[i]) for i in range(n)]
    return cells
ag=lambda x,y: bool(x) and bool(y) and Ns(x)==Ns(y)
def tier(x):
    c,a,r=x['c'],x['clr6'],x['ref']
    if ag(c,r) and ag(c,a): return 'A'
    return 'X'
def tier2(x):
    """返回 (tier, 取字) ；取字取图像路线读出的字形，不取参校本的字形"""
    c,a,r,v,w=x['c'],x['clr6'],x['ref'],x['cur5'],x['clr5']
    e=lambda p,q: bool(p) and bool(q) and Ns(p)==Ns(q)
    contra=lambda y: any(z and not e(z,y) for z in (v,w))
    sup=lambda y: any(e(z,y) for z in (v,w))
    if e(c,r) and e(c,a): return 'A',c
    if e(c,a) and not r and sup(c): return 'B1',c                 # 参校缺位，现图/清晰图 v6 与 v5 共 3 路以上同字
    if e(c,r) and a and not e(c,a) and not contra(c): return 'B2',c   # 现图=参校，清晰图不同，v5 无异议
    if e(a,r) and not e(c,a): return 'B3',a                        # 清晰图=参校，现图不同
    if r and v and w and e(v,r) and e(w,r) and e(c,a) and not e(c,r): return 'B4',v   # 两路 v5 同参校，v6 两路同、与参校不同
    return 'X',c
