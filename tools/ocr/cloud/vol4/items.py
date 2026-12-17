import json,sys,os,collections
sys.path.insert(0,'.')
from classify import *
def isS(c): return bool(c['par'] or c['small'])
def make():
    cells=classify()
    for c in cells: c['t']=c['t0']      # gap 邻格不降档，缺字另做条目
    order=['cr','ar','x','Ar','ac','ac0']
    items=collections.OrderedDict()
    for t in order:
        items[t]=[c for c in cells if c['t']==t and not isS(c)]
    return cells,items
def default(c,t):
    if t in ('ac','ac0'):
        a,r=c['a'],c['r']
        if a=='向' and r in ('問','間'): return r
        if a=='室' and r=='寶': return '宝'
        if a=='毋' and r=='母': return '母'
        if a=='风' and r=='鳳': return '凤'
        if a=='清' and r=='請': return '请'
        if a=='此' and r=='些': return '些'
        if a in '之了子' and c['c']==a and (r is None or r!=a) and (c['box'][2]-c['box'][0])<0.8*50: return '^'
    return _default(c,t)
def _default(c,t):
    if t in('cr',): return c['c']
    if t in('ar','Ar','ac','ac0'): return c['a']
    return '?'
if __name__=='__main__':
    cells,items=make()
    print({t:len(v) for t,v in items.items()}, 'S-nonA',sum(1 for c in cells if isS(c) and c['t']!='A'))
    json.dump({t:[(c['p'],c['col'],c['i']) for c in v] for t,v in items.items()},open('items.json','w'))
