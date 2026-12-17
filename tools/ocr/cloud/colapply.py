import json,difflib,sys
sys.path.insert(0,'/work')
D=json.load(open('/work/D.json'))
exec(open('/work/evalv.py').read().split("test=")[0])   # N, Ns etc.
F='/work/decisions.json'; FC='/work/colfix.json'
def apply(k,T,note=''):
    dec=json.load(open(F)); res1=json.load(open('/work/res1.json'))
    cf=json.load(open(FC)) if __import__('os').path.exists(FC) else {}
    ch=D['cols'][k]['chars']; h=''.join(Ns(x[0]) for x in ch); t=''.join(Ns(c) for c in T)
    ops=difflib.SequenceMatcher(None,h,t,autojunk=False).get_opcodes()
    mp={}; missing=[]; extra=[]
    for tag,i1,i2,j1,j2 in ops:
        if tag=='equal' or (tag=='replace' and i2-i1==j2-j1):
            for x in range(i2-i1): mp[i1+x]=T[j1+x]
        elif tag=='replace':
            for x in range(i1,i2): extra.append(x)
            missing.append((i1,T[j1:j2]))
        elif tag=='delete': extra+=list(range(i1,i2))
        elif tag=='insert': missing.append((i1,T[j1:j2]))
    n=0
    for i,x in enumerate(ch):
        key=f'{k}#{i}'
        if key in res1: continue
        if key in dec and dec[key].get('src')=='看图整列' : continue
        if i in mp: dec[key]=dict(ch=mp[i],src='看图整列',c=x[0],ref=x[2],exc=(mp[i]!=x[0])); n+=1
        else: dec[key]=dict(ch='?',src='待人审',c=x[0],ref=x[2],exc=True,why='列内无对应(多读/错位)'); n+=1
    cf[k]=dict(T=T,missing=missing,extra=extra,note=note)
    json.dump(dec,open(F,'w'),ensure_ascii=False); json.dump(cf,open(FC,'w'),ensure_ascii=False)
    print(k,'set',n,'missing',missing,'extra',len(extra))
