#!/usr/bin/env python3
"""看图页：render2.py <页> <输出前缀>  每页出上/下两半图 + 待审格清单文字"""
import sys, json, re, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W='/tmp/w2/'
vote=json.load(open(W+'vol2_vote.json',encoding='utf-8'))
html=open('/tmp/w2/out2/index.html',encoding='utf-8').read()
m=re.search(r'const D=(\{.*?\}), KEY=',html,re.S); D=json.loads(m.group(1))['cols']
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',30); FS=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',14)
FULL=False
def render(p,pref,dec=None):
    ks=sorted([k for k in vote if int(k[1:5])==p],key=lambda k:-int(k[6:8]))  # 右→左
    panels=[]; lines=[]
    for k in ks:
        a=cv2.imread(f'{W}cols/{k}.png',0); H,Wd=a.shape
        key=f'{p}-{int(k[6:8])}'; ch=vote[k]; ys=D[key]['chars']
        tp=Image.new('RGB',(52,H),'white'); d=ImageDraw.Draw(tp)
        for i,x in enumerate(ch):
            y0,y1=ys[i][4]; c=(y0+y1)/2*H
            flag=x['t'] not in 'AB'
            col=(210,0,0) if flag else (60,60,60)
            d.text((16,c-15),x['c'],fill=col,font=F)
            if flag: d.text((0,c-6),str(i),fill=(0,0,200),font=FS)
            if flag:
                lines.append(f"c{int(k[6:8])}#{i} {x['c']}|{x['r3'] or '-'}|{x['ref'] or '-'}")
        im=Image.fromarray(a).convert('RGB'); pan=Image.new('RGB',(Wd+52+10,H),(200,200,200)); pan.paste(im,(0,0)); pan.paste(tp,(Wd,0)); panels.append(pan)
    if not panels: return lines
    full=Image.new('RGB',(sum(x.width for x in panels),panels[0].height),'white'); x=0
    for pn in panels: full.paste(pn,(x,0)); x+=pn.width
    H=full.height; h2=H//2
    if FULL:
        full=full.resize((int(full.width*0.82),int(full.height*0.82)),Image.LANCZOS); full.save(f'{pref}_full.png'); return lines
    full.crop((0,0,full.width,h2+60)).save(f'{pref}_a.png'); full.crop((0,h2-60,full.width,H)).save(f'{pref}_b.png')
    return lines
if __name__=='__main__':
    p=int(sys.argv[1]); FULL=len(sys.argv)>2; L=render(p,f'/tmp/w2/view/p{p}')
    print(len(L)); print('\n'.join(L))
