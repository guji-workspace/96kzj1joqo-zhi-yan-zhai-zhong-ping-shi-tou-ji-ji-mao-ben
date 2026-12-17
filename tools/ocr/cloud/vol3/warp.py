import cv2, json, numpy as np, pymupdf, io, os
from PIL import Image
from multiprocessing import Pool
S=json.load(open('seg.json')); C=json.load(open('cols.json')); Mt=json.load(open('match.json'))
def trim_gaps(s):
    gaps=s['gaps']; ink=list(s['col_ink']); nc=len(gaps)-1; ink=ink[:nc]
    while nc>10:
        if ink[0]<=ink[-1]: gaps=gaps[1:]; ink=ink[1:]
        else: gaps=gaps[:-1]; ink=ink[:-1]
        nc-=1
    return gaps
def work(pages):
    d=pymupdf.open('dl/taozhu.pdf')
    for p in pages:
        s=S[str(p)]; gaps=trim_gaps(s); ys=s['band_y']
        a,b,n,side,H=Mt[str(p)][0]; H=np.array(H)
        im=Image.open(io.BytesIO(d.extract_image(d[n].get_images()[0][0])['image'])).convert('L'); T=np.array(im)
        g=cv2.imread(f'A/{p:03d}.png',0)
        y0=max(0,s['body'][1]-12); y1=min(g.shape[0],s['body'][3]+12); cw=int(round(s['pitch'])); Wn=cw+16
        ii=np.arange(y0*3,y1*3)/3.0
        for c in range(len(gaps)-1):
            r,l=np.array(gaps[c]),np.array(gaps[c+1])
            xr=np.interp(ii,ys,r); xl=np.interp(ii,ys,l)
            jj=np.linspace(0,1,Wn*3)
            X=(xl-8)[:,None]+((xr+8)-(xl-8))[:,None]*jj[None,:]
            Y=np.repeat(ii[:,None],Wn*3,1)
            # A strip at 3x
            ma=cv2.remap(g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC,borderValue=255)
            cv2.imwrite(f'cols3x/p{p:04d}c{c+1:02d}.png',ma)
            P=np.stack([X.ravel(),Y.ravel(),np.ones(X.size)],0)
            Q=H@P; qx=(Q[0]/Q[2]/0.4).reshape(X.shape); qy=(Q[1]/Q[2]/0.4).reshape(X.shape)
            mc=cv2.remap(T,qx.astype(np.float32),qy.astype(np.float32),cv2.INTER_CUBIC,borderValue=255)
            bg=np.percentile(mc,80); ink=np.percentile(mc,3)
            e=np.clip((mc.astype(float)-ink)*255/max(bg-ink-15,1),0,255).astype(np.uint8)
            cv2.imwrite(f'clr3x/p{p:04d}c{c+1:02d}.png',e)
if __name__=='__main__':
    pages=[p for p in map(int,S) if not S[str(p)]['blank']]
    with Pool(4) as pool: pool.map(work,[pages[k::4] for k in range(4)])
    print(len(os.listdir('cols3x')),len(os.listdir('clr3x')))
