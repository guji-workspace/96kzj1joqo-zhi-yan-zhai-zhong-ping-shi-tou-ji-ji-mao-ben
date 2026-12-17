import sys,json,difflib,re,collections
sys.path.insert(0,'/home/user/w5')
from core import Ns,ref_main
from extract import *
def project(b,o):
    out=[None]*len(b)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,b,o,autojunk=False).get_opcodes():
        if tag in('equal','replace'):
            for x in range(min(i2-i1,j2-j1)): out[i1+x]=j1+x
    return out
def build(cfg):
    lay=json.load(open(cfg['layout']))
    pages=[p for p in cfg['pages'] if not lay[str(p)]['blank']]
    cols=[]   # list of dict(page,col,A,Aln(list lines),N,notesA,notesN)
    for p in pages:
        L=lay[str(p)]
        ca,_=assign(load_lines(cfg['A'],p),L)
        cn=None
        if cfg.get('N') and __import__('os').path.exists(f"{cfg['N']}/{p:03d}.json"):
            import cv2 as _cv
            Aim=_cv.imread(f"{cfg['Aimg']}/{p:03d}.png",0)
            def ink_ok(ln):
                x0,x1,y0,y1=int(ln['x0']),int(ln['x1']),int(ln['y0']),int(ln['y1'])
                reg=Aim[max(0,y0):y1,max(0,x0):x1]
                return reg.size>0 and (reg<128).mean()>=0.05
            nl=[l for l in load_lines(cfg['N'],p,scale=cfg.get('Nscale',2.0)) if ink_ok(l)]
            cn,_=assign(nl,L)
        for k,c in enumerate(ca):
            A=''.join(l['t'] for l in c['main'])
            d=dict(page=p,col=k,A=A,notesA=[l['t'] for l in c['small']],ys=[(l['y0'],l['y1'],len(l['t']),l['xc']) for l in c['main']],
                   sA=[l['s'] for l in c['main']])
            if cn is not None:
                d['N']=''.join(l['t'] for l in cn[k]['main']); d['notesN']=[l['t'] for l in cn[k]['small']]; d['ysN']=[(l['y0'],l['y1'],len(l['t']),l['xc']) for l in cn[k]['main']]
            cols.append(d)
    return cols
def run(cfg):
    cols=build(cfg)
    R=ref_main(cfg['ref']); NR=Ns(R)
    flat=''.join(Ns(c['A']) for c in cols)
    print('A chars',len(flat),'ref chars',len(NR),flush=True)
    import time; t=time.time()
    # 分块对齐：按 ~40 列一块，在参考上滚动窗口
    refpos=[None]*len(flat); o=0; cur=0
    starts=[]; pos=0
    for c in cols: starts.append(pos); pos+=len(Ns(c['A']))
    CH=40
    for i in range(0,len(cols),CH):
        blk=cols[i:i+CH]; s=''.join(Ns(c['A']) for c in blk); base=starts[i]
        # 先粗找偏移：用整块在 [cur-200, cur+len*1.6] 窗口上匹配
        win=NR[max(0,cur-300):cur+int(len(s)*1.7)+300]; w0=max(0,cur-300)
        sm=difflib.SequenceMatcher(None,s,win,autojunk=False)
        last=cur
        for tag,i1,i2,j1,j2 in sm.get_opcodes():
            if tag in('equal','replace'):
                for x in range(min(i2-i1,j2-j1)): refpos[base+i1+x]=w0+j1+x
            if tag=='equal' and i2-i1>=4: last=w0+j2
        cur=last
    print('align',round(time.time()-t,1),flush=True)
    return cols,NR,refpos,starts
if __name__=='__main__':
    pass
