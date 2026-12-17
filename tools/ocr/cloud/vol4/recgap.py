import json,sys,re,os
sys.path.insert(0,'.')
from gapdef import *
LF='ledger_gap.json'
def rec(n,exc):
    led=json.load(open(LF)) if os.path.exists(LF) else {}
    g=sel()[n*N:(n+1)*N]; ex={}
    for m in re.finditer(r'(\d+)=(\S+)',exc): ex[int(m.group(1))]=m.group(2)
    for j,x in enumerate(g):
        d=dflt(x); v=ex.get(j, x['skip'] if d=='D' else '-')
        key=f"{x['p']}-{x['col']}#{x['i1']}-"
        led[key]=dict(ch='' if v=='-' else v,src='待人审' if v=='?' else ('看图' if v!='-' else '看图无'),lv='pending' if v=='?' else 'ai',skip=x['skip'],ditto=(v not in('-','?')),
                      a=x['a']['ch'],b=x['b']['ch'],exc=j in ex)
    json.dump(led,open(LF,'w'),ensure_ascii=False)
    print('gap',n,len(g),'ins',sum(1 for k,v in led.items() if v['ch'] not in('','?')),'pending',sum(1 for v in led.values() if v['ch']=='?'),'total',len(led))
if __name__=='__main__': rec(int(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else '')
