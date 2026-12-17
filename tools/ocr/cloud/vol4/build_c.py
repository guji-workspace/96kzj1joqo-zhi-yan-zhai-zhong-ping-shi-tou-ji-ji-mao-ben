import json, sys
sys.path.insert(0,'.')
from build_a import *
S=1.5
OFF=json.load(open('clr2_off.json'))
def build(readdir, outfile, pages, scale, s2dir='s2'):
    out={}
    for p in pages:
        try: v=json.load(open(f'{readdir}/{p:03d}.json'))
        except FileNotFoundError: continue
        cols,d=cols_raw(p,s2dir)
        if not cols: continue
        ox,oy=OFF[str(p)]
        for ln in v['lines']:
            ln['poly']=[[x/scale+ox,y/scale+oy] for x,y in ln['poly']]
            ln['boxes']=[[b[0]/scale+ox,b[1]/scale+oy,b[2]/scale+ox,b[3]/scale+oy] for b in ln['boxes']]
        got,orph=assign(v['lines'],cols,d['band_y'],1.0,d['body'])
        pc={k+1:col_chars(l,1.0) for k,l in got.items()}
        out[p]=dict(cols=pc,orph=len(orph))
    json.dump(out,open(outfile,'w'),ensure_ascii=False)
    return out
if __name__=='__main__':
    o=build('v6c','readC.json',range(238,314),S)
    print(len(o))
