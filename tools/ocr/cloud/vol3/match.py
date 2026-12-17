import cv2, numpy as np, pickle, json, sys
import os
halves=pickle.load(open(os.environ.get('HALVES','halves_40_330.pkl'),'rb'))
sift=cv2.SIFT_create(5000)
flann=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=50))
def match(p,cands):
    im=cv2.imread(f'A/{p:03d}.png',0)
    k,d=sift.detectAndCompute(im,None)
    if d is None: return []
    pts=np.float32([q.pt for q in k]); res=[]
    for n,side,x0,hp,hd in cands:
        try: m=[a for a,b in flann.knnMatch(d,hd,k=2) if a.distance<.75*b.distance]
        except Exception: continue
        if len(m)<12: continue
        src=np.float32([pts[a.queryIdx] for a in m]); dst=np.float32([hp[a.trainIdx] for a in m])+[x0,0]
        M,mask=cv2.findHomography(src,dst,cv2.RANSAC,10)
        if M is not None: res.append((int(mask.sum()),len(m),n,side,M))
    res.sort(key=lambda t:-t[0]); return res
if __name__=='__main__':
    r=match(int(sys.argv[1]),halves)
    print([(a,b,n,s) for a,b,n,s,_ in r[:5]])
