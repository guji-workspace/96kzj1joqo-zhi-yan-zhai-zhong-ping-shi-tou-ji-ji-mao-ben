import json, glob, numpy as np, cv2, sys, os, pickle
pages=[int(x) for x in sys.argv[1:]]
CEN={262:151,266:153,274:157,284:162,285:163,286:163}
W=int(os.environ.get('WIN','5')); LO=int(os.environ.get('LO','136')); HI=int(os.environ.get('HI','184')); OUT=os.environ.get('OUT','tz_match.json')
for _k in os.environ.get('CENS','').split(','):
    if _k: a,b=_k.split(':'); CEN[int(a)]=int(b)
sift=cv2.SIFT_create(5000)
cache={}
def halves(s):
    if s in cache: return cache[s]
    im=cv2.imread(f'/home/user/work/tz/{s:03d}.png',0); H,W=im.shape; out=[]
    for side,x0,x1 in (('R',W//2-80,W),('L',0,W//2+80)):
        h=im[:,x0:x1]; sm=cv2.resize(h,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA)
        k,d=sift.detectAndCompute(sm,None)
        if d is not None and len(k)>200: out.append((s,side,x0,np.float32([p.pt for p in k])/.4,d))
    cache[s]=out; return out
bf=cv2.BFMatcher()
res={}
if os.path.exists(OUT): res=json.load(open(OUT))
for p in pages:
    if str(p) in res and p not in CEN: continue
    im=cv2.imread(f'/home/user/work/jp2_png/{p:03d}.png',0) if os.path.exists(f'/home/user/work/jp2_png/{p:03d}.png') else None
    from PIL import Image
    im=np.array(Image.open(f'/home/user/work/jp2/hongloumeng-jimao_jp2/hongloumeng-jimao_{p:04d}.jp2').convert('L'))
    k,d=sift.detectAndCompute(cv2.resize(im,None,fx=1.5,fy=1.5),None)
    if d is None: continue
    pts=np.float32([q.pt for q in k])/1.5
    c=CEN.get(p,139+(p-238)//2)
    best=[]
    for s in range(max(LO,c-W),min(HI,c+W+1)):
        for n,side,x0,hp,hd in halves(s):
            m=[a for a,b in bf.knnMatch(d,hd,k=2) if a.distance<.8*b.distance]
            if len(m)<12: continue
            src=np.float32([pts[a.queryIdx] for a in m]); dst=np.float32([hp[a.trainIdx] for a in m])+[x0,0]
            M,mask=cv2.findHomography(src,dst,cv2.RANSAC,12)
            if M is not None:
                sc=float(np.sqrt(abs(np.linalg.det(M[:2,:2]))))
                if 2.6<=sc<=3.8 and abs(M[2,0])<0.002 and abs(M[2,1])<0.002: best.append((int(mask.sum()),len(m),n,side,M))
    best.sort(key=lambda t:-t[0])
    print(p,im.shape,[(b[0],b[2],b[3]) for b in best[:3]],flush=True)
    if best: res[str(p)]={'inliers':best[0][0],'tz':best[0][2],'side':best[0][3],'H':best[0][4].tolist(),'second':best[1][0] if len(best)>1 else 0}
    json.dump(res,open(OUT,'w'))
