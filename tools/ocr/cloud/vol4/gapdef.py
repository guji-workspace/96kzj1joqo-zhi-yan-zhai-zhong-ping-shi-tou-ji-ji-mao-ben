import sys
sys.path.insert(0,'.')
from mkgap import *
def dflt(x):
    s=x['skip']; a=Ns(x['a']['ch']); b=Ns(x['b']['ch']); sn=Ns(s)
    if len(s)<=2 and all(ch in (a,b) for ch in sn): return 'D'
    if len(s)>=4: return '-'
    return '?'
if __name__=='__main__':
    n=int(sys.argv[1]); g=sel()[n*N:(n+1)*N]
    print(''.join(dflt(x) for x in g))
    print([ (j,x['skip']) for j,x in enumerate(g) if dflt(x)!='D'])
