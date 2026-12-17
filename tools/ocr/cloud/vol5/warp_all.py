import json,cv2,numpy as np
m=json.load(open('nlc_match.json'))
S=2
for p,v in m.items():
    nlc=cv2.imread(f"nlc/{v['nlc']:03d}.png",0); H=np.array(v['H'])
    A=cv2.imread(f'imgs/{int(p):03d}.png',0); h,w=A.shape
    T=H@np.array([[1/S,0,0],[0,1/S,0],[0,0,1]])
    g=cv2.warpPerspective(nlc,T,(w*S,h*S),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderValue=255)
    bg=np.percentile(g,80); ink=np.percentile(g,3)
    e=np.clip((g.astype(float)-ink)*255/max(bg-ink-15,1),0,255).astype(np.uint8)
    cv2.imwrite(f'nlcw/{int(p):03d}.png',e)
print('done')
