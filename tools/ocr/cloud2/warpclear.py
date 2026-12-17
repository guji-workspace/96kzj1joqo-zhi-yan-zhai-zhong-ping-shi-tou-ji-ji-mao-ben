#!/usr/bin/env python3
"""清晰图列：按 step2 折线 + SIFT 单应矩阵，把国图陶洙本灰度扫描 warp 成与现图同样的拉直列图（3×）。
用法: warpclear.py <s2目录> <match.json> <nlc页图目录> <输出目录> <页...>"""
import sys, os, json, numpy as np, cv2
def main(s2,mj,nd,out,pages,scale=3):
    M=json.load(open(mj)); os.makedirs(out,exist_ok=True)
    for p in pages:
        if str(p) not in M: continue
        d=json.load(open(f'{s2}/{p:03d}_step2.json'))
        if not d.get('cols_right_to_left'): continue
        m=M[str(p)]; H=np.array(m['H']); nlc=cv2.imread(f"{nd}/{m['nlc']:03d}.png",0)
        bx,by,bw,bh=d['body']; ys=d['band_y']; pad=14
        y0=by-pad; y1=by+bh+pad
        Y=np.arange(y0,y1,1.0/scale)
        for k,c in enumerate(d['cols_right_to_left'],1):
            xl=np.interp(Y,ys,c['left']); xr=np.interp(Y,ys,c['right'])
            Wd=int(round(max(r-l for l,r in zip(xl,xr))))+6
            u=(np.arange(Wd*scale)/scale)-3
            ax=xl[:,None]+u[None,:]*((xr-xl)/max(Wd-6,1))[:,None]
            ay=np.repeat(Y[:,None],Wd*scale,1)
            den=H[2,0]*ax+H[2,1]*ay+H[2,2]
            mx=((H[0,0]*ax+H[0,1]*ay+H[0,2])/den).astype(np.float32)
            my=((H[1,0]*ax+H[1,1]*ay+H[1,2])/den).astype(np.float32)
            g=cv2.remap(nlc,mx,my,cv2.INTER_CUBIC,borderValue=255)
            bg=np.percentile(g,80); ink=np.percentile(g,3)
            e=np.clip((g.astype(float)-ink)*255/max(bg-ink-15,1),0,255).astype(np.uint8)
            cv2.imwrite(f'{out}/p{p:04d}c{k:02d}.png',e)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],list(map(int,sys.argv[5:])))
