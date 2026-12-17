import json,sys,os,re
sys.path.insert(0,'.')
from mk import *
LF='ledger.json'
def rec(t,n,exc):
    led=json.load(open(LF)) if os.path.exists(LF) else {}
    sel=get()[1][t][n*N:(n+1)*N]
    ex={}
    for m in re.finditer(r'(\d+)=(\S)',exc): ex[int(m.group(1))]=m.group(2)
    nq=0
    cells=get()[0]; idx={(c['p'],c['col'],c['i']):c for c in cells}
    for j,c in enumerate(sel):
        ch=ex.get(j,default(c,t)); key=f"{c['p']}-{c['col']}#{c['i']}"; ditto=False
        if ch=='^':
            pc=idx.get((c['p'],c['col'],c['i']-1)); pk=f"{c['p']}-{c['col']}#{c['i']-1}" 
            ch=(led[pk]['ch'] if pk in led and led[pk]['ch']!='?' else (pc['a'] if pc else '?')); ditto=True
        led[key]=dict(ch=ch,src='看图' if ch!='?' else '待人审',lv='ai' if ch!='?' else 'pending',a=c['a'],c=c['c'],r=c['r'],tier=t,exc=(j in ex),ditto=ditto)
        nq+=(ch=='?')
    json.dump(led,open(LF,'w'),ensure_ascii=False)
    print(t,n,'recorded',len(sel),'exceptions',len(ex),'pending in sheet',nq,'ledger',len(led))
if __name__=='__main__':
    rec(sys.argv[1],int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else '')
