import json, numpy as np, cv2, os, sys
CAL=[8,15,22,27,33,40,47,53,59,66,72,78]
M=json.load(open('cal_match.json')); S0=2; S=1.5
os.makedirs('/home/user/work/clr_cal',exist_ok=True); off={}
for p in CAL:
    m=M[str(p)]; tz=cv2.imread(f"/home/user/work/tz/{m['tz']:03d}.png",0)
    H=np.array(m['H']); T=H@np.diag([1/S,1/S,1])
    sc=np.sqrt(abs(np.linalg.det(H[:2,:2]))); print(p,m['tz'],m['side'],m['inliers'],'scale %.2f'%sc)
    g=cv2.warpPerspective(tz,T,(int(827*S),int(1170*S)),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderValue=255)
    bg=np.percentile(g,80); ink=np.percentile(g,3)
    e=np.clip((g.astype(float)-ink)*255/max(bg-ink-15,1),0,255).astype(np.uint8)
    d=json.load(open(f's2/{p:03d}_step2.json')); bx,by,bw,bh=d['body']
    x0=max(0,bx-30); y0=max(0,by-30); x1=min(827,bx+bw+30); y1=min(1170,by+bh+30)
    cv2.imwrite(f'/home/user/work/clr_cal/{p:03d}.png',e[int(y0*S):int(y1*S),int(x0*S):int(x1*S)]); off[p]=(x0,y0)
json.dump(off,open('cal_off.json','w'))
