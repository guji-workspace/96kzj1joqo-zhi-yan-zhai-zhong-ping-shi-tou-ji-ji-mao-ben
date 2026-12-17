import cv2, json, numpy as np, os
S=json.load(open('seg.json'))
os.makedirs('cols',exist_ok=True)
cols={}   # key p-c (c=1 rightmost)
for pk,s in S.items():
    p=int(pk)
    if s['blank']: continue
    gaps=s['gaps']; ink=list(s['col_ink']); ys=s['band_y']
    # gaps has len(cols)+1 after trimming? check
    kinds=list(s['kinds'])
    # gaps: right->left; cols between consecutive gaps
    nc=len(gaps)-1
    ink=ink[:nc]
    while nc>10:
        # drop lower-ink end
        if ink[0]<=ink[-1]: gaps=gaps[1:]; ink=ink[1:]
        else: gaps=gaps[:-1]; ink=ink[:-1]
        nc-=1
    g=cv2.imread(f'A/{p:03d}.png',0); H,W=g.shape
    y0=max(0,s['body'][1]-12); y1=min(H,s['body'][3]+12)
    pitch=s['pitch']; cw=int(round(pitch))
    for c in range(nc):
        r,l=gaps[c],gaps[c+1]
        strip=np.full((y1-y0,cw+16),255,np.uint8)
        for y in range(y0,y1):
            xr=np.interp(y,ys,r); xl=np.interp(y,ys,l)
            # take from xl-8 .. xl-8+cw+16 relative to left gap, but scale to gap width
            xs=np.linspace(xl-8,xr+8,cw+16)
            xi=np.clip(np.round(xs).astype(int),0,W-1)
            strip[y-y0]=g[y,xi]
        cols[f'{p}-{c+1}']=dict(page=p,col=c+1,y0=y0,y1=y1,ink=ink[c])
        cv2.imwrite(f'cols/p{p:04d}c{c+1:02d}.png',strip)
json.dump(cols,open('cols.json','w'))
print(len(cols))
