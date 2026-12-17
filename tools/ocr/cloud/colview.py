import json,sys
from PIL import Image,ImageDraw,ImageFont
D=json.load(open('/work/D.json')); dec=json.load(open('/work/decisions.json'))
res1=json.load(open('/work/res1.json')); V6=json.load(open('/work/run/v6proj.json'))
def colimg(keys,path,scale=1.0):
    strips=[]
    for k in keys:
        im=Image.open(f"/work/img/{D['cols'][k]['img']}.jpg").convert('L'); W,H=im.size
        for a,b in ((0,0.52),(0.48,1.0)):
            c=im.crop((0,int(a*H),W,int(b*H))); strips.append(c.resize((int(c.width*scale),int(c.height*scale))))
    w=sum(s.width for s in strips)+8*len(strips); h=max(s.height for s in strips)
    S=Image.new('L',(w,h),136);x=0
    for s in strips: S.paste(s,(x,0)); x+=s.width+8
    S.save(path)
def show(k):
    ch=D['cols'][k]['chars']; out=[]
    for i,x in enumerate(ch):
        key=f'{k}#{i}'; st='.' if key in res1 else ('?' if dec.get(key,{}).get('ch')=='?' else ('R' if key not in dec else 'd'))
        out.append(f"{i}{x[0]}{'' if st=='.' else '['+st+(x[2] if x[2]!=x[0] and x[2] else '')+']'}")
    print(k,len(ch),' '.join(out))
