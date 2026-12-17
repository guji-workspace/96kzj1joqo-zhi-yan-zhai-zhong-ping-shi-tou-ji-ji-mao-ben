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
def reftext(files):
    s = ''
    for f in files:
        t = open(f, encoding='utf-8').read()
        t = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', t, flags=re.S)
        t = strip_templates(t)
        t = re.sub(r'-\{(.*?)\}-', r'\1', t)
        t = re.sub(r'<[^>]+>|\[\[(?:[^\]|]*\|)?|\]\]', '', t)
        s += ''.join(han.findall(t))
    return s

EXTRA = dict(zip('亇覌塩旧舘劵叚寜歳処鬂窓悮強眞爲裏裡庅觧廚嫫嬤鴈湏筭冩叅甞總摠捴揔捴顚槩鎻宝寔咲皃兒児俻脩趂迹蹟舘並幷矦俢隂隠畧畄莭灵噐逺逰遊寃寳躰軆体婬姪鼈',
                 '个观盐旧馆卷段宁岁处鬓窗误强真为里里么解厨嬷嬷雁须算写参尝总总总总总颠概锁宝实笑儿儿儿备备趁迹迹馆并并侯修阴隐略留节灵器远游游冤宝体体体淫侄鳖'))
EXTRA['処'] = '处'
def N(s):
    s = ''.join(EXTRA.get(c, c) for c in s)
    s = norm(s)
    return ''.join(EXTRA.get(c, c) for c in s)

def N(s):
    s = ''.join(EXTRA.get(c, c) for c in s)
    s = norm(s)
    return ''.join(EXTRA.get(c, c) for c in s)

def Ns(s):
    return ''.join((N(c) or c)[0] for c in s)

def ref_main(files, notes=False):
    """参校本正文流：去掉批语模板；只含己卯的变文模板保留其文字"""
    s = ''
    for f in files:
        t = open(f, encoding='utf-8').read()
        t = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', t, flags=re.S)
        def one(m):
            tpl = m.group(0); body = tpl[2:-2]
            head = body.split('|')[0].strip()
            if head in ('header', 'Footer', '*', '样式:古典小說', '清朝作品') or body.startswith('header'): return ''
            if head in ('~', '~~'):
                cont = body.split('|', 1)[1] if '|' in body else ''
                if cont.startswith('【甲戌、庚辰、己卯：') or cont.startswith('【甲戌、己卯、庚辰：'): return cont.split('：', 1)[1].rstrip('】')
                if re.search(r'批|側|眉|回前|回後|回末|總評|夾', cont[:20]):
                    return ('\ue000'+cont.split('：', 1)[1].rstrip('】')+'\ue001' if (notes and '：' in cont) else '')
                if '己卯' in cont[:20] and '：' in cont: return cont.split('：', 1)[1].rstrip('】')
                return ''
            if head.startswith('center'): return body.split('|', 1)[1] if '|' in body else ''
            return ''
        while True:
            n = re.sub(r'\{\{(?:(?!\{\{|\}\}).)*\}\}', one, t, flags=re.S)
            if n == t: break
            t = n
        t = re.sub(r'-\{(.*?)\}-', r'\1', t)
        t = re.sub(r'<[^>]+>|\[\[(?:[^\]|]*\|)?|\]\]', '', t)
        t = re.sub(r'^.*?(?:上一回|回目录).*$', '', t, flags=re.M)
        s += ''.join(re.findall(r'[㐀-鿿豈-﫿\U00020000-\U0003ffff〇々\ue000\ue001]', t))
    return s

def ref_full(files):
    t=ref_main(files,notes=True); out=[];mask=[];inn=False
    for ch in t:
        if ch=='\ue000': inn=True; continue
        if ch=='\ue001': inn=False; continue
        out.append(ch); mask.append(inn)
    return ''.join(out),mask
