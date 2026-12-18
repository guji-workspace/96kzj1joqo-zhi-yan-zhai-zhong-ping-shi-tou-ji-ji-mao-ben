import cv2,numpy as np,sys,json
sys.path.insert(0,'/home/user/work'); sys.path.insert(0,'/tmp/ia')
import notegrid, getspread
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
pages=list(range(3,81))
need=sorted({i for p in pages for i in range((p+25)//2-4,(p+25)//2+5)}|set(range(15,30)))
with ThreadPoolExecutor(6) as ex: list(ex.map(lambda i:getspread.get(i) if not __import__('os').path.exists('/tmp/ia/sp%04d.jp2'%i) else 1,need))
sift=cv2.SIFT_create(2500)
HALF={}
def half(idx):
    S=np.array(Image.open('/tmp/ia/sp%04d.jp2'%idx).convert('L')); h,w=S.shape; r={}
    for side,sub in (('L',S[:, :w//2]),('R',S[:, w//2:])):
        small=cv2.resize(sub,None,fx=585/sub.shape[0],fy=585/sub.shape[0],interpolation=cv2.INTER_AREA)
        r[side]=sift.detectAndCompute(small,None)
    return r
for i in need:
    try: HALF[i]=half(i)
    except Exception as e: print('skip',i,e)
bf=cv2.BFMatcher()
def inl(ka,da,kb,db):
    if da is None or db is None or len(da)<8 or len(db)<8: return 0
    m=bf.knnMatch(da,db,k=2); good=[a for a,b in (x for x in m if len(x)==2) if a.distance<0.8*b.distance]
    if len(good)<8: return 0
    src=np.float32([ka[g.queryIdx].pt for g in good]); dst=np.float32([kb[g.trainIdx].pt for g in good])
    H,mask=cv2.findHomography(src,dst,cv2.RANSAC,4.0); return 0 if H is None else int(mask.sum())
res={}
for p in pages:
    A=np.array(notegrid.page(p)); As=cv2.resize(A,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA); ka,da=sift.detectAndCompute(As,None)
    f=(p+25)//2; best=(0,None,None)
    cands=[f]+[f+d for d in (1,-1,2,-2,3,-3,4,-4)]
    for pass_,cs in enumerate((cands,[i for i in need if i not in cands])):
        for idx in cs:
            if idx not in HALF: continue
            for side in 'LR':
                n=inl(ka,da,*HALF[idx][side])
                if n>best[0]: best=(n,idx,side)
        if best[0]>=60: break
    res[p]=best; print(p,best,flush=True)
json.dump({str(k):v for k,v in res.items()},open('/home/user/work/map_v1.json','w'))
