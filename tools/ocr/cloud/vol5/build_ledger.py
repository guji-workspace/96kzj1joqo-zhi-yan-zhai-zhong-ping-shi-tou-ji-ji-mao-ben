import pickle,json,re,collections,sys
sys.path.insert(0,'/home/user/w5')
import tiers
cols,cells,R=pickle.load(open('cells5.pkl','rb'))
spec={313,367,369,401,408,419}
view=json.load(open('view1.json'))
GROUPS=dict(G='个形(丁/勺/今 写 個)',E='兒形(免/兔/見 写 兒)',H='偺/咱形(僭/偕)',M='嬤形(茲/玄/妘)',X='學形(孝/李/斈)',Y='因形(囙/曰/目)',S='着形(省/首/有/看)',J='覺形(竟/覓)',K='逛形(徃/往)',Q='此/些形',W='鬟形(环/妚)',L='來形(米/来)')
dec={}
for ln in open('dec/d1.txt'):
    for tok in ln.split():
        m=re.match(r'(\d+)(.*)',tok)
        if not m: print('bad',tok); continue
        dec[int(m.group(1))]=m.group(2)
vid2gid={m['vid']:m['gid'] for m in view}
gdec={vid2gid[v]:c for v,c in dec.items() if v in vid2gid}
print('decisions',len(dec),'view',len(view),'with explicit',len(gdec))
view2=json.load(open('view2.json'))
dec2={}
for ln in open('dec/d2.txt'):
    for tok in ln.split():
        m=re.match(r'(\d+)(.*)',tok); dec2[int(m.group(1))]=m.group(2)
gdec2={m['gid']:dec2.get(m['vid'],'') for m in view2}
colmap={(c['page'],c['col']):c for c in cols}
led={}
cnt=collections.Counter(); pending=[]; groups=collections.defaultdict(list); zlist=[]
prev=None
for d in cells:
    t=tiers.tier(d); gid=d['gid']
    key=f"{d['page']}-{d['col']}#{d['i']}"
    rec=dict(gid=gid,page=d['page'],col=d['col'],i=d['i'],x=d['x'],o=d['o'],r=d['r'],base=d['base'],tier=t)
    sp=d['page'] in spec; nt=d['rnote'] or d['hasnote']
    if t=='ok': rec.update(ch=d['x'],src='三方一致',level='auto',tier2='A')
    elif t=='B':
        ch=d['x'] if d['xn']==d['rn'] or d['on'] is None else (d['o'] if d['on']==d['rn'] else d['x'])
        if d['xn']!=d['rn'] and d['on']==d['rn']: ch=d['o']
        rec.update(ch=ch,src='二方一致(参校+一读)',level='auto',tier2='B')
    elif t=='Xr' and not sp and not nt: rec.update(ch=d['x'],src='A=N无参校',level='auto',tier2='C')
    elif sp or (nt and gid not in gdec2):
        rec.update(ch=d['x'],src='待审',level='pending',tier2='P',why=('特殊页' if sp else '夹批区'));pending.append(rec)
    else:
        inv2=gid in gdec2
        c=gdec2[gid] if inv2 else gdec.get(gid,'')
        x,o,r=d['x'],d['o'],d['r']
        if c=='' : ch=x; src='看图-取A/N读法'
        elif c=='o': ch=o or x; src='看图-取另一读法'
        elif c=='r': ch=r or x; src='看图-取参校字'
        elif c=='Z': ch=r or x; src='看图-参校字(字形未核)'; zlist.append(gid)
        elif c=='?': ch=x; src='待审'
        elif c=='D': ch='々'; src='看图-叠字符号'
        elif c in GROUPS:
            ch=('斈' if c=='X' else (r or x)); src='看图-字形组'+c; groups[c].append(gid)
        else: ch=c; src='看图-按图上写法'
        if inv2: src=src.replace('看图','看图夹批区',1)
        rec.update(ch=ch,src=src,level=('pending' if c=='?' else 'ai'),tier2=('P' if c=='?' else 'V'),code=c)
        if c=='?': rec['why']='看图拿不准'+('(夹批区)' if inv2 else ''); pending.append(rec)
    led[gid]=rec; cnt[(rec['tier2'],rec['level'])]+=1
print(cnt)
json.dump(led,open('out/ledger.json','w'),ensure_ascii=False)
pickle.dump((pending,groups,zlist),open('out/aux.pkl','wb'))
print('pending',len(pending),collections.Counter(p['why'] for p in pending))
print({g:len(v) for g,v in groups.items()},'Z',len(zlist))
# V by code
print(collections.Counter(r.get('code','') for r in led.values() if r['tier2']=='V'))
