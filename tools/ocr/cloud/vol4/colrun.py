import sys,json,re,os
sys.path.insert(0,'.')
import colsheet as cs
from colsheet import *
SC=[tuple(x) for x in json.load(open('pcols.json'))]
_L=json.load(open('ledger.json'))
def isP(c):
    d=dec[key(c)]; return key(c) in _L and _L[key(c)]['ch']=='?'
cs.dec_orig=dec
# restrict drawing to S pending
def patched_strips(p,col): return cs.strips(p,col)
def hint(p,col):
    out=[]
    for c in byc[(p,col)]:
        if isP(c):
            d=dec[key(c)]
            if c['t0']=='x': out.append(f"{c['i']}:{d['a']}/{c['c'] or '-'}|{c['r'] or '-'}")
            else: out.append(f"{c['i']}:{d['a']}")
    return ' '.join(out)
def show(n,per=2):
    sel=SC[n*per:(n+1)*per]
    render(sel,f'/home/user/work/sh/col_{n}.png')
    for k in sel: print(f'## {k[0]}-{k[1]}',hint(*k))
def rec(spec):
    L=json.load(open('ledger.json'))
    # spec: "p-col: i=ch i=ch ..." lines; default: non-x accept hint, x -> '?'
    for line in spec.strip().split(';'):
        line=line.strip()
        if not line: continue
        head,_,rest=line.partition(':'); p,col=map(int,head.strip().split('-'))
        ex={}; allf=rest.strip().startswith('ALL')
        for m in re.finditer(r'(\d+)=(\S)',rest): ex[int(m.group(1))]=m.group(2)
        cells_=sorted(byc[(p,col)],key=lambda c:c['i'])
        for c in cells_:
            if not isP(c): continue
            i=c['i']; d=dec[key(c)]
            ch=ex.get(i,d['a'] if allf else '?')
            ditto=False
            if ch=='-': ch=''
            if ch=='^':
                pk=f"{p}-{col}#{i-1}"
                prev=L[pk]['ch'] if pk in L and L[pk]['ch']!='?' else (dec[pk]['ch'] if pk in dec and dec[pk]['ch']!='?' else None)
                if prev is None: ch='?'
                else: ch=prev; ditto=True
            L[key(c)]=dict(ch=ch,src='整列看图' if ch!='?' else '待人审',lv='ai' if ch!='?' else 'pending',a=c['a'],c=c['c'],r=c['r'],tier=_L[key(c)]['tier'],exc=(i in ex),ditto=ditto)
    json.dump(L,open('ledger.json','w'),ensure_ascii=False)
    print('ledger',len(L))
if __name__=='__main__':
    if sys.argv[1]=='show': show(int(sys.argv[2]))
    else: rec(sys.argv[2])
