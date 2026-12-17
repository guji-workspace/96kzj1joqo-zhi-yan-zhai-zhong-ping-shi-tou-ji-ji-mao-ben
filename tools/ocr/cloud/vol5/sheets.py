import pickle,json,sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'/home/user/w5')
FONT=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22)
FS=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',16)
def cell_pos(col,i):
    o=0
    for y0,y1,n,xc in (col['ys'] if col['base']=='A' else col['ysN']):
        if i<o+n: return xc,y0+(i-o+0.5)*(y1-y0)/n
        o+=n
    return None
_img={}
def page(d,p):
    k=(d,p)
    if k not in _img: _img[k]=cv2.imread(f'{d}/{p:03d}.png',0)
    return _img[k]
def crop(img,xc,yc,scale,w=36,h=48):
    H,W=img.shape; import math; x0=math.floor((xc-w)*scale); x1=x0+int(2*w*scale); y0=math.floor((yc-h)*scale); y1=y0+int(2*h*scale)
    out=np.full((y1-y0,x1-x0),255,np.uint8)
    sx0=max(0,x0); sy0=max(0,y0); sx1=min(W,x1); sy1=min(H,y1)
    if sx1>sx0 and sy1>sy0: out[sy0-y0:sy1-y0,sx0-x0:sx1-x0]=img[sy0:sy1,sx0:sx1]
    return out
def sheet(items,out,A='imgs',N='nlcw',per_row=6):
    """items: list of dict(id,page,xc,yc,label)"""
    bw,bh=2*144+6,192+26
    rows=(len(items)+per_row-1)//per_row
    bh+=22
    S=Image.new('RGB',(per_row*(bw+8),rows*(bh+8)),'white'); d=ImageDraw.Draw(S)
    for k,it in enumerate(items):
        a=crop(page(A,it['page']),it['xc'],it['yc'],1); a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
        n=crop(page(N,it['page']),it['xc'],it['yc'],2) if N else np.full_like(a,255)
        im=Image.fromarray(np.hstack([a[:192,:144],np.full((192,6),160,np.uint8),n[:192,:144]])).convert('RGB')
        x=(k%per_row)*(bw+8); y=(k//per_row)*(bh+8)
        S.paste(im,(x,y+48)); 
        # 目标行标记
        d.line([(x,y+48+96-15),(x+5,y+48+96-15)],fill=(255,0,0),width=2); d.line([(x,y+48+96+15),(x+5,y+48+96+15)],fill=(255,0,0),width=2)
        d.text((x+2,y+1),f"{it['id']} {it['label']}",font=FONT,fill=(0,0,160)); d.text((x+2,y+25),it.get('ctx',''),font=FS,fill=(120,0,0))
        d.rectangle([x,y+47,x+bw-1,y+48+192],outline=(200,200,200))
    S.save(out)
