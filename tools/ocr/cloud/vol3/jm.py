# 己卯本识别分档公用函数（云端 CPU 版）。norm/EXTRA 取自书仓 tools/ocr/align.py、score.py
import re, json, difflib, opencc
cc = opencc.OpenCC('t2s')
VAR = dict(zip('呌咲寔荅倖傍脩偹叙敍濶羣爲於纔繞着麽玅冲歎欵𥙿疎踈恠徃従淂逺挍塲恱菴葢盖凢凣冐决况凉减凑',
               '叫笑实答幸旁修备叙叙阔群为于才绕著么妙冲叹款裕疏疏怪往从得远校场悦庵盖盖凡凡冒决况凉减凑'))
EXTRA = dict(zip('亇覌塩旧舘劵叚寜歳処鬂窓悮強眞爲裏裡庅觧廚嫫嬤鴈湏筭冩叅甞總摠捴揔捴顚槩鎻宝寔咲皃兒児俻脩趂迹蹟舘並幷矦俢隂隠畧畄莭灵噐逺逰遊寃寳躰軆体婬姪鼈',
                 '个观盐旧馆卷段宁岁处鬓窗误强真为里里么解厨嬷嬷雁须算写参尝总总总总总颠概锁宝实笑儿儿儿备备趁迹迹馆并并侯修阴隐略留节灵器远游游冤宝体体体淫侄鳖'))
EXTRA['処'] = '处'
def norm(s):
    s = ''.join(VAR.get(ch, ch) for ch in s)
    s = cc.convert(s)
    return ''.join(VAR.get(ch, ch) for ch in s)
def N(s):
    s = ''.join(EXTRA.get(c, c) for c in s)
    s = norm(s)
    return ''.join(EXTRA.get(c, c) for c in s)
def Ns(s):
    return ''.join((N(c) or c)[0] for c in s)
han = re.compile(r'[㐀-鿿豈-﫿\U00020000-\U0003ffff〇々〻丶]')
def clean(s):
    out = []
    for c in ''.join(han.findall(s)):
        if c in '々〻丶' and out: c = out[-1]
        out.append(c)
    return ''.join(out)
def strip_comments(t):
    """去掉 {{~|…}} 等批语模板；本书（己卯）自己的批语标签这里不取（夹批小字不参与对齐）"""
    while True:
        n = re.sub(r'\{\{(?:(?!\{\{|\}\}).)*\}\}', lambda m: _keep(m.group(0)), t, flags=re.S)
        if n == t: return n
        t = n
def _keep(tpl):
    parts = tpl[2:-2].split('|')
    h = parts[0].strip()
    if h == '~~' and len(parts) > 1 and parts[1].startswith('【甲戌、庚辰、己卯：'): return parts[1].split('：', 1)[1]
    if h in ('~~', '*', '~', 'header', 'Footer', 'center'): return parts[1] if (h == 'center' and len(parts) > 1) else ''
    return parts[-1] if len(parts) > 1 else ''
def reftext(path):
    t = open(path, encoding='utf-8').read()
    t = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', t, flags=re.S)
    t = t.split('==注释==')[0]
    t = strip_comments(t)
    t = re.sub(r'-\{(.*?)\}-', r'\1', t)
    t = re.sub(r'<[^>]+>|\[\[(?:[^\]|]*\|)?|\]\]', '', t)
    return ''.join(han.findall(t))
def project(b, o):
    """o 的字投到 b 的位置：返回下标列表（None=无对应）"""
    out = [None] * len(b)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, b, o, autojunk=False).get_opcodes():
        if tag in ('equal', 'replace'):
            for x in range(min(i2 - i1, j2 - j1)): out[i1 + x] = j1 + x
    return out
