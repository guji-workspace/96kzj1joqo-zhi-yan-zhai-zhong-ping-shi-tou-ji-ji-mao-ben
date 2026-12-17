import json,sys
from PIL import Image,ImageDraw,ImageFont
FONT=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',17)
FS=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',13)
D=json.load(open('/work/D.json'))
_cache={}
def col(img):
    if img not in _cache: _cache[img]=Image.open(f'/work/img/{img}.jpg').convert('L')
    return _cache[img]
SC=1.35; CW=160; PAD=0.6
HW=0.052   # half window (ratio of column height)
def cell(key,i,label_lines,idx,CH=None):
    v=D['cols'][key]; im=col(v['img']); W,H=im.size
    y0,y1=v['chars'][i][4]; yc=(y0+y1)/2; hh=min(max(y1-y0,0.02),0.045)
    a=int((yc-HW)*H); b=int((yc+HW)*H)
    sc=CW/W; c=im.crop((0,max(a,0),W,min(b,H))).resize((CW,int((min(b,H)-max(a,0))*sc)))
    cc=Image.new('RGB',(CW,CH),'#ddd'); cc.paste(c.convert('RGB'),(0,18+int((max(a,0)-a)*sc)))
    d=ImageDraw.Draw(cc)
    ya=18+int((yc-hh/2)*H*sc-a*sc); yb=18+int((yc+hh/2)*H*sc-a*sc)
    for x0 in (0,CW-9): d.line([(x0,ya),(x0+8,ya)],fill='red',width=2);d.line([(x0,yb),(x0+8,yb)],fill='red',width=2)
    d.text((2,0),f'{idx}',fill='blue',font=FS)
    d.text((28,0),label_lines,fill='black',font=FS)
    return cc
def sheet(items,path,ncol=7):
    CH=int(2*HW*1500*CW/118)+22
    cells=[cell(k,i,l,n,CH) for n,(k,i,l) in enumerate(items)]
    w=CW+4; rows=(len(cells)+ncol-1)//ncol
    S=Image.new('RGB',(w*ncol,(CH+4)*rows),'#888')
    for n,c in enumerate(cells): S.paste(c,((n%ncol)*w,(n//ncol)*(CH+4)))
    S.save(path)
def ctx(k,i):
    ch=D['cols'][k]['chars']
    p=ch[i-1][0] if i>0 else '·'; n=ch[i+1][0] if i+1<len(ch) else '·'
    return f"{p}[{ch[i][0]}]{n}"
