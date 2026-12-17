import json, sys, difflib, numpy as np
sys.path.insert(0,'.')
from common import *
def run(readfile, outfile, nums, pages, start_hint=0, jump=False):
    R=reftext(nums); NR=Ns(R); assert len(R)==len(NR)
    rd=json.load(open(readfile)); ptr=start_hint; first=True
    for p in pages:
        if str(p) not in rd: continue
        pg=rd[str(p)]; seq=[]
        for c in sorted(pg['cols'],key=int):
            for i,x in enumerate(pg['cols'][c]): seq.append((c,i))
        page=''.join(Ns(pg['cols'][c][i]['ch'])[:1] or '?' for c,i in seq)
        if len(page)<10: continue
        lo=max(0,ptr-60) if not (first or jump) else 0
        hi=min(len(NR),ptr+len(page)+500) if not (first or jump) else len(NR)
        sm=difflib.SequenceMatcher(None,page,NR[lo:hi],autojunk=False)
        blocks=[b for b in sm.get_matching_blocks() if b.size>=6]
        if not blocks: print(p,'no anchor'); continue
        med=np.median([b.b-b.a for b in blocks]); blocks=[b for b in blocks if abs(b.b-b.a-med)<60]
        a0=lo+blocks[0].b-blocks[0].a-30; a1=lo+blocks[-1].b+(len(page)-blocks[-1].a)+30
        a0=max(0,a0); a1=min(len(NR),a1)
        ops=difflib.SequenceMatcher(None,page,NR[a0:a1],autojunk=False).get_opcodes()
        ref=[None]*len(page); mode=['']*len(page)
        for tag,i1,i2,j1,j2 in ops:
            if tag=='equal':
                for k in range(i2-i1): ref[i1+k]=a0+j1+k; mode[i1+k]='='
            elif tag=='replace' and i2-i1==j2-j1:
                for k in range(i2-i1): ref[i1+k]=a0+j1+k; mode[i1+k]='~'
            elif tag=='replace':
                for k in range(i1,i2): mode[k]='x'
            elif tag=='delete':
                for k in range(i1,i2): mode[k]='+'   # 页上有而参校本无
        for (c,i),r,m in zip(seq,ref,mode):
            x=pg['cols'][c][i]; x['ref']=R[r] if r is not None else None; x['rm']=m; x['ri']=r
        last=max([r for r in ref if r is not None] or [ptr]); ptr=last+1; first=False
        eq=sum(1 for m in mode if m=='='); print(p,len(page),'= %.2f'%(eq/len(page)),'ptr',ptr,flush=True)
    json.dump(rd,open(outfile,'w'),ensure_ascii=False)
if __name__=='__main__':
    run('readA.json','readA_ref.json',['十三','十四','十五','十六'],range(238,314))
