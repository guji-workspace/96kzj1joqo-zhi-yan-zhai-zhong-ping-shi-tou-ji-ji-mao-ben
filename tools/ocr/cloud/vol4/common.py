import json, re, difflib, numpy as np
import opencc
cc = opencc.OpenCC('t2s')
VAR = dict(zip('呌咲寔荅倖傍脩偹叙敍濶羣爲於纔繞着麽玅冲歎欵𥙿疎踈恠徃従淂逺挍塲恱菴葢盖凢凣冐决况凉减凑',
               '叫笑实答幸旁修备叙叙阔群为于才绕著么妙冲叹款裕疏疏怪往从得远校场悦庵盖盖凡凡冒决况凉减凑'))
def norm(s):
    s = ''.join(VAR.get(ch, ch) for ch in s)
    s = cc.convert(s)
    return ''.join(VAR.get(ch, ch) for ch in s)
def Ns(s):
    return ''.join((norm(c) or c)[0] for c in s)
def strip_templates(t):
    while True:
        n = re.sub(r'\{\{(?:(?!\{\{|\}\}).)*\}\}', lambda m: keep(m.group(0)), t, flags=re.S)
        if n == t: return n
        t = n
def keep(tpl):
    parts = tpl[2:-2].split('|')
    if parts[0].strip() == '~~' and len(parts) > 1 and parts[1].startswith('【甲戌、庚辰、己卯：'): return parts[1].split('：', 1)[1]
    if parts[0].strip() in ('~~', '*', 'header', '~'): return ''
    return parts[-1] if len(parts) > 1 else ''
han = re.compile(r'[㐀-鿿豈-﫿\U00020000-\U0003ffff〇々]')
def reftext(nums):
    s = ''
    for n in nums:
        t = open(f'/home/user/work/v4/ref/第{n}回.wiki', encoding='utf-8').read()
        t = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', t, flags=re.S)
        t = strip_templates(t)
        t = re.sub(r'-\{(.*?)\}-', r'\1', t)
        t = re.sub(r'<[^>]+>|\[\[(?:[^\]|]*\|)?|\]\]', '', t)
        s += ''.join(han.findall(t))
    return s
