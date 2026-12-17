# 参校本对齐：逐列取参校本文字，量三家的列字数与识别
import json, re, difflib, numpy as np
import opencc
cc = opencc.OpenCC('t2s')
VAR = dict(zip('呌咲寔荅倖傍脩偹叙敍濶羣爲於纔繞着麽玅冲歎欵𥙿疎踈恠徃従淂逺挍塲恱菴葢盖凢凣冐决况凉减凑',
               '叫笑实答幸旁修备叙叙阔群为于才绕著么妙冲叹款裕疏疏怪往从得远校场悦庵盖盖凡凡冒决况凉减凑'))
def norm(s):
    s = ''.join(VAR.get(ch, ch) for ch in s)
    s = cc.convert(s)
    return ''.join(VAR.get(ch, ch) for ch in s)
def strip_templates(t):
    while True:
        n = re.sub(r'\{\{(?:(?!\{\{|\}\}).)*\}\}', lambda m: keep(m.group(0)), t, flags=re.S)
        if n == t: return n
        t = n
def keep(tpl):
    parts = tpl[2:-2].split('|')
    if parts[0].strip() == '~~' and len(parts) > 1 and parts[1].startswith('【甲戌、庚辰、己卯：'): return parts[1].split('：', 1)[1]
    if parts[0].strip() in ('~~', '*', 'header'): return ''
    if parts[0].strip() == '~': return parts[1] if len(parts) > 1 else ''
    return parts[-1] if len(parts) > 1 else ''
han = re.compile(r'[㐀-鿿豈-﫿\U00020000-\U0003ffff〇々]')
def reftext():
    s = ''
    for n in '一二三四':
        t = open(f'ref/第{n}回.wiki', encoding='utf-8').read()
        t = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', t, flags=re.S)
        t = strip_templates(t)
        t = re.sub(r'-\{(.*?)\}-', r'\1', t)
        t = re.sub(r'<[^>]+>|\[\[(?:[^\]|]*\|)?|\]\]', '', t)
        s += ''.join(han.findall(t))
    return s
def vl_lines(p):
    j = json.load(open(f'run/vl/_imgs_{p:03d}.json', encoding='utf-8'))
    out = []
    for m in re.finditer(r'((?:(?!<\|LOC_)[^\n])*)((?:<\|LOC_\d+\|>){8})', j['text']):
        v = [int(x) for x in re.findall(r'\d+', m.group(2))]
        xs = [v[i]*j['W']/1000 for i in (0,2,4,6)]; ys = [v[i]*j['H']/1000 for i in (1,3,5,7)]
        out.append((m.group(1), np.mean(xs), np.mean(ys)))
    return out
def v6_lines(p):
    j = json.load(open(f'run/v6/_imgs_{p:03d}.json', encoding='utf-8'))
    return [(l['text'], np.mean([q[0] for q in l['poly']]), np.mean([q[1] for q in l['poly']])) for l in j['lines']]
ours = json.load(open('run/ours.json'))
def by_col(lines, cols):
    """每条 Paddle 行按中心 x 归到我们的列，列内按 y 拼"""
    got = [[] for _ in cols]
    for t, x, y in lines:
        d = [abs(x - (c['x0'] + c['x1']) / 2) for c in cols]
        k = int(np.argmin(d))
        if d[k] < 40 and y < 1100 and not (x < cols[-1]['x0'] - 5 or x > cols[0]['x1'] + 5): got[k].append((y, x, t))
    return [''.join(t for y, x, t in sorted(g, key=lambda a: (round(a[0]/40), -a[1]))) for g in got]
def amap(hyp, ref):
    """hyp 对 ref 的对齐：返回 opcodes"""
    return difflib.SequenceMatcher(None, hyp, ref, autojunk=False).get_opcodes()
def build():
    R = reftext(); NR = norm(R); assert len(R) == len(NR)
    res = []
    for ps, cols in ours.items():
        p = int(ps)
        vl = [''.join(han.findall(t)) for t in by_col(vl_lines(p), cols)]
        v6 = [''.join(han.findall(t)) for t in by_col(v6_lines(p), cols)]
        page = norm(''.join(vl))
        # 定位本页在参校本里的区间
        sm = difflib.SequenceMatcher(None, page, NR, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size >= 8]
        med = np.median([b.b - b.a for b in blocks]); blocks = [b for b in blocks if abs(b.b - b.a - med) < 80]
        lo = max(0, blocks[0].b - blocks[0].a - 40); hi = min(len(NR), blocks[-1].b + len(page) - blocks[-1].a + 40)
        ops = amap(page, NR[lo:hi])
        pos = {}
        for tag, i1, i2, j1, j2 in ops:
            for k in range(i1, i2 + 1):
                pos[k] = lo + (j1 + (k - i1) if tag == 'equal' else (j1 if k == i1 else j2 if k == i2 else j1 + round((k-i1)*(j2-j1)/max(1,i2-i1))))
        a = 0
        for k, (c, tv, t6) in enumerate(zip(cols, vl, v6)):
            b = a + len(tv)
            res.append(dict(page=p, col=c['col'], idx=k, vl=tv, v6=t6, ref=R[pos.get(a, lo):pos.get(b, lo)], n_dp=len(c['dp']), n_runs=len(c['runs'])))
            a = b
    return res
