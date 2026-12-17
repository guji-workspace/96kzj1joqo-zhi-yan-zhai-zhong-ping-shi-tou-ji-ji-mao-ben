import sys; sys.path.insert(0,'/work/lib')
import json, cv2, numpy as np, os, collections
from PIL import Image, ImageDraw, ImageFont
from pos_dp import boxes_n
wd='/work/v3'
cells=json.load(open(wd+'/run/cells.json'))
FS=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',21)
FB=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22)
HW=0.055; SC=0.6
pos={}
def ys_of(k):
    if k in pos: return pos[k]
    p,c=map(int,k.split('-')); im=cv2.imread(f'{wd}/cols/p{p:04d}c{c:02d}.png',0); n=len(cells[k]); H=im.shape[0]
    w=im.shape[1]; ink=(im[:,int(w*.12):int(w*.88)]<128).sum(1)>1
    nz=np.nonzero(ink)[0]; runs=[]
    if len(nz):
        st=prev=nz[0]
        for y in nz[1:]:
            if y-prev>40: runs.append((st,prev)); st=y
            prev=y
        runs.append((st,prev))
    runs=[r for r in runs if r[1]-r[0]>=25] or [(0,H-1)]
    Ls=[r[1]-r[0]+1 for r in runs]; tot=sum(Ls)
    out=[]; left=n
    for j,(a,b) in enumerate(runs):
        m=left if j==len(runs)-1 else max(1,round(n*Ls[j]/tot)); left-=m
        if m<=0: continue
        sub=im[a:b+1]; bx=boxes_n(sub,m)
        if len(bx)!=m: bx=[(int(i*(b-a+1)/m),int((i+1)*(b-a+1)/m)) for i in range(m)]
        out+=[(a+x0,a+x1) for x0,x1 in bx]
    pos[k]=[(x0/H,x1/H) for x0,x1 in out] if len(out)==n else [(i/n,(i+1)/n) for i in range(n)]
    return pos[k]
imgs={}
def getimg(kind,k):
    p,c=map(int,k.split('-')); f=f'{wd}/{kind}/p{p:04d}c{c:02d}.png'
    if f not in imgs: imgs[f]=Image.open(f).convert('L')
    return imgs[f]
def tile(k,i,label,n):
    ys=ys_of(k)[i]; yc=(ys[0]+ys[1])/2
    parts=[]
    for kind in ('cols3x','clr3x'):
        im=getimg(kind,k); W,H=im.size
        a=int((yc-HW)*H); b=int((yc+HW)*H)
        c=Image.new('L',(W,b-a),200); c.paste(im.crop((0,max(a,0),W,min(b,H))),(0,max(a,0)-a))
        c=c.resize((int(W*SC),int((b-a)*SC)))
        d=ImageDraw.Draw(c); y0=int((ys[0]*H-a)*SC); y1=int((ys[1]*H-a)*SC)
        for x0 in (0,c.width-9): d.line([(x0,y0),(x0+8,y0)],fill=0,width=2); d.line([(x0,y1),(x0+8,y1)],fill=0,width=2)
        parts.append(c)
    TW=parts[0].width+parts[1].width+4; TH=parts[0].height+46
    t=Image.new('L',(TW,TH),255); d=ImageDraw.Draw(t)
    t.paste(parts[0],(0,46)); t.paste(parts[1],(parts[0].width+4,46))
    d.text((2,8),f'{n}',font=FB,fill=0); d.text((36,8),label,font=FS,fill=0)
    d.rectangle([0,0,TW-1,TH-1],outline=100)
    return t
def label(x):
    L=[];seen={}
    for nm,key in (('c','c'),('a','clr6'),('r','ref'),('v','cur5'),('w','clr5')):
        v=x[key]
        if v: seen.setdefault(v,[]).append(nm)
    return ' '.join(''.join(v)+v_ for v_,v in seen.items())
def make(items,out,ncol=6):
    ts=[tile(k,i,label(cells[k][i]),n+1) for n,(k,i) in enumerate(items)]
    w=max(t.width for t in ts)+4; h=max(t.height for t in ts)+4; rows=(len(ts)+ncol-1)//ncol
    S=Image.new('L',(w*ncol,h*rows),160)
    for n,t in enumerate(ts): S.paste(t,((n%ncol)*w,(n//ncol)*h))
    S.save(out)
if __name__=='__main__':
    tiers=sys.argv[1].split(','); per=int(sys.argv[2]); outd=sys.argv[3]; os.makedirs(outd,exist_ok=True)
    items=[(k,i) for k in sorted(cells,key=lambda s:tuple(map(int,s.split('-')))) for i,x in enumerate(cells[k]) if x['tier'] in tiers]
    print(len(items))
    idx=[]
    for s in range(0,len(items),per):
        chunk=items[s:s+per]; make(chunk,f'{outd}/s{s//per:03d}.png'); idx.append(chunk)
    json.dump(idx,open(f'{outd}/index.json','w'))
    print(len(idx),'sheets')
