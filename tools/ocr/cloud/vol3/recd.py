import sys, json, re, os
wd='/work/v3'
cells=json.load(open(wd+'/run/cells.json'))
F=wd+'/run/dec.json'
dec=json.load(open(F)) if os.path.exists(F) else {}
def rec(sheetdir,sheetno,text):
    idx=json.load(open(f'{wd}/{sheetdir}/index.json'))[sheetno]
    toks=re.findall(r'(\d+)(\?|[cavwr]|[^\d\s?]+)',text)
    got=set()
    for n,v in toks:
        n=int(n)-1; k,i=idx[n]; x=cells[k][i]; got.add(n)
        if v=='?': ch='?'; src='待人审'
        elif v in 'cavwr' and len(v)==1:
            ch={'c':x['c'],'a':x['clr6'],'r':x['ref'],'v':x['cur5'],'w':x['clr5']}[v]; src='看图'
        else: ch=v; src='看图'
        dec[f'{k}#{i}']=dict(ch=ch,src=src,c=x['c'],ref=x['ref'],a=x['clr6'],tier=x['tier'],sheet=f'{sheetdir}/{sheetno}')
    miss=[n+1 for n in range(len(idx)) if n not in got]
    json.dump(dec,open(F,'w'),ensure_ascii=False)
    print('recorded',len(toks),'missing',miss,'total dec',len(dec))
if __name__=='__main__':
    rec(sys.argv[1],int(sys.argv[2]),sys.argv[3])
