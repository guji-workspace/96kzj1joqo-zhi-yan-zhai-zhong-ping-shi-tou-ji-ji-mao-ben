import json, cv2, os
S0=2; S=1.5
os.makedirs('/home/user/work/clr2',exist_ok=True); off={}
for p in range(238,314):
    f=f'/home/user/work/clr/{p:03d}.png'
    if not os.path.exists(f): continue
    d=json.load(open(f's2/{p:03d}_step2.json'))
    if not d.get('body'): continue
    bx,by,bw,bh=d['body']; x0=max(0,bx-30); y0=max(0,by-30); x1=min(827,bx+bw+30); y1=min(1170,by+bh+30)
    a=cv2.imread(f,0)[int(y0*S0):int(y1*S0),int(x0*S0):int(x1*S0)]
    a=cv2.resize(a,None,fx=S/S0,fy=S/S0,interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'/home/user/work/clr2/{p:03d}.png',a); off[p]=(x0,y0)
json.dump(off,open('clr2_off.json','w')); print(len(off))
