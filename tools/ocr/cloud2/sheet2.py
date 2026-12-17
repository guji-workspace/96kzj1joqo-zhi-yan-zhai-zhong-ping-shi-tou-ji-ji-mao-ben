import json, sys, cv2, numpy as np, random
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/user/96kzj1joqo-zhi-yan-zhai-zhong-ping-shi-tou-ji-ji-mao-ben/tools/ocr')
from pos_dp import boxes_n
W='/tmp/w2/'
vote=json.load(open(W+'vol2_vote.json',encoding='utf-8'))
font=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22) if __import__('os').path.exists('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc') else None
def tiles(items,path,ncol=10,src='cols'):
    T=[]
    for k,i in items:
        a=cv2.imread(f'{W}{src}/{k}.png',0); H=a.shape[0]; n=len(vote[k])
        bx=boxes_n(cv2.imread(f'{W}cols/{k}.png',0),n); y0,y1=bx[i]; 
        h=a.shape[0]/cv2.imread(f'{W}cols/{k}.png',0).shape[0]
        y0,y1=int(y0*h),int(y1*h); c=(y0+y1)//2; hh=int(0.64*a.shape[1])
        t=a[max(0,c-hh):c+hh]; t=cv2.resize(t,(100,int(100*t.shape[0]/t.shape[1]*0.45)) if False else (90,int(90*t.shape[0]/t.shape[1])))
        t=cv2.copyMakeBorder(t,0,0,0,0,cv2.BORDER_CONSTANT); 
        pad=np.full((110,90),255,np.uint8); h2=min(110,t.shape[0]); pad[:h2]=t[:h2]
        im=Image.fromarray(pad).convert('RGB'); d=ImageDraw.Draw(im)
        x=vote[k][i]; d.rectangle([0,0,89,109],outline=(160,160,160))
        T.append((im,f"{k[1:5]}-{k[6:8]}#{i}",x['c']))
    rows=[]; 
    S=Image.new('RGB',(ncol*96,((len(T)+ncol-1)//ncol)*150),'white'); dr=ImageDraw.Draw(S)
    for j,(im,lab,ch) in enumerate(T):
        X=(j%ncol)*96; Y=(j//ncol)*150; S.paste(im,(X+3,Y)); dr.text((X+3,Y+112),f"{j} {ch}",fill=(200,0,0),font=font)
    S.save(path)
    return [t[1] for t in T]
if __name__=='__main__':
    pass
