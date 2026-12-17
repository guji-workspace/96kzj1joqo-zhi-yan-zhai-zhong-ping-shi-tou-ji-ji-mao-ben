import pickle,json,sys,collections,os
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'.')
FN=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',13)
FB=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',15)
cells,dec=pickle.load(open('final.pkl','rb')); offs=json.load(open('clr2_off.json'))
byc=collections.defaultdict(list)
for c in cells: byc[(c['p'],c['col'])].append(c)
S=1.5
PL=set(k for k,v in json.load(open('ledger.json')).items() if v['ch']=='?')
_im={}
def clr(p):
    if p not in _im: _im[p]=cv2.imread(f'/home/user/work/clr2/{p:03d}.png',0)
    return _im[p]
def key(c): return f"{c['p']}-{c['col']}#{c['i']}"
def strips(p,col):
    cs=byc[(p,col)]; ox,oy=offs[str(p)]; im=clr(p)
    x0=min(c['box'][0] for c in cs)-22; x1=max(c['box'][2] for c in cs)+22
    y0=min(c['box'][1] for c in cs)-10; y1=max(c['box'][3] for c in cs)+10
    ym=(y0+y1)/2
    out=[]
    for (a,b) in ((y0,ym+25),(ym-25,y1)):
        X0=int((x0-ox)*S);X1=int((x1-ox)*S);Y0=int((a-oy)*S);Y1=int((b-oy)*S)
        crop=np.full((Y1-Y0,X1-X0),255,np.uint8)
        sx0,sy0=max(X0,0),max(Y0,0);sx1,sy1=min(X1,im.shape[1]),min(Y1,im.shape[0])
        crop[sy0-Y0:sy1-Y0,sx0-X0:sx1-X0]=im[sy0:sy1,sx0:sx1]
        rgb=Image.fromarray(crop).convert('RGB'); d=ImageDraw.Draw(rgb)
        for c in cs:
            k=key(c)
            if not (k in PL): continue
            bx=c['box']
            if not (a-5<=(bx[1]+bx[3])/2<=b+5): continue
            xa=(bx[0]-ox)*S-X0;xb=(bx[2]-ox)*S-X0;ya=(bx[1]-oy)*S-Y0;yb=(bx[3]-oy)*S-Y0
            d.rectangle([xa,ya,xb,yb],outline=(255,0,0),width=1)
            d.text((xa+1,ya),str(c['i']),fill=(0,0,255),font=FN)
        out.append(rgb)
    return out
def render(cols,path):
    imgs=[]
    for (p,col) in cols:
        ss=strips(p,col)
        H=max(s.height for s in ss); W=sum(s.width for s in ss)+6
        tile=Image.new('RGB',(W,H+22),(255,255,255)); x=0
        for s in ss: tile.paste(s,(x,22)); x+=s.width+6
        ImageDraw.Draw(tile).text((2,2),f'{p}-{col}',fill=(0,0,0),font=FB)
        imgs.append(tile)
    W=sum(t.width for t in imgs)+8*len(imgs); H=max(t.height for t in imgs)
    sh=Image.new('RGB',(W,H),(150,150,150)); x=0
    for t in imgs: sh.paste(t,(x,0)); x+=t.width+8
    sh.save(path)
def hints(p,col):
    cs=byc[(p,col)]; out=[]
    for c in cs:
        d=dec[key(c)]
        if d['lv']=='pending': out.append(f"{c['i']}:{d['a']}{'/'+c['c'] if c['c'] and c['c']!=d['a'] else ''}{'|'+c['r'] if c['r'] else ''}[{c['t0']}]")
    return ' '.join(out)
if __name__=='__main__':
    pc=collections.Counter()
    for c in cells:
        if dec[key(c)]['lv']=='pending': pc[(c['p'],c['col'])]+=1
    order=sorted(pc,key=lambda k:(-pc[k],k))
    json.dump([list(k) for k in order],open('colorder.json','w'))
    print(len(order),order[:5],[pc[k] for k in order[:8]])
    sel=order[:2]
    render(sel,'/home/user/work/sh/col_test.png')
    for k in sel: print(k,hints(*k))
