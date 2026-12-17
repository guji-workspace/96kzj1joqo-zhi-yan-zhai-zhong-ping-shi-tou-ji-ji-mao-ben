import json,sys,os
items=json.load(open('/work/R2_items.json')); F='/work/decisions.json'
def show(n):
    print(' '.join(f"{j}:{t['c']}>{t['default']}" for j,t in enumerate(items[n*35:n*35+35])))
def rec(n,exc):
    dec=json.load(open(F))
    for j in range(35):
        g=n*35+j
        if g>=len(items): break
        t=items[g]; key=f"{t['k']}#{t['i']}"
        ch=exc.get(j,t['default'])
        dec[key]=dict(ch=ch,src='看图' if ch!='?' else '待人审',c=t['c'],ref=t['ref'],exc=(j in exc))
    json.dump(dec,open(F,'w'),ensure_ascii=False)
    print(n,'saved; ?=',sum(1 for k in dec if dec[k]['ch']=='?'))
