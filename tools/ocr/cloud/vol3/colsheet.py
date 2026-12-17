import json,collections,os,sys
from PIL import Image,ImageDraw,ImageFont
wd='/work/v3'
d=json.load(open(wd+'/run/dec.json'));c=json.load(open(wd+'/run/cells.json'))
fin=json.load(open('/mnt/project-files/hlm-jimao/jimao-v3-review/逐字账本.json'))
pend=collections.defaultdict(list)
for k,v in d.items():
    if v['src']=='待人审': kk,i=k.split('#'); pend[kk].append(int(i))
keys=sorted(pend,key=lambda s:tuple(map(int,s.split('-'))))
pass
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',20)
FB=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',16)
SC=0.5; PER=6; out='/work/v3/colsheets2'; os.makedirs(out,exist_ok=True)
def piece(k):
    p,cc=map(int,k.split('-')); n=len(c[k])
    a=Image.open(f'{wd}/cols3x/p{p:04d}c{cc:02d}.png').convert('L'); b=Image.open(f'{wd}/clr3x/p{p:04d}c{cc:02d}.png').convert('L')
    a=a.resize((int(a.width*SC),int(a.height*SC))); b=b.resize((a.width,a.height))
    W=a.width*2+34+4; H=a.height+60
    t=Image.new('L',(W,H),255); d=ImageDraw.Draw(t)
    d.text((2,2),k,font=F,fill=0); d.text((2,26),f'n={n}',font=FB,fill=0)
    t.paste(a,(0,60)); t.paste(b,(a.width+2,60))
    x=a.width*2+6
    for i in range(n):
        y=60+int((i+.5)/n*a.height)-9
        red=i in pend[k]
        d.text((x,y),fin[k][i][0],font=FB,fill=0)
        if red: d.rectangle([x-2,y,x+18,y+19],outline=0)
    return t
ims=[piece(k) for k in keys]
sheets=[]
for s in range(0,len(ims),PER):
    ch=ims[s:s+PER]; W=sum(t.width for t in ch)+4*len(ch); H=max(t.height for t in ch)
    S=Image.new('L',(W,H),150); x=0
    for t in ch: S.paste(t,(x,0)); x+=t.width+4
    S.save(f'{out}/c{s//PER:02d}.png'); sheets.append(keys[s:s+PER])
json.dump(sheets,open(out+'/index.json','w')); print(len(keys),len(sheets),S.size)
