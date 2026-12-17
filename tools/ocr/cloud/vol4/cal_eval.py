import json,re,sys,collections,os
sys.path.insert(0,'.')
import build_a, build_c, align_ref, compare
from common import *
CAL=[8,15,22,27,33,40,47,53,59,66,72,78]
# 1 读 A（cal 目录）
out={}
for p in CAL:
    v=json.load(open(f'v6a_cal/{p:03d}.json')); cols,d=build_a.cols_raw(p)
    got,orph=build_a.assign(v['lines'],cols,d['band_y'],1.0,d['body'])
    out[p]=dict(cols={k+1:build_a.col_chars(l) for k,l in got.items()},orph=len(orph))
json.dump(out,open('cal_readA.json','w'),ensure_ascii=False)
# 2 参校本对齐：回1–4，整页逐页，起点要自己找(first=True 全窗口)
align_ref.run('cal_readA.json','cal_readA_ref.json',['一','二','三','四'],CAL,jump=True)
# 3 读清晰图
OFF=json.load(open('cal_off.json')); outc={}
for p in CAL:
    v=json.load(open(f'v6c_cal/{p:03d}.json')); cols,d=build_a.cols_raw(p); ox,oy=OFF[str(p)]; sc=1.5
    for ln in v['lines']:
        ln['poly']=[[x/sc+ox,y/sc+oy] for x,y in ln['poly']]; ln['boxes']=[[b[0]/sc+ox,b[1]/sc+oy,b[2]/sc+ox,b[3]/sc+oy] for b in ln['boxes']]
    got,orph=build_a.assign(v['lines'],cols,d['band_y'],1.0,d['body'])
    outc[p]=dict(cols={k+1:build_a.col_chars(l) for k,l in got.items()})
json.dump(outc,open('cal_readC.json','w'),ensure_ascii=False)
A=json.load(open('cal_readA_ref.json')); C=json.load(open('cal_readC.json'))
cells=compare.compare(A,C)
# gap neighbors
gapadj=set()
for ps,pg in A.items():
    for k,cs in pg['cols'].items():
        prev=None
        for i,x in enumerate(cs):
            ri=x.get('ri')
            if ri is not None:
                if prev is not None and 1<ri-prev[1]<40: gapadj.add((int(ps),int(k),i)); gapadj.add((int(ps),int(k),prev[0]))
                prev=(i,ri)
# gold
t=open('/mnt/project-files/hlm-jimao/jimao-v1-review2/正文二稿.txt',encoding='utf-8').read()
pg=re.split(r'【页(\d+)】\n',t); G={int(pg[i]):pg[i+1].split('\n') for i in range(1,len(pg),2)}
bycol=collections.defaultdict(list)
for c in cells: bycol[(c['p'],c['col'])].append(c)
res=collections.defaultdict(lambda:[0,0,0]); n_nogold=0
for (p,col),cs in bycol.items():
    line=G[p][col-1] if col-1<len(G[p]) else ''
    a_s=''.join(Ns(c['a'])[:1] or '?' for c in cs); g_s=''.join(Ns(ch) for ch in line)
    P=compare.proj(a_s,g_s)
    for i,c in enumerate(cs):
        a=Ns(c['a']); cc=Ns(c['c']) if c['c'] else None; r=Ns(c['r']) if c['r'] else None
        if r and cc and a==cc==r: tt='A'
        elif r and a==r and cc is None: tt='Ar'
        elif r and a==r: tt='ar'
        elif r and cc==r: tt='cr'
        elif cc and a==cc: tt='ac' if r else 'ac0'
        else: tt='x'
        if tt=='A' and (p,col,i) in gapadj: tt='G'
        sm='S' if (c['par'] or c['small']) else '-'
        if P[i] is None: n_nogold+=1; continue
        gch=Ns(line[P[i]]); ok=(a==gch)
        res[(tt,sm)][0]+=1; res[(tt,sm)][1]+= (not ok)
        res[(tt,sm)][2]+= (not ok and (cc==gch if cc else False))
print('nogold',n_nogold)
for k in sorted(res): print(k,'n=%d  a错=%d (%.1f%%)  其中清晰图对=%d'%(res[k][0],res[k][1],100*res[k][1]/res[k][0],res[k][2]))
tot=sum(v[0] for v in res.values()); print('总',tot, 'A档',res[('A','-')][0]+res.get(('A','S'),[0])[0])
