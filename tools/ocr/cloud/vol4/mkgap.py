import json,sys
sys.path.insert(0,'.')
from gaps import *
N=70
def sel():
    g=[x for x in gaps() if not x['S']]
    return g
def build(n):
    g=sel()[n*N:(n+1)*N]; offs=json.load(open('clr2_off.json'))
    items=[]
    for x in g:
        a,b=x['a'],x['b']
        bx=[min(a['box'][0],b['box'][0]),a['box'][1],max(a['box'][2],b['box'][2]),b['box'][3]]
        c=dict(p=x['p'],x=(bx[0]+bx[2])/2,y=(bx[1]+bx[3])/2,box=bx)
        items.append((c,f"{a['ch']}[{x['skip'][:6]}]{b['ch']}"))
    sheet(items,f'/home/user/work/sh/gap_{n}.png',offs=offs)
    return g
if __name__=='__main__':
    n=int(sys.argv[1]); g=build(n); print(len(sel()),len(g))
    for j,x in enumerate(g): print(j,x['p'],x['col'],x['i0'],x['between'],x['a']['ch'],x['skip'],x['b']['ch'],end=' | ')
