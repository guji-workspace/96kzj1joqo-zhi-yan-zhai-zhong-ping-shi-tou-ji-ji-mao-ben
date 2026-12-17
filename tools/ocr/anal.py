import json; from collections import Counter
v=json.load(open('run/full_vote.json',encoding='utf-8'))
exec(open('score.py',encoding='utf-8').read())
Y=[x for l in v.values() for x in l if x['f']=='异']; Q=[x for l in v.values() for x in l if x['f']=='疑']
print('异',len(Y),'无参校',sum(not x['ref'] for x in Y))
C=Counter((x['c'],x['ref']) for x in Y if x['ref'])
for t in (20,10,5,3,2): print('>=%d: %d 类 %d 字'%(t,sum(n>=t for n in C.values()),sum(n for n in C.values() if n>=t)))
print(' '.join(f'{a}/{b}{n}' for (a,b),n in C.most_common(50)))
print('疑',len(Q),'无参校',sum(not x['ref'] for x in Q),'有图像同参校',sum(bool(x['ref']) and (N(x['c'])==N(x['ref'])) for x in Q))
print(' '.join(f'{a}/{b}{n}' for (a,b),n in Counter((x['c'],x['ref']) for x in Q).most_common(30)))
