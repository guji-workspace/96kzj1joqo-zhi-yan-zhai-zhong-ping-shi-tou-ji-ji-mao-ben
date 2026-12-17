import json, numpy as np, sys
from PIL import Image
sys.path.insert(0,'.')
HAN=None
def cols_raw(p,s2dir='s2'):
    d=json.load(open(f'{s2dir}/{p:03d}_step2.json'))
    return d.get('cols_right_to_left',[]), d
def assign(lines, cols, ys, scale=1.0, body=None):
    """lines: [(text,score,poly,chars,boxes)]; 返回 {colidx:[line...]}, orphans"""
    got={}; orph=[]
    for ln in lines:
        poly=np.array(ln['poly'])/scale; xc=poly[:,0].mean(); yc=poly[:,1].mean()
        if body and (poly[:,1].min()>body[1]+body[3]+5 or poly[:,1].max()<body[1]-25): orph.append(ln); continue
        import re as _re
        if body and _re.fullmatch(r'[一二三四五六七八九十〇百0-9]{1,4}',ln['text'].strip()) and yc>body[1]+0.6*body[3]: orph.append(ln); continue
        k=None; best=1e9
        for i,c in enumerate(cols):
            xl=np.interp(yc,ys,c['left']); xr=np.interp(yc,ys,c['right'])   # left 是右缝(较大x)？见下
            lo,hi=min(xl,xr),max(xl,xr)
            if lo-3<=xc<=hi+3: k=i;break
            dd=min(abs(xc-lo),abs(xc-hi))
            if dd<best: best=dd
        if k is None: orph.append(ln); continue
        got.setdefault(k,[]).append(ln)
    return got,orph
def col_chars(lns, scale=1.0):
    """同列多行：y 范围重叠的并行小字夹批，先右后左；返回字列表 [(ch,x,y,box,score)]"""
    info=[]
    for ln in lns:
        poly=np.array(ln['poly'])/scale
        info.append(dict(ln=ln,y0=poly[:,1].min(),y1=poly[:,1].max(),x=poly[:,0].mean()))
    info.sort(key=lambda t:t['y0'])
    clusters=[]
    for t in info:
        for cl in clusters:
            ov=min(cl['y1'],t['y1'])-max(cl['y0'],t['y0'])
            if ov>0.5*min(cl['y1']-cl['y0'],t['y1']-t['y0']): cl['m'].append(t); cl['y0']=min(cl['y0'],t['y0']); cl['y1']=max(cl['y1'],t['y1']); break
        else: clusters.append(dict(m=[t],y0=t['y0'],y1=t['y1']))
    out=[]; para=False
    for cl in sorted(clusters,key=lambda c:c['y0']):
        ms=sorted(cl['m'],key=lambda t:-t['x'])
        if len(ms)>1: para=True
        for t in ms:
            ln=t['ln']
            for ch,bx in zip(ln['chars'],ln['boxes']):
                b=np.array(bx,float)/scale
                out.append(dict(ch=ch,x=float((b[0]+b[2])/2),y=float((b[1]+b[3])/2),box=[float(b[0]),float(b[1]),float(b[2]),float(b[3])],s=ln['score'],par=len(ms)>1))
    return out
if __name__=='__main__':
    out={}
    for p in range(238,314):
        try: v=json.load(open(f'v6a/{p:03d}.json'))
        except FileNotFoundError: continue
        cols,d=cols_raw(p)
        if not cols: continue
        got,orph=assign(v['lines'],cols,d['band_y'],1.0,d['body'])
        pc={}
        for k,l in got.items(): pc[k+1]=col_chars(l)
        out[p]=dict(cols=pc,orph=[dict(text=o['text'],poly=o['poly']) for o in orph],ncols=len(cols))
        print(p,len(cols),'cols with text',len(pc),'orph',len(orph),'chars',sum(len(v) for v in pc.values()))
    json.dump(out,open('readA.json','w'),ensure_ascii=False)
