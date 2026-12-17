#!/usr/bin/env python3
"""把助手看图结果(ai_dec.json + colverdict.json)回写：新账本、待人审清单、三稿、校对页、抽检表。用法 apply_ai.py <输出目录>"""
import json, re, sys, random, collections
W='/tmp/w2/'; OUT=sys.argv[1]
vote=json.load(open(W+'vol2_vote.json',encoding='utf-8'))
html=open(W+'out2/index.html',encoding='utf-8').read()
m=re.search(r'const D=(\{.*?\}), KEY=',html,re.S); D=json.loads(m.group(1))
dec=json.load(open(W+'ai_dec.json',encoding='utf-8')); cv=json.load(open(W+'colverdict.json'))
CF={x[0] for x in json.load(open(W+'colflag.json'))}
ED={}   # (p,c) -> {i: v}
for p,e in dec.items():
    for k,v in e['edits'].items():
        mm=re.match(r'c(\d+)#(\d+)$',k)
        ED.setdefault((int(p),int(mm.group(1))),{})[int(mm.group(2))]=v
keys=sorted(vote); pg=lambda k:int(k[1:5]); cn=lambda k:int(k[6:8])
led={}; changes=[]; confirmed=[]; pend=[]; txt=collections.defaultdict(list)
cnt=collections.Counter()
newcols={}
for k in keys:
    p,c=pg(k),cn(k); ch=vote[k]; ed=ED.get((p,c),{}); key=f'{p}-{c}'
    d=D['cols'][key]; old=d['chars']
    new=[]  # [ch,tier,ref,alts,ys, meta]
    n0=len(ch)
    extra={i for i in ed if i>=n0}
    for i in range(n0):
        x=ch[i]; flagged=x['t'] not in 'AB'; ys=old[i][4] if i<len(old) else [0,0]
        base=dict(c=x['c'],c_clear=x['r3'],ref=x['ref'],c_v5=x['r2'],orig=i)
        if i in ed:
            v=ed[i]
            if v=='?':
                new.append([x['c'],x['t'] if flagged else '疑',x['ref'],old[i][3] if i<len(old) else [],ys,dict(base,src='待人审(助手看图仍不能定)',level='pending')]); cnt['pend']+=1; continue
            if v=='':
                changes.append((p,c,i,x['c'],'(删)',x['ref'],'多读/并入叠字')); cnt['ai_del']+=1; continue
            if v==x['c']:
                if flagged: new.append([v,'ai',x['ref'],old[i][3],ys,dict(base,src='看图确认',level='ai')]); cnt['ai_conf']+=1; confirmed.append((p,c,i,v,x['ref']))
                else: new.append([v,'ok',x['ref'],old[i][3],ys,dict(base,src='自动A(现图+清晰图+参校一致)' if x['t']=='A' else '自动B',level='auto')]); cnt['auto']+=1
                continue
            vs=list(v); a,b=ys; w=(b-a)/len(vs)
            for j,vc in enumerate(vs):
                new.append([vc,'ai',x['ref'],[x['c']],[round(a+j*w,4),round(a+(j+1)*w,4)],dict(base,src='看图改字',level='ai',**({'orig_ch':x['c']} if j==0 else {}))])
            cnt['ai_chg']+=1; changes.append((p,c,i,x['c'],v,x['ref'],'看图改' if flagged else '看图改(原A档)'))
            continue
        if flagged:
            new.append([x['c'],'ai',x['ref'],old[i][3],ys,dict(base,src='看图确认(助手未提出修改)',level='ai')]); cnt['ai_conf']+=1; confirmed.append((p,c,i,x['c'],x['ref']))
        else:
            new.append([x['c'],'ok',x['ref'],old[i][3],ys,dict(base,src='自动A(现图+清晰图+参校一致)' if x['t']=='A' else '自动B(无清晰图)',level='auto')]); cnt['auto']+=1
    for i in sorted(extra):   # 空列补字等
        v=ed[i]
        if v=='?': continue
        vs=list(v); 
        for j,vc in enumerate(vs):
            new.append([vc,'ai','',[],[round(0.04+0.9*j/len(vs),4),round(0.04+0.9*(j+1)/len(vs),4)],dict(c='',orig=-1,src='看图补读',level='ai')])
        cnt['ai_add']+=1; changes.append((p,c,i,'','%s'%v,'', '看图补读(机器漏读整列/整格)'))
    newcols[key]=new
    D['cols'][key]['chars']=[x[:5] for x in new]
    D['cols'][key]['flag']=0
    for i,x in enumerate(new):
        led[f'{p}-{c}#{i}']=dict(ch=x[0],**x[5])
        if x[5]['level']=='pending': pend.append((p,c,i,x[0],x[5].get('c_clear',''),x[2],x[5].get('c_v5',''),x[1]))
    txt[p].append((c,''.join(x[0] if x[5]['level']!='pending' else '〔'+x[0]+'〕' for x in new)))
    if k in CF: led[f'{p}-{c}#col']=dict(note='整列看图(助手 level=ai)，字数不一致已核',verdict=cv.get(k,''))
tot=sum(cnt[x] for x in ('auto','ai_conf','pend'))+cnt['ai_chg']
# 统计（以最终格数为准）
lv=collections.Counter(v['level'] for k,v in led.items() if '#col' not in k)
print('最终格数',sum(lv.values()),dict(lv),'操作',dict(cnt))
import os; os.makedirs(OUT,exist_ok=True)
json.dump(led,open(OUT+'/decisions.json','w',encoding='utf-8'),ensure_ascii=False)
with open(OUT+'/待人审清单.tsv','w',encoding='utf-8') as f:
    f.write('页\t列\t位(从0数,按看图后的列)\t当前字\t清晰图读\t参校本\t同图v5读\t原档\n')
    for r in pend: f.write('\t'.join(map(str,r))+'\n')
with open(OUT+'/助手看图改字清单.tsv','w',encoding='utf-8') as f:
    f.write('页\t列\t原位(从0数)\t机器字\t看图后\t参校本\t类型\t复核结论\n')
    for r in changes: f.write('\t'.join(map(str,r))+'\t\n')
with open(OUT+'/正文三稿.txt','w',encoding='utf-8') as f:
    for p in sorted(txt):
        f.write(f'【页{p:03d}】\n')
        for c,s in sorted(txt[p],key=lambda t:-t[0]): f.write(s+'\n')
random.seed(3)
with open(OUT+'/抽检-助手看图确认100.tsv','w',encoding='utf-8') as f:
    f.write('页\t列\t原位\t字\t参校本\t抽检结论\n')
    for r in sorted(random.sample(confirmed,min(100,len(confirmed)))): f.write('\t'.join(map(str,r))+'\t\n')
ch2=[r for r in changes if r[4] not in ('(删)',)]
with open(OUT+'/抽检-助手看图改字100.tsv','w',encoding='utf-8') as f:
    f.write('页\t列\t原位\t机器字\t看图后\t参校本\t类型\t抽检结论\n')
    for r in sorted(random.sample(ch2,min(100,len(ch2)))): f.write('\t'.join(map(str,r))+'\t\n')
# 校对页
t=html
t=t.replace(m.group(0),'const D='+json.dumps(D,ensure_ascii=False,separators=(',',':')))
t=t.replace("KEY='jimao-v2-review'","KEY='jimao-v2-review-ai'").replace('己卯本第2册校对','己卯本第2册校对（助手看图后）')
t=t.replace('.ch.疑{','.ch.ai{background:#fff59a}.ch.疑{')
t=t.replace('红色：现图、清晰图、参校本对不齐，请看图定。橙色：现图和清晰图读法一致，但和参校本不同（可能是异文、本书写法或认错；俗字照图上写的记）。带红框的整列：现图与清晰图读出的字数不一致，疑有小字夹批、叠字或漏读，请整列看图。无底色的是自动通过（现图、清晰图、参校本三者一致），也可以点开改。',
 '黄色：助手（Claude）看图确认或改过的字，不是人审，请抽检。红色/橙色：助手看图后仍不能定的字，必须人看图定（俗字照图上写的记）。无底色：自动通过（现图、清晰图、参校本三者一致），也可以点开改。')
open(OUT+'/index.html','w',encoding='utf-8').write(t)
json.dump(dict(cnt=cnt,lv=lv),open(W+'apply_stat.json','w'))
