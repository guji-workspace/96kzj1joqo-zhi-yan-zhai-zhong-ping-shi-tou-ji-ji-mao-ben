import json, re, numpy as np
from align import norm, reftext, amap
EXTRA = dict(zip('亇覌塩旧舘劵叚寜歳処鬂窓悮強眞爲裏裡庅觧廚嫫嬤鴈湏筭冩叅甞總摠捴揔捴顚槩鎻宝寔咲皃兒児俻脩趂迹蹟舘並幷矦俢隂隠畧畄莭灵噐逺逰遊寃寳躰軆体婬姪鼈',
                 '个观盐旧馆卷段宁岁处鬓窗误强真为里里么解厨嬷嬷雁须算写参尝总总总总总颠概锁宝实笑儿儿儿备备趁迹迹馆并并侯修阴隐略留节灵器远游游冤宝体体体淫侄鳖'))
EXTRA['処'] = '处'
def N(s):
    s = ''.join(EXTRA.get(c, c) for c in s)
    s = norm(s)
    return ''.join(EXTRA.get(c, c) for c in s)
def parse(t):
    out = []
    for m in re.finditer(r'\{([^}]*)\}|(.)', t):
        if m[1]: out.append(tuple(N(x) for x in m[1].split('|')))
        else: out.append(('*',) if m[2] == '*' else (N(m[2]),))
    return out
def disp(t):
    return [m[1].split('|')[0] if m[1] else m[2] for m in re.finditer(r'\{([^}]*)\}|(.)', t)]
han = re.compile(r'[㐀-鿿豈-﫿\U00020000-\U0003ffff〇々〻丶\*]')
def clean(s):
    out = []
    for c in ''.join(han.findall(s)):
        if c in '々〻丶' and out: c = out[-1]
        out.append(c)
    return ''.join(out)
cols = json.load(open('run/cols.json', encoding='utf-8'))
draft = json.load(open('gold/draft.json', encoding='utf-8'))
fix = dict(l.rstrip('\n').split('\t') for l in open('gold/fix.txt', encoding='utf-8') if l.strip())
GOLD_S = [fix.get(str(i), d) for i, d in enumerate(draft)]
GOLD = [parse(t) for t in GOLD_S]
# 参校本异文位：gold 对参校本整体对齐，对不上的位置
R = N(reftext())
flat = ''.join(g[0] for col in GOLD for g in col)
import difflib
isvar = np.ones(len(flat), bool)
o = 0; page_slices = {}
for i, r in enumerate(cols):
    page_slices.setdefault(r['page'], []).append(i)
pos = 0; starts = []
for col in GOLD: starts.append(pos); pos += len(col)
for p, ids in page_slices.items():
    s = ''.join(g[0] for i in ids for g in GOLD[i])
    sm = difflib.SequenceMatcher(None, s, R, autojunk=False)
    bl = [b for b in sm.get_matching_blocks() if b.size >= 6]
    med = np.median([b.b - b.a for b in bl])
    lo = max(0, int(med) - 40); win = R[lo: lo + len(s) + 100]
    base = starts[ids[0]]
    for tag, i1, i2, j1, j2 in amap(s, win):
        if tag == 'equal': isvar[base+i1:base+i2] = False
def align(h, g):
    """返回 gold 每位是否对、插入数、替换数、漏数，以及 gold 位→hyp 位"""
    n, m = len(h), len(g)
    D = np.zeros((n+1, m+1), np.int32); D[:, 0] = range(n+1); D[0] = range(m+1)
    ok = [[('*' in g[j]) or (h[i] in g[j]) for j in range(m)] for i in range(n)]
    for i in range(1, n+1):
        for j in range(1, m+1):
            D[i, j] = min(D[i-1, j-1] + (not ok[i-1][j-1]), D[i-1, j]+1, D[i, j-1]+1)
    i, j = n, m; hit = [False]*m; who = [None]*m; S = I = Dl = 0
    while i or j:
        if i and j and D[i, j] == D[i-1, j-1] + (not ok[i-1][j-1]):
            i -= 1; j -= 1; who[j] = i
            if ok[i][j]: hit[j] = True
            else: S += 1
        elif i and D[i, j] == D[i-1, j] + 1: i -= 1; I += 1
        else: j -= 1; Dl += 1
    return hit, who, S, I, Dl
def score(hyps, name='', quiet=False, skip=()):
    """hyps: 每列一个字符串（按 cols 顺序）"""
    hit_all = []; S = I = D = nh = 0
    for i, g in enumerate(GOLD):
        h = N(clean(hyps[i]))
        hit, who, s, ins, d = align(h, g)
        hit_all += hit; S += s; I += ins; D += d; nh += len(h)
    hit_all = np.array(hit_all); n = len(hit_all)
    res = dict(name=name, n=n, correct=int(hit_all.sum()), recall=round(float(hit_all.mean()), 4), sub=S, ins=I, miss=D,
               cer=round((S+I+D)/n, 4), var_n=int(isvar.sum()), var_recall=round(float(hit_all[isvar].mean()), 4))
    if not quiet: print(f"{name:28s} 对 {res['recall']:.2%}  CER {res['cer']:.2%} (错{S} 多{I} 漏{D})  异文位 {res['var_recall']:.1%}")
    return res
