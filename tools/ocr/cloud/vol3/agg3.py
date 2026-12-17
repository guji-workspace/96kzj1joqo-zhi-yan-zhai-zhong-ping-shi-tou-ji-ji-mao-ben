import json,collections,random,re,sys
sys.path.insert(0,'/work/lib')
wd='/work/v3'
cells=json.load(open(wd+'/run/cells.json')); dec=json.load(open(wd+'/run/dec.json'))
out='/mnt/project-files/hlm-jimao/jimao-v3-review'
srt=lambda s:tuple(map(int,s.split('-')))
keys=sorted(cells,key=srt)
final={}; lvl=collections.Counter(); pagest=collections.defaultdict(collections.Counter); pend=[]; V=[]; Bs={'B2':[],'B3':[],'B4':[]}; Aform=[]
for k in keys:
    p=int(k.split('-')[0]); txt=[]
    for i,x in enumerate(cells[k]):
        t=x['tier']; ch=x['ch']
        if t=='X':
            d=dec[f'{k}#{i}']
            if d['src']=='待人审':
                lv='待审'; pend.append((k,i,x['c'],x['ref'])); ch=x['c'] or '?'
            else:
                lv='V'; ch=d['ch']; V.append((k,i,ch,x['c'],x['ref'],d['sheet']))
        else:
            lv=t if t in('A','B1','B2','B3','B4') else 'A'
            if t in Bs: Bs[t].append((k,i,ch,x['c'],x['clr6'],x['ref']))
        lvl[lv]+=1; pagest[p][lv]+=1; txt.append(ch)
        x['final']=ch; x['lv']=lv
    final[k]=''.join(txt)
print(lvl, sum(lvl.values()))
# 正文二稿
with open(out+'/正文二稿.txt','w') as f:
    cur=None
    for k in keys:
        p=int(k.split('-')[0])
        if p!=cur: f.write(f'【页{p:03d}】\n'); cur=p
        f.write(final[k]+'\n')
# 待人审清单
with open(out+'/待人审清单.tsv','w') as f:
    f.write('列\t位\t当前字\t参校本\t类\t原因\n')
    for k,i,c,r in pend:
        f.write(f"{k}\t{i}\t{c}\t{'参校:'+r if r else '参校无'}\tH\t图上看不清/位置对不上/形近待判/小字夹批\n")
# 助手看图清单(V)
with open(out+'/助手看图清单.tsv','w') as f:
    f.write('列\t位\t终字\t原识别字\t参校字\t图册\t抽检结论\n')
    for k,i,ch,c,r,sh in V: f.write(f'{k}\t{i}\t{ch}\t{c}\t{r}\t{sh}\t\n')
# 俗字表
from jm import N
cnt=collections.Counter(); ex={}
for k,i,ch,c,r,sh in V:
    if r and N(ch)!=N(r) or (not r and ch!=c):
        cnt[(ch,c,r)]+=1; ex.setdefault((ch,c,r),f'{k}#{i}')
with open(out+'/助手看图字形表.tsv','w') as f:
    f.write('终字(图上)\t原识别字\t参校字\t次数\t例\n')
    for (ch,c,r),n in cnt.most_common(): f.write(f'{ch}\t{c}\t{r}\t{n}\t{ex[(ch,c,r)]}\n')
# 抽检
random.seed(3)
def smp(lst,n): return random.sample(lst,min(n,len(lst)))
with open(out+'/抽检V-助手看图随机100.tsv','w') as f:
    f.write('列\t位\t终字\t原识别字\t参校字\t图册\t抽检结论\n')
    for r in smp(V,100): f.write('\t'.join(map(str,r))+'\t\n')
with open(out+'/抽检B-二档自动各50.tsv','w') as f:
    f.write('档\t列\t位\t终字\t当前字(v6原图)\t清晰图v6\t参校字\t抽检结论\n')
    for t,l in Bs.items():
        for r in smp(l,50): f.write(t+'\t'+'\t'.join(map(str,r))+'\t\n')
# per page stats
with open(out+'/分页统计.tsv','w') as f:
    f.write('页\t总字\tA\tB1\tB2\tB3\tB4\t助手看图V\t待审\n')
    for p in sorted(pagest):
        s=pagest[p]; f.write(f"{p}\t{sum(s.values())}\t"+'\t'.join(str(s[x]) for x in ['A','B1','B2','B3','B4','V','待审'])+'\n')
json.dump({k:[[x['final'],x['lv']] for x in cells[k]] for k in keys},open(out+'/逐字账本.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(dec,open(out+'/decisions.json','w'),ensure_ascii=False)
print(len(pend),len(V),len(cnt)); print(cnt.most_common(40))
