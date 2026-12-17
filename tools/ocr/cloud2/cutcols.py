#!/usr/bin/env python3
"""按 step2 的折线把每列拉直成一张图（灰度，宽≈列距+边，高＝正文框高+边），用法: cutcols.py <s2目录> <输出目录> <页...>
输出 pNNNNcCC.png（列号从右往左，与 step2 一致）"""
import sys, os, json, numpy as np, cv2
from PIL import Image
JP='/tmp/w2/jp2dir/hongloumeng-jimao_jp2/hongloumeng-jimao_%04d.jp2'
def main(s2,out,pages,scale=2):
    os.makedirs(out,exist_ok=True)
    for p in pages:
        d=json.load(open(f'{s2}/{p:03d}_step2.json'))
        if not d.get('cols_right_to_left'): continue
        a=np.array(Image.open(JP%p).convert('L'))
        bx,by,bw,bh=d['body']; ys=d['band_y']; pad=14
        y0=max(0,by-pad); y1=min(a.shape[0],by+bh+pad)
        Y=np.arange(y0,y1)
        for k,c in enumerate(d['cols_right_to_left'],1):
            xl=np.interp(Y,ys,c['left']); xr=np.interp(Y,ys,c['right'])
            W=int(round(max(r-l for l,r in zip(xl,xr))))+6
            u=np.arange(W)-3
            mapx=(xl[:,None]+u[None,:]*((xr-xl)/max(W-6,1))[:,None]).astype(np.float32)
            mapy=np.repeat(Y[:,None],W,1).astype(np.float32)
            g=cv2.remap(a,mapx,mapy,cv2.INTER_LINEAR,borderValue=255)
            g=cv2.resize(g,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
            Image.fromarray(g).save(f'{out}/p{p:04d}c{k:02d}.png')
if __name__=='__main__': main(sys.argv[1],sys.argv[2],list(map(int,sys.argv[3:])))
