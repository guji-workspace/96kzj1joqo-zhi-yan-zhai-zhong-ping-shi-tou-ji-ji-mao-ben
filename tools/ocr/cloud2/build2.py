#!/usr/bin/env python3
"""第2册：分档 + 输出（待审清单、正文二稿、decisions 账本、校对页数据）。数据路径在 /tmp/w2。"""
import json, sys, os, collections, random, cv2, numpy as np
sys.path.insert(0,'/home/user/work'); sys.path.insert(0,'/home/user/96kzj1joqo-zhi-yan-zhai-zhong-ping-shi-tou-ji-ji-mao-ben/tools/ocr')
import lib, vote2
from pos_dp import boxes_n
W='/tmp/w2/'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
rd=lambda f:{k:v['t'] for k,v in json.load(open(W+f)).items()}
R1,R2,R3=rd('rec_v6_cur.json'),rd('rec_v5_cur.json'),rd('rec_v6_clr.json')
Rraw=lib.reftext(W+'ref','五六七八')
keys=sorted(R1); pg=lambda k:int(k[1:5]); cn=lambda k:int(k[6:8])
SPECIAL=lambda k: pg(k) in (81,106) or (pg(k) in (156,157) and cn(k)>=8)
# 特殊页/列不喂清晰图投票（81/106 带框题诗斜列、156/157 图页），直接待审
vk=[k for k in keys if not SPECIAL(k) and R1[k].strip()]
R3v={k:v for k,v in R3.items() if k in vk}
out=vote2.run(vk,R1,R2,R3v,Rraw,pg)
for k in keys:
    if k not in out:
        t=vote2.keep(R1[k]); out[k]=[dict(c=c,r2='',r3='',ref='',t='疑',sp=1) for c in t]
chap={'五':(81,105),'六':(106,128),'七':(130,150),'八':(152,170)}
def chap_of(p):
    for n,(a,b) in chap.items():
        if a<=p<=b: return n
st=collections.Counter(); stc=collections.defaultdict(collections.Counter)
for k in keys:
    for x in out[k]: st[x['t']]+=1; stc[chap_of(pg(k))][x['t']]+=1
tot=sum(st.values()); print('总字数',tot,dict(st)); 
for n in chap: print('回'+n,sum(stc[n].values()),dict(stc[n]))
json.dump(out,open(W+'vol2_vote.json','w'),ensure_ascii=False)
# 待审清单
with open(OUT+'/待审清单.tsv','w',encoding='utf-8') as f:
    f.write('页\t列\t位(从0数)\t当前字(现图读)\t清晰图读\t参校本\t同图v5读\t档\t原因\n')
    for k in keys:
        for i,x in enumerate(out[k]):
            if x['t']=='A' or x['t']=='B': continue
            why='特殊页/列(图页、带框题诗)' if x.get('sp') else ('现图与清晰图一致、参校本不同' if x['t']=='异' else '图像与参校本不齐')
            f.write(f"{pg(k)}\t{cn(k)}\t{i}\t{x['c']}\t{x['r3']}\t{x['ref']}\t{x['r2']}\t{x['t']}\t{why}\n")
# 正文二稿：待审的字用 〔字〕 括起（二稿里 A/B 的字是自动通过，不是人审）
with open(OUT+'/正文二稿.txt','w',encoding='utf-8') as f:
    cur=None
    for k in keys:
        if pg(k)!=cur: cur=pg(k); f.write(f'【页{cur:03d}】\n')
        f.write(''.join(x['c'] if x['t'] in 'AB' else '〔'+x['c']+'〕' for x in out[k])+'\n')
# 逐字账本
led={}
for k in keys:
    for i,x in enumerate(out[k]):
        led[f'{pg(k)}-{cn(k)}#{i}']=dict(ch=x['c'],src={'A':'自动A(现图+清晰图+参校一致)','B':'自动B(无清晰图:现图+v5+参校一致)'}.get(x['t'],'待人审'),level='auto' if x['t'] in 'AB' else 'pending',c=x['c'],c_clear=x['r3'],ref=x['ref'],c_v5=x['r2'])
json.dump(led,open(OUT+'/decisions.json','w'),ensure_ascii=False)
# 抽检A：随机100个 A 档字
random.seed(2)
A=[(k,i) for k in keys for i,x in enumerate(out[k]) if x['t']=='A']
with open(OUT+'/抽检A-自动档随机100.tsv','w',encoding='utf-8') as f:
    f.write('页\t列\t位(从0数)\t字\t参校字\t抽检结论\n')
    for k,i in sorted(random.sample(A,min(100,len(A)))): x=out[k][i]; f.write(f"{pg(k)}\t{cn(k)}\t{i}\t{x['c']}\t{x['ref']}\t\n")
print('written')
