import numpy as np, pymupdf
from PIL import Image
_d=None
def page(p):
    global _d
    if _d is None: _d=pymupdf.open('/home/user/work/jimao.pdf')
    z=827/595.0
    pix=_d[p].get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY)
    return Image.frombytes('L',(pix.width,pix.height),pix.samples)
def grid(im):
    a=255-np.array(im).astype(float)
    prof=a[250:1100].sum(0); k=np.ones(9)/9; prof=np.convolve(prof,k,'same')
    best=None
    for pitch in np.arange(52,60,0.5):
        for x1 in range(560,700,2):
            xs=x1-pitch*np.arange(10)
            if xs.min()<40: continue
            mid=xs[:-1]-pitch/2
            s=sum(prof[int(round(x))] for x in xs)-sum(prof[int(round(x))] for x in mid)*1.0
            if best is None or s>best[0]: best=(s,x1,pitch)
    return best[1],best[2]
if __name__=='__main__':
    for p in (313,314,317,330):
        im=page(p); print(p,grid(im))
