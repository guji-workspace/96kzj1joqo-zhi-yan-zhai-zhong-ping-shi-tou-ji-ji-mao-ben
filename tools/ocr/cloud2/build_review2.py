#!/usr/bin/env python3
import json, sys, os, cv2, numpy as np, re
sys.path.insert(0,'/home/user/96kzj1joqo-zhi-yan-zhai-zhong-ping-shi-tou-ji-ji-mao-ben/tools/ocr')
from pos_dp import boxes_n
W='/tmp/w2/'; OUT=sys.argv[1]
for d in ('img','imgA'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
vote=json.load(open(W+'vol2_vote.json',encoding='utf-8'))
data={}
CF={x[0] for x in json.load(open(W+'colflag.json'))}
def sm(g): 
    return cv2.resize(g,(round(g.shape[1]*1500/g.shape[0]),1500),interpolation=cv2.INTER_AREA)
for k,chars in vote.items():
    p,c=int(k[1:5]),int(k[6:8]); name=k; key=f'{p}-{c}'
    a=cv2.imread(f'{W}cols/{name}.png',0)
    cl=cv2.imread(f'{W}clear/{name}.png',0)
    if cl is None: cl=a
    ar=sm(a); cr=sm(cl)
    cv2.imwrite(f'{OUT}/imgA/{name}.jpg',ar,[cv2.IMWRITE_JPEG_QUALITY,70]); cv2.imwrite(f'{OUT}/img/{name}.jpg',cr,[cv2.IMWRITE_JPEG_QUALITY,70])
    H=a.shape[0]
    ys=[[round(x/H,4),round(y/H,4)] for x,y in boxes_n(a,len(chars))] if chars else []
    f=lambda t:'ok' if t in 'AB' else t
    data[key]=dict(flag=1 if name in CF else 0,img=name,ar=round(ar.shape[1]/ar.shape[0],5),chars=[[x['c'],f(x['t']),x['ref'],sorted({v for v in (x['r3'],x['r2'],x['ref']) if v and v!=x['c']}),ys[i] if i<len(ys) else [0,0]] for i,x in enumerate(chars)])
t=open('/home/user/96kzj1joqo-zhi-yan-zhai-zhong-ping-shi-tou-ji-ji-mao-ben/tools/ocr/review_tpl.html',encoding='utf-8').read()
t=t.replace('己卯本第1册校对','己卯本第2册校对').replace("KEY='jimao-v1-review'","KEY='jimao-v2-review'").replace('己卯本第1册校对结果.json','己卯本第2册校对结果.json')
t=t.replace('<button data-tab="s">俗字对照</button><button data-tab="n">旁改</button>','<button id="sw">切换：清晰图/现图</button>')
t=t.replace("src:`img/${d.img}.jpg`","src:`${IMG}/${d.img}.jpg`").replace("url(img/${d.img}.jpg)","url(${IMG}/${d.img}.jpg)")
t=t.replace("const D=/*DATA*/null,","let IMG='img';const D=/*DATA*/null,")
t=t.replace("stat();show('t');","$('#sw').onclick=()=>{IMG=IMG=='img'?'imgA':'img';$('#sw').textContent=IMG=='img'?'现在：清晰图（点我切到现图）':'现在：现图（点我切到清晰图）';show('t')};$('#sw').textContent='现在：清晰图（点我切到现图）';\nstat();show('t');")
t=t.replace('红色：图像几路意见不一，请看图定。黄色：图像三路一致但和参校本不同，可能是异文、本书写法或认错。无底色的也可以点开改。','红色：现图、清晰图、参校本对不齐，请看图定。橙色：现图和清晰图读法一致，但和参校本不同（可能是异文、本书写法或认错；俗字照图上写的记）。带红框的整列：现图与清晰图读出的字数不一致，疑有小字夹批、叠字或漏读，请整列看图。无底色的是自动通过（现图、清晰图、参校本三者一致），也可以点开改。')
t=t.replace("el('div',{className:'col',id:'c'+k}","el('div',{className:'col'+(d.flag?' flag':''),id:'c'+k}").replace('.hint{','.col.flag{outline:3px solid #d33;outline-offset:2px}.hint{').replace('/*DATA*/null',json.dumps(dict(cols=data,notes=[]),ensure_ascii=False,separators=(',',':')))
open(OUT+'/index.html','w',encoding='utf-8').write(t); print('cols',len(data),'html',len(t))
