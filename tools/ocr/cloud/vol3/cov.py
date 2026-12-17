import sys; sys.path.insert(0,'/work/lib')
from tier import *
wd='/work/v3'
chap={'第九回':list(range(172,189)),'第十回':list(range(190,202)),'第十一回':list(range(206,223)),'第十二回':list(range(224,237))}
R=load_routes(wd)
for ch,pages in chap.items():
    ref=reftext(f'{wd}/ref/{ch}.wiki'); NR=Ns(ref)
    keys=sorted((int(re.search(r'p(\d+)c(\d+)',k).group(1)),int(re.search(r'p(\d+)c(\d+)',k).group(2)),k) for k in R['cur6'] if int(re.search(r'p(\d+)',k).group(1)) in pages)
    flat=''.join(Ns(R['cur6'][k]) for _,_,k in keys)
    sm=difflib.SequenceMatcher(None,flat,NR,autojunk=False)
    ops=sm.get_opcodes()
    eq=sum(i2-i1 for t,i1,i2,j1,j2 in ops if t=='equal'); 
    dele=[(i1,i2) for t,i1,i2,j1,j2 in ops if t=='delete']; ins=[(j1,j2) for t,i1,i2,j1,j2 in ops if t=='insert']
    print(ch,'hyp',len(flat),'ref',len(NR),'equal',eq,'ratio %.3f'%(eq/len(flat)),'hyp-only runs>=3:',[(i2-i1) for i1,i2 in dele if i2-i1>=3],'ref-only runs>=3:',[(j2-j1,NR[j1:j2]) for j1,j2 in ins if j2-j1>=3][:12])
