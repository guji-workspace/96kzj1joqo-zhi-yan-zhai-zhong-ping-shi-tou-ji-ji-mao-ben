import pickle,json,random,os,shutil,collections,sys
sys.path.insert(0,'/home/user/w5')
from sheets import *
cols,cells,R=pickle.load(open('cells5.pkl','rb'))
led=json.load(open('out/ledger.json'))
pending,groups,zlist=pickle.load(open('out/aux.pkl','rb'))
cmap={(c['page'],c['col']):c for c in cols}
O='/home/user/w5/out'
shutil.rmtree(O+'/sheets',ignore_errors=True)
for d in ('待审图册','字形组图册','抽检图册'): os.makedirs(f'{O}/sheets/{d}',exist_ok=True)
def key(r): return f"{r['page']}-{r['col']+1}#{r['i']}"
def ctx(r):
    B=cmap[(r['page'],r['col'])]['B']; i=r['i']; return B[max(0,i-2):i]+'['+B[i]+']'+B[i+1:i+3]
def mkitems(rs,start=0):
    items=[]
    for k,r in enumerate(rs):
        c=cmap[(r['page'],r['col'])]; pos=cell_pos(c,r['i'])
        if pos is None: continue
        items.append(dict(id=k+start,page=r['page'],xc=pos[0],yc=pos[1],label=f"{r['x']}/{r['o'] or '-'}/{r['r'] or '-'}→{r['ch']}",ctx=ctx(r)))
    return items
def sheets(rs,dirn,prefix):
    n=0
    for s0 in range(0,len(rs),36):
        sheet(mkitems(rs[s0:s0+36],s0),f'{O}/sheets/{dirn}/{prefix}{s0//36:02d}.png'); n+=1
    return n
# ledger export
out={}
for gid,r in led.items():
    out[key(r)]=dict(ch=r['ch'],x=r['x'],o=r['o'],r=r['r'],tier=r['tier2'],src=r['src'],level=r['level'],code=r.get('code',''),why=r.get('why',''),base=r['base'])
json.dump(out,open(O+'/decisions.json','w'),ensure_ascii=False)
# 待审
pend=sorted(pending,key=lambda r:(r['page'],r['col'],r['i']))
with open(O+'/待审清单.tsv','w') as f:
    f.write('序号\t位置(页-列#位)\t上下文\tA读\tN读\t参校\t暂定字\t原因\t图册\n')
    for k,r in enumerate(pend):
        f.write(f"{k}\t{key(r)}\t{ctx(r)}\t{r['x']}\t{r['o'] or ''}\t{r['r'] or ''}\t{r['ch']}\t{r['why']}\t待审图册/p{k//36:02d}.png 第{k%36+1}格\n")
n1=sheets(pend,'待审图册','p')
# 字形组
GN=dict(G='个形(丁/勺/今/ケ 写 個)',E='兒形(免/兔/見 写 兒)',H='偺/咱形(僭/偕/儕)',M='嬤形(茲/玄/妘)',X='學形(孝/李)',Y='因形(囙/曰/目)',S='着形(省/首/有/看)',J='覺形(竟/覓)',K='逛/往形(徃)',Q='此/些形',W='鬟形(环/妚)',L='來形(米/来)')
with open(O+'/字形待定.tsv','w') as f:
    f.write('组\t说明\t格数\t暂记字(账本)\t位置样例\n')
    for g,ids in groups.items():
        chs=collections.Counter(led[str(i)]['ch'] for i in ids)
        f.write(f"{g}\t{GN[g]}\t{len(ids)}\t{dict(chs)}\t{';'.join(key(led[str(i)]) for i in ids[:5])}\n")
        rs=[led[str(i)] for i in ids]; sheets(rs[:36],'字形组图册',f'{g}_')
# Z
rs=[led[str(i)] for i in zlist]
with open(O+'/字形未核_Z档.tsv','w') as f:
    f.write('位置\t上下文\tA读\t参校(采用)\n')
    for r in rs: f.write(f"{key(r)}\t{ctx(r)}\t{r['x']}\t{r['ch']}\n")
sheets(rs,'字形组图册','Z_')
# 抽检
random.seed(5)
V=[r for r in led.values() if r['tier2']=='V' and r.get('code','') in ('','r','o')]
Bt=[r for r in led.values() if r['tier2']=='B']
At=[r for r in led.values() if r['tier2']=='A']
Ct=[r for r in led.values() if r['tier2']=='C']
S={}
for name,pool,k in (('V黄格',V,100),('B二方一致',Bt,100),('A三方一致',At,100),('C仅AN一致',Ct,60)):
    pick=random.sample(pool,k); S[name]=pick
    with open(f'{O}/抽检_{name}.tsv','w') as f:
        f.write('序号\t位置\t上下文\t采用字\tA读\tN读\t参校\t图册\t结论(空)\n')
        for j,r in enumerate(pick): f.write(f"{j}\t{key(r)}\t{ctx(r)}\t{r['ch']}\t{r['x']}\t{r['o'] or ''}\t{r['r'] or ''}\t抽检图册/{name}_{j//36:02d}.png 第{j%36+1}格\t\n")
    sheets(pick,'抽检图册',name+'_')
print('pending sheets',n1,len(pend))
