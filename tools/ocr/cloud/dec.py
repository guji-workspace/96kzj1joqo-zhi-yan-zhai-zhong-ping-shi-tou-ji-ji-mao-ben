import json,sys,os
items=json.load(open('/work/R_items.json'))
F='/work/decisions.json'
dec=json.load(open(F)) if os.path.exists(F) else {}
def rec(n,exc,count=35):
    for j in range(count):
        g=n*35+j
        if g>=len(items): break
        t=items[g]; key=f"{t['k']}#{t['i']}"
        ch=exc.get(j,t['default']); 
        dec[key]=dict(ch=ch,src='看图' if ch!='?' else '待人审',c=t['c'],ref=t['ref'],exc=(j in exc))
    json.dump(dec,open(F,'w'),ensure_ascii=False)
    print(n,len([1 for k in dec if dec[k]['ch']=='?']),'?')
