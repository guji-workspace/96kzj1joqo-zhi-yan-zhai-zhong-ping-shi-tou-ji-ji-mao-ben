import sys, json
sys.path.insert(0,'/home/user/work')
import cv2
from PIL import Image, ImageDraw, ImageFont
import render2 as R
W='/tmp/w2/'
cf=json.load(open(W+'colflag.json'))
def panel(k):
    a=cv2.imread(f'{W}cols/{k}.png',0); H,Wd=a.shape
    p=int(k[1:5]); c=int(k[6:8]); ch=R.vote[k]; ys=R.D[f'{p}-{c}']['chars']
    tp=Image.new('RGB',(70,H),'white'); d=ImageDraw.Draw(tp)
    for i,x in enumerate(ch):
        y0,y1=ys[i][4]; cy=(y0+y1)/2*H
        d.text((26,cy-15),x['c'],fill=(210,0,0) if x['t'] not in 'AB' else (40,40,40),font=R.F)
        d.text((0,cy-6),str(i),fill=(0,0,200),font=R.FS)
    im=Image.fromarray(a).convert('RGB'); pan=Image.new('RGB',(Wd+70+10,H+30),(200,200,200)); pan.paste(im,(0,30)); pan.paste(tp,(Wd,30))
    ImageDraw.Draw(pan).text((4,4),k,fill=(0,120,0),font=R.FS)
    return pan
def batch(i,n=7):
    ks=[x[0] for x in cf[i*n:(i+1)*n]]
    ps=[panel(k) for k in ks]
    Hm=max(p.height for p in ps); full=Image.new('RGB',(sum(p.width for p in ps),Hm),'white'); x=0
    for p in ps: full.paste(p,(x,0)); x+=p.width
    full=full.resize((int(full.width*.85),int(full.height*.85)),Image.LANCZOS)
    full.save(f'{W}view/col_b{i}.png'); print(ks)
if __name__=='__main__': batch(int(sys.argv[1]))
