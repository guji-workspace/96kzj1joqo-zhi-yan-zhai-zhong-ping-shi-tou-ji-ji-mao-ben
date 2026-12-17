import json,numpy as np
def load_lines(d,p,scale=1.0):
    j=json.load(open(f'{d}/{p:03d}.json'))
    out=[]
    for po,t,s in zip(j['polys'],j['texts'],j['scores']):
        xs=[q[0]/scale for q in po]; ys=[q[1]/scale for q in po]
        out.append(dict(t=t,s=s,xc=float(np.mean(xs)),x0=min(xs),x1=max(xs),y0=min(ys),y1=max(ys),w=max(xs)-min(xs)))
    return out
def col_bounds(L):
    g=np.array(L['gaps'],float); by=np.array(L['band_y'],float)
    return g,by
def assign(lines,L):
    """返回 cols: list of dict(main=[lines], small=[lines]), out=[lines]"""
    g,by=col_bounds(L); n=len(L['kinds']); cols=[dict(main=[],small=[]) for _ in range(n)]; out=[]
    for ln in lines:
        ym=(ln['y0']+ln['y1'])/2
        xs=[np.interp(ym,by,g[k]) for k in range(n+1)]
        k=None
        for i in range(n):
            if xs[i+1]-3<=ln['xc']<=xs[i]+3: k=i; break
        if k is None: out.append(ln); continue
        n_=len(ln['t']); pitch=(ln['y1']-ln['y0'])/max(n_,1); big=(pitch>=26.5 and ln['w']>=33) if n_>=3 else (ln['w']>=33 and (ln['y1']-ln['y0'])>=32)
        cols[k]['main' if big else 'small'].append(ln)
    for c in cols:
        c['main'].sort(key=lambda l:l['y0']); c['small'].sort(key=lambda l:(-l['xc'],l['y0']))
    return cols,out
