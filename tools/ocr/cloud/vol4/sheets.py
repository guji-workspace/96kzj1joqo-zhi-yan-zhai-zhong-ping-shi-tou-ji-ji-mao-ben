import json, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FNT=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',14)
FNS=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',12)
S=1.5; CW,CH,LB=96,174,34
_c={}
def img(p,clrdir,offs):
    k=(p,clrdir)
    if k not in _c: _c[k]=cv2.imread(f'{clrdir}/{p:03d}.png',0)
    return _c[k],offs[str(p)]
def cell(c,idx,label,clrdir,offs):
    im,(ox,oy)=img(c['p'],clrdir,offs)
    xc=(c['x']-ox)*S; yc=(c['y']-oy)*S
    x0=int(xc-CW/2); y0=int(yc-CH/2)
    H,W=im.shape; canvas=np.full((CH,CW),200,np.uint8)
    sx0,sy0=max(x0,0),max(y0,0); sx1,sy1=min(x0+CW,W),min(y0+CH,H)
    if sx1>sx0 and sy1>sy0: canvas[sy0-y0:sy1-y0,sx0-x0:sx1-x0]=im[sy0:sy1,sx0:sx1]
    rgb=Image.fromarray(canvas).convert('RGB'); d=ImageDraw.Draw(rgb)
    b=c['box']; ya=(b[1]-oy)*S-y0; yb=(b[3]-oy)*S-y0
    xa=(b[0]-ox)*S-x0; xb=(b[2]-ox)*S-x0
    d.rectangle([xa-2,ya,xb+2,yb],outline=(255,0,0),width=2)
    out=Image.new('RGB',(CW,CH+LB),(255,255,255)); out.paste(rgb,(0,0)); d=ImageDraw.Draw(out)
    d.text((2,CH+1),str(idx),fill=(0,0,255),font=FNS); d.text((2,CH+16),label,fill=(0,0,0),font=FNS)
    return out
def sheet(items,path,clrdir='/home/user/work/clr2',offs=None,ncol=10):
    cells=[cell(c,n,l,clrdir,offs) for n,(c,l) in enumerate(items)]
    w=CW+3; h=CH+LB+3; rows=(len(cells)+ncol-1)//ncol
    S_=Image.new('RGB',(w*ncol,h*rows),(120,120,120))
    for n,cl in enumerate(cells): S_.paste(cl,((n%ncol)*w,(n//ncol)*h))
    S_.save(path)
