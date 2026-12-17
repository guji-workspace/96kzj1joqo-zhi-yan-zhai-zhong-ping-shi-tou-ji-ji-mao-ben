import json,sys,os,collections,random,csv
sys.path.insert(0,'.')
from items import *; from sheets import *
cells,items=make()
L=json.load(open('ledger.json')); G=json.load(open('ledger_gap.json'))
A=json.load(open('readA_ref.json'))
offs=json.load(open('clr2_off.json'))
OUT='/home/user/work/out4'; os.makedirs(OUT,exist_ok=True)
def key(c): return f"{c['p']}-{c['col']}#{c['i']}"
dec={}   # final per-cell decision
st=collections.Counter()
for c in cells:
    k=key(c); S=isS(c)
    if k in L:
        v=L[k]; d=dict(ch=v['ch'],lv=v['lv'],src=v['src'],tier=v['tier'],ditto=v.get('ditto',False))
        d['lv']='ai' if v['ch']!='?' else 'pending'
    elif c['t0']=='A':
        d=dict(ch=c['a'],lv='auto',src='三方一致',tier='A',ditto=False)
    elif S:
        d=dict(ch='?',lv='pending',src='小字夹批修改区',tier=c['t0']+'(S)',ditto=False,hint=c['a'])
    else:
        d=dict(ch='?',lv='pending',src='未处理!',tier=c['t0'],ditto=False,hint=c['a']); print('UNHANDLED',k,c['t0'])
    d.update(a=c['a'],c=c['c'],r=c['r'],S=S,gapadj=c['gap'])
    dec[k]=d; st[(d['lv'])]+=1
ins={k:v for k,v in G.items() if v['ch'] not in ('','?')}
insq={k:v for k,v in G.items() if v['ch']=='?'}
# text
lines=[]; page_stats=collections.OrderedDict()
for ps,pg in sorted(A.items(),key=lambda kv:int(kv[0])):
    lines.append(f'【页{int(ps):03d}】')
    for k_,cs in sorted(pg['cols'].items(),key=lambda kv:int(kv[0])):
        s=''
        for i,x in enumerate(cs):
            gk=f'{ps}-{k_}#{i}-'
            if gk in G and G[gk]['ch']: s+=G[gk]['ch']
            s+=dec[f'{ps}-{k_}#{i}']['ch']
        lines.append(s)
open(f'{OUT}/正文二稿.txt','w').write('\n'.join(lines)+'\n')
json.dump(dict(cells=dec,gaps=G),open(f'{OUT}/逐字账本.json','w'),ensure_ascii=False)
tot=len(cells); 
print('cells',tot,st,'ins',len(ins),'insq',len(insq),'gap total',len(G))
# per page stats
ps_=collections.defaultdict(collections.Counter)
for c in cells: ps_[c['p']][dec[key(c)]['lv']]+=1
with open(f'{OUT}/分页统计.tsv','w') as f:
    f.write('页\t字数\t自动\t助手看图\t待审\n')
    for p in sorted(ps_): f.write(f"{p}\t{sum(ps_[p].values())}\t{ps_[p]['auto']}\t{ps_[p]['ai']}\t{ps_[p]['pending']}\n")
# 待人审清单
def row(c,d):
    return [f"{c['p']}-{c['col']}",c['i']+1,d['a'],c['c'] or '',(c['r'] or ''),d['tier'],d['src']]
with open(f'{OUT}/待人审清单.tsv','w') as f:
    f.write('页-列\t位\t机读字(原图)\t清晰图读\t参校本\t档\t原因\n')
    for c in cells:
        d=dec[key(c)]
        if d['lv']=='pending': f.write('\t'.join(map(str,row(c,d)))+'\n')
    for k,v in G.items():
        if v['ch']=='?': f.write(f"{k.split('#')[0]}\t{k.split('#')[1].rstrip('-')}前\t\t\t参校本此处多:{v['skip']}\t缺字疑点\t图上似有字但认不清\n")
# 缺字清单 (all gaps; incl S)
gl=[]
import gaps as gp
for x in gp.gaps():
    k=f"{x['p']}-{x['col']}#{x['i1']}-"
    g=G.get(k)
    status=('插入:'+g['ch'] if g and g['ch'] not in('','?') else ('待审' if g and g['ch']=='?' else ('图上未见' if g else '小字区未看')))
    gl.append(f"{x['p']}-{x['col']}\t{x['i1']}前\t参校本多:{x['skip']}\t{x['a']['ch']}|{x['b']['ch']}\t{status}")
open(f'{OUT}/缺字处清单.tsv','w').write('页-列\t位\t参校本多出\t前后字\t处理\n'+'\n'.join(gl)+'\n')
print('gaps listed',len(gl),collections.Counter(l.split('\t')[-1][:3] for l in gl))
# sheets
import pickle
pickle.dump((cells,dec),open('final.pkl','wb'))
