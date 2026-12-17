import json, numpy as np, cv2, os, sys
M=json.load(open('tz_match.json')); S=2
os.makedirs('/home/user/work/clr',exist_ok=True)
for p in sorted(map(int,M)):
    out=f'/home/user/work/clr/{p:03d}.png'
    if os.path.exists(out): continue
    m=M[str(p)]; tz=cv2.imread(f"/home/user/work/tz/{m['tz']:03d}.png",0)
    H=np.array(m['H'])           # A(x,y)->tz
    W,Hh=827*S,1170*S
    T=H@np.diag([1/S,1/S,1])
    g=cv2.warpPerspective(tz,T,(W,Hh),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderValue=255)
    bg=np.percentile(g,80); ink=np.percentile(g,3)
    e=np.clip((g.astype(float)-ink)*255/max(bg-ink-15,1),0,255).astype(np.uint8)
    cv2.imwrite(out,e)
print('ok')
