#!/usr/bin/env python3
"""清晰图（国图陶洙本）对页：从 PDF 抽 spreads，SIFT 对 A 页，输出每页单应矩阵。用法: nlc_match.py <taozhu.pdf> <s0> <s1> <out.json> <页...>"""
import sys, json, io, numpy as np, cv2, pymupdf as fitz
from PIL import Image
JP='/tmp/w2/jp2dir/hongloumeng-jimao_jp2/hongloumeng-jimao_%04d.jp2'
pdf,s0,s1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; pages=list(map(int,sys.argv[5:]))
d=fitz.open(pdf); sift=cv2.SIFT_create(6000)
halves=[]
import os; os.makedirs('/tmp/w2/nlc',exist_ok=True)
for n in range(s0,s1+1):        # n 为 1 起的页序（同 vol1 的 nlc_pages 编号）
    x=d[n-1].get_images(full=True)[0][0]; b=d.extract_image(x)
    im=np.array(Image.open(io.BytesIO(b['image'])).convert('L'))
    cv2.imwrite(f'/tmp/w2/nlc/{n:03d}.png',im)
    H,W=im.shape
    if W<H: continue
    for side,x0,x1 in (('R',W//2-80,W),('L',0,W//2+80)):
        h=im[:,x0:x1]; s=cv2.resize(h,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA)
        k,dd=sift.detectAndCompute(s,None)
        if dd is not None and len(k)>300: halves.append((n,side,x0,np.float32([p.pt for p in k])/.4,dd))
print('halves',len(halves),flush=True)
bf=cv2.BFMatcher(); res={}
for p in pages:
    a=np.array(Image.open(JP%p).convert('L'))
    k,dd=sift.detectAndCompute(cv2.resize(a,None,fx=1.5,fy=1.5),None)
    pts=np.float32([q.pt for q in k])/1.5; best=[]
    e=54+(p-81)//2
    for n,side,x0,hp,hd in halves:
        if abs(n-e)>4: continue
        m=[x for x,y in bf.knnMatch(dd,hd,k=2) if x.distance<.8*y.distance]
        if len(m)<12: continue
        src=np.float32([pts[x.queryIdx] for x in m]); dst=np.float32([hp[x.trainIdx] for x in m])+[x0,0]
        M,mask=cv2.findHomography(src,dst,cv2.RANSAC,12)
        if M is not None: best.append((int(mask.sum()),len(m),n,side,M))
    best.sort(key=lambda t:-t[0])
    print(p,[(b[0],b[2],b[3]) for b in best[:2]],flush=True)
    if best: res[p]={'inliers':best[0][0],'second':best[1][0] if len(best)>1 else 0,'nlc':best[0][2],'side':best[0][3],'H':best[0][4].tolist()}
    json.dump(res,open(out,'w'))
