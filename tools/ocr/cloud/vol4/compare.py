import json, sys, difflib, numpy as np
sys.path.insert(0,'.')
from common import Ns
def proj(b,o):
    out=[None]*len(b)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,b,o,autojunk=False).get_opcodes():
        if tag=='equal' or (tag=='replace' and i2-i1==j2-j1):
            for x in range(i2-i1): out[i1+x]=j1+x
    return out
def compare(A,C):
    """A: readA_ref 结构；C: readC 结构。返回逐字列表"""
    cells=[]
    for ps in sorted(A,key=int):
        pg=A[ps]; cp=C.get(ps,{}).get('cols',{})
        for ks in sorted(pg['cols'],key=int):
            ac=pg['cols'][ks]
            if not ac: continue
            cc=cp.get(ks,[])
            a_s=''.join(Ns(x['ch'])[:1] or '?' for x in ac); c_s=''.join(Ns(x['ch'])[:1] or '?' for x in cc)
            P=proj(a_s,c_s) if cc else [None]*len(ac)
            wmed=np.median([x['box'][2]-x['box'][0] for x in ac])
            for i,x in enumerate(ac):
                j=P[i]; c=cc[j]['ch'] if j is not None else None
                cells.append(dict(p=int(ps),col=int(ks),i=i,n=len(ac),a=x['ch'],c=c,r=x.get('ref'),rm=x.get('rm',''),
                    x=x['x'],y=x['y'],box=x['box'],par=x.get('par',False),small=(x['box'][2]-x['box'][0])<0.7*wmed,
                    cx=(cc[j]['x'],cc[j]['y'],cc[j]['box']) if j is not None else None,hasc=bool(cc)))
    return cells
def tier(c):
    a=Ns(c['a']); cc=Ns(c['c']) if c['c'] else None; r=Ns(c['r']) if c['r'] else None
    if c['par'] or c['small']: return 'S'          # 小字/夹批/修改：不自动放行
    if r and cc and a==cc==r: return 'A'
    if r and a==r and cc is None: return 'Ar'      # 清晰图无对应
    if r and a==r: return 'ar'                      # 原图与参校一致，清晰图不同
    if r and cc==r: return 'cr'                     # 清晰图与参校一致，原图不同
    if cc and a==cc: return 'ac' if r else 'ac0'    # 两路图像一致，参校不同(ac)/无参校(ac0)
    return 'x'
if __name__=='__main__':
    import collections
    A=json.load(open('readA_ref.json')); C=json.load(open('readC.json'))
    cells=compare(A,C); T=collections.Counter(tier(c) for c in cells)
    print(len(cells),T)
