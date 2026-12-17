import pickle,os,random,sys,json
sys.path.insert(0,'.')
from sheets import *
cells,dec=pickle.load(open('final.pkl','rb')); offs=json.load(open('clr2_off.json'))
OUT='/home/user/work/out4'
def key(c): return f"{c['p']}-{c['col']}#{c['i']}"
def lab(c,d,fin): 
    a=d['a'][:1]; cc=(d['c'] or '-')[:1]; r=(d['r'] or '-')[:1]
    return (f"→{d['ch']} " if fin else '')+f"{a}{cc}{r}"
def make(name,sel,fin,per=70):
    os.makedirs(f'{OUT}/{name}',exist_ok=True); rows=[]
    for n in range(0,len(sel),per):
        part=sel[n:n+per]; fn=f'{name}_{n//per+1:02d}.jpg'
        sheet([(c,lab(c,dec[key(c)],fin)) for c in part],f'{OUT}/{name}/{fn}',offs=offs)
        for j,c in enumerate(part):
            d=dec[key(c)]; rows.append(f"{fn}\t{j}\t{c['p']}-{c['col']}\t{c['i']+1}\t{d['ch']}\t{d['a']}\t{d['c'] or ''}\t{d['r'] or ''}\t{d['tier']}\t{d['lv']}")
    open(f'{OUT}/{name}_索引.tsv','w').write('图\t格号\t页-列\t位\t终字\t原图读\t清晰图读\t参校本\t档\t级别\n'+'\n'.join(rows)+'\n')
    print(name,len(sel))
which=sys.argv[1]
ai=[c for c in cells if dec[key(c)]['lv']=='ai']; pe=[c for c in cells if dec[key(c)]['lv']=='pending']; au=[c for c in cells if dec[key(c)]['lv']=='auto']
random.seed(20261217)
if which=='ai': make('助手看图图册',ai,True)
if which=='pend': make('待审图册',pe,False)
if which=='spot':
    make('抽检A-自动档随机100',random.sample(au,100),True,50)
    make('抽检V-助手看图随机100',random.sample(ai,100),True,50)
