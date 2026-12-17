import json,sys
exec(open('/work/evalv.py').read())
D=json.load(open('/work/D.json')); res1=json.load(open('/work/res1.json')); dec=json.load(open('/work/decisions.json'))
def cls(k,i):
    key=f'{k}#{i}'
    if key in dec and key not in res1 or (key in dec and res1.get(key,('',))[0] not in ('A','B','G','B2')):
        d=dec[key]
        if d['ch']=='?': return ('H',d['c'])
        return ('字形待定' if d['src']=='字形待定' else ('V' if d['src'].startswith('看图') else d['src']), d['ch'])
    t=res1[key]; return (t[0],t[1])
final={}; C={}
for k,v in D['cols'].items():
    final[k]=[]; C[k]=[]
    for i in range(len(v['chars'])):
        c,ch=cls(k,i); final[k].append(ch); C[k].append(c)
if __name__=='__main__':
    from collections import Counter
    tot=Counter(c for k in C for c in C[k]); print(tot, sum(tot.values()))
    cor=gold_correct({k:final[k] for k in test})
    st=Counter();wr=Counter()
    for k in test:
        for c,ok in zip(C[k],cor[k]): st[c]+=1; wr[c]+=(not ok)
    for c in st: print(c,st[c],wr[c],f'{wr[c]/st[c]:.1%}')
    print('total',sum(st.values()),sum(wr.values()),f'{sum(wr.values())/sum(st.values()):.2%}')
    cor0=gold_correct({k:[x[0] for x in D['cols'][k]['chars']] for k in test})
    print('before',sum(1 for k in test for o in cor0[k] if not o))
