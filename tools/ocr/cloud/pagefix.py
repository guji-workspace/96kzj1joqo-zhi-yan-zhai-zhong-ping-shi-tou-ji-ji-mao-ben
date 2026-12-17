import json,sys
D=json.load(open('/work/D.json')); res1=json.load(open('/work/res1.json')); F='/work/decisions.json'
def run(page,exc,default='c'):
    """exc: {col: {c_char: new}}  ('?' allowed). all other unresolved R items in the page's columns -> accept c (or ref per default)."""
    dec=json.load(open(F)); n=0
    for k,v in D['cols'].items():
        if int(k.split('-')[0])!=page: continue
        e=exc.get(int(k.split('-')[1]),{})
        for i,x in enumerate(v['chars']):
            key=f'{k}#{i}'
            if key in res1: continue
            if key in dec and dec[key].get('src') in('看图','看图整列','看图A页') and dec[key]['ch']!='?': continue
            ch=e.get(x[0],x[0]); 
            dec[key]=dict(ch=ch,src='看图A页' if ch!='?' else '待人审',c=x[0],ref=x[2],exc=(ch!=x[0]),why='' if ch!='?' else 'A页看不清/疑似底本讹'); n+=1
    json.dump(dec,open(F,'w'),ensure_ascii=False); print(page,n)
