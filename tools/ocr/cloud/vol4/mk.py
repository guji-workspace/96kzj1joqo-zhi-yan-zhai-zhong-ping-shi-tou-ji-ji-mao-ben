import json,sys,os
sys.path.insert(0,'.')
from items import *; from sheets import *
N=70
_cache={}
def get():
    if 'x' not in _cache:
        cells,items=make(); _cache['x']=(cells,items,json.load(open('clr2_off.json')))
    return _cache['x']
def lab(c): return f"a{c['a'][:2]} c{(c['c'] or '-')[:2]} r{c['r'] or '-'}"
def build(t,n):
    cells,items,offs=get()
    sel=items[t][n*N:(n+1)*N]
    os.makedirs('/home/user/work/sh',exist_ok=True)
    sheet([(c,lab(c)) for c in sel],f'/home/user/work/sh/{t}_{n}.png',offs=offs)
    return sel
if __name__=='__main__':
    t=sys.argv[1]; n=int(sys.argv[2]); sel=build(t,n)
    print(t,n,len(sel),'defaults:',''.join(default(c,t) for c in sel))
