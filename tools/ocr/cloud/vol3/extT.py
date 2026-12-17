import pymupdf, io, sys
from PIL import Image
from multiprocessing import Pool
def work(rng):
    d=pymupdf.open('dl/taozhu.pdf')
    for i in rng:
        b=d.extract_image(d[i].get_images()[0][0])
        im=Image.open(io.BytesIO(b['image'])).convert('L')
        im.resize((int(im.width*.4),int(im.height*.4)),Image.LANCZOS).save(f'T/{i:03d}.jpg',quality=88)
if __name__=='__main__':
    idx=list(range(617)); ch=[idx[k::4] for k in range(4)]
    with Pool(4) as p: p.map(work,ch)
