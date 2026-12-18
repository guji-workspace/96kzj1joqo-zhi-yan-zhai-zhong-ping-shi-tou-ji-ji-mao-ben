import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/work'); sys.path.insert(0,'/tmp/ia')
import notegrid
from PIL import Image
def align(page,spread,side,S3=3.0):
    """return N-image warped into A coordinates scaled by S3 (A*S3)."""
    A=np.array(notegrid.page(page)); S=np.array(Image.open('/tmp/ia/sp%04d.jp2'%spread).convert('L')); h,w=S.shape
    sub=S[:, :w//2] if side=='L' else S[:, w//2:]
    f=A.shape[0]/sub.shape[0]; small=cv2.resize(sub,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
    sift=cv2.SIFT_create(6000); ka,da=sift.detectAndCompute(A,None); kb,db=sift.detectAndCompute(small,None)
    m=cv2.BFMatcher().knnMatch(da,db,k=2); good=[a for a,b in m if a.distance<0.8*b.distance]
    src=np.float32([kb[g.trainIdx].pt for g in good]); dst=np.float32([ka[g.queryIdx].pt for g in good])
    H,mask=cv2.findHomography(src,dst,cv2.RANSAC,3.0)   # small -> A
    inl=int(mask.sum())
    # sub(full) -> small -> A -> A*S3
    T1=np.diag([f,f,1.0]); T3=np.diag([S3,S3,1.0]); M=T3@H@T1
    out=cv2.warpPerspective(sub,M,(int(A.shape[1]*S3),int(A.shape[0]*S3)),flags=cv2.INTER_CUBIC,borderValue=255)
    return out,inl,A
if __name__=='__main__':
    out,inl,A=align(31,28,'R'); print('inliers',inl)
    Image.fromarray(out).save('/home/user/work/n31_hi.png')
    # crop col 6 area: A coords x 330-440? find via layout
    x0,x1,y0,y1=330,450,640,800
    a=cv2.resize(A[y0:y1,x0:x1],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); n=out[y0*3:y1*3,x0*3:x1*3]
    Image.fromarray(np.hstack([a,np.full((a.shape[0],8),128,np.uint8),n])).save('/home/user/work/cmp_hi.png')
