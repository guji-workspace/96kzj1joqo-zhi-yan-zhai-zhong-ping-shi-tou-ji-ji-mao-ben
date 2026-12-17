import json,sys
wd='/work/v3'; d=json.load(open(wd+'/run/dec.json')); c=json.load(open(wd+'/run/cells.json'))
idx=json.load(open(wd+'/colsheets/index.json'))
for k in idx[int(sys.argv[1])]:
    s=[f"{i}:{c[k][i]['c']}/{c[k][i]['ref']}" for i in range(len(c[k])) if d.get(f'{k}#{i}',{}).get('src')=='待人审']
    print(k,len(c[k]),' '.join(s))
