import cv2, numpy as np, pickle, sys
from multiprocessing import Pool
def feat(i):
    im=cv2.imread(f'T/{i:03d}.jpg',0); H,W=im.shape
    out=[]
    sift=cv2.SIFT_create(4000)
    for side,x0,x1 in (('R',W//2-80,W),('L',0,W//2+80)):
        h=im[:,x0:x1]; s=cv2.resize(h,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        k,d=sift.detectAndCompute(s,None)
        if d is None or len(k)<200: continue
        out.append((i,side,x0,np.float32([p.pt for p in k])/.5*(1/.4)*0+np.float32([p.pt for p in k])/.5,d))
    return out
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    with Pool(4) as p: r=p.map(feat,range(lo,hi))
    halves=[h for x in r for h in x]
    pickle.dump(halves,open(f'halves_{lo}_{hi}.pkl','wb')); print(len(halves))
