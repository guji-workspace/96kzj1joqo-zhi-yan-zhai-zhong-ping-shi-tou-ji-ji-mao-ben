import cv2,numpy as np,sys,subprocess
sys.path.insert(0,'/home/user/work'); sys.path.insert(0,'/tmp/ia')
import notegrid, getspread
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
page=int(sys.argv[1]); rng=range(int(sys.argv[2]),int(sys.argv[3]))
A=np.array(notegrid.page(page)); As=cv2.resize(A,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
sift=cv2.SIFT_create(2500); ka,da=sift.detectAndCompute(As,None)
def work(idx):
    try:
        p=getspread.get(idx)
        if not p: return idx,None
        S=np.array(Image.open(p).convert('L')); h,w=S.shape; best=(0,None)
        for side,sub in (('L',S[:, :w//2]),('R',S[:, w//2:])):
            small=cv2.resize(sub,None,fx=585/sub.shape[0],fy=585/sub.shape[0],interpolation=cv2.INTER_AREA)
            kb,db=sift.detectAndCompute(small,None)
            m=cv2.BFMatcher().knnMatch(da,db,k=2); good=[a for a,b in m if a.distance<0.8*b.distance]
            if len(good)<8: continue
            src=np.float32([ka[g.queryIdx].pt for g in good]); dst=np.float32([kb[g.trainIdx].pt for g in good])
            H,mask=cv2.findHomography(src,dst,cv2.RANSAC,4.0)
            if H is not None and int(mask.sum())>best[0]: best=(int(mask.sum()),side)
        return idx,best
    except Exception as e: return idx,str(e)
with ThreadPoolExecutor(6) as ex:
    for idx,r in ex.map(work,rng): print(idx,r,flush=True)
