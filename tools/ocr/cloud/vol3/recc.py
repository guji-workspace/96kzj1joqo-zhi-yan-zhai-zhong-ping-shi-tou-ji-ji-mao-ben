import json,sys
wd='/work/v3'; d=json.load(open(wd+'/run/dec.json'))
for tok in sys.argv[1].split():
    k,rest=tok.split(':'); 
    for it in rest.split(','):
        i,ch=it.split('=')
        e=d[f'{k}#{i}']; assert e['src']=='待人审',tok
        e['ch']=ch; e['src']='看图'; e['sheet']='colsheets'
json.dump(d,open(wd+'/run/dec.json','w'),ensure_ascii=False)
import collections; print(collections.Counter(v['src'] for v in d.values()))
