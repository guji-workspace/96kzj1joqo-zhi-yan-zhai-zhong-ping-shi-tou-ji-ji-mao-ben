#!/usr/bin/env python3
"""Unified per-cell ledger for 己卯本 vol1-4 from the four per-volume deliverables.
Output: ledger.jsonl, one JSON per cell: {vol,col,pos,ch,lvl,tier,ref,src}
lvl: auto | ai | pending   (human only appears after apply_human.py)
"""
import json, re, collections, sys
P = '/mnt/project-files/hlm-jimao'
out = []

# ---- v1: text (三稿) + decisions_v3
txt = open(P + '/jimao-v1-wrapup/正文三稿.txt', encoding='utf-8').read().split('\n')
cols = {}; pg = None; ci = 0
for ln in txt:
    m = re.match(r'【页(\d+)】', ln)
    if m: pg = int(m.group(1)); ci = 0; continue
    if ln == '': continue
    ci += 1; cols['%d-%d' % (pg, ci)] = ln
dec1 = json.load(open(P + '/jimao-v1-wrapup/decisions_v3.json'))
for col, s in cols.items():
    for pos, ch in enumerate(s):
        d = dec1.get('%s#%d' % (col, pos))
        if d is None: lvl, tier, ref, src = 'auto', 'A/B/G', '', ''
        else:
            src = d.get('src', '')
            lvl = 'pending' if src in ('待人审', '字形待定') else 'ai'
            tier = src; ref = d.get('ref', '') or ''
        out.append(dict(vol=1, col=col, pos=pos, ch=ch, lvl=lvl, tier=tier, ref=ref, src=src))

# ---- v2: decisions.json
dec2 = json.load(open(P + '/jimao-v2-ai/decisions.json'))
for k, v in dec2.items():
    if '#' not in k or not v.get('level'): continue
    col, pos = k.split('#')
    lvl = {'auto': 'auto', 'ai': 'ai', 'pending': 'pending'}[v['level']]
    out.append(dict(vol=2, col=col, pos=int(pos), ch=v['ch'], lvl=lvl, tier=v.get('src', ''), ref=v.get('ref', '') or '', src=v.get('src', '')))

# ---- v3: ledger (+ decisions for ref)
led3 = json.load(open(P + '/jimao-v3-review/逐字账本.json'))
dec3 = json.load(open(P + '/jimao-v3-review/decisions.json'))
for col, L in led3.items():
    for pos, (ch, t) in enumerate(L):
        d = dec3.get('%s#%d' % (col, pos))
        lvl = 'ai' if t == 'V' else ('pending' if t == '待审' else 'auto')
        out.append(dict(vol=3, col=col, pos=pos, ch=ch, lvl=lvl, tier=t, ref=(d or {}).get('ref', '') or '', src=(d or {}).get('src', '')))

# ---- v4: ledger cells
c4 = json.load(open(P + '/jimao-v4-review/逐字账本.json'))['cells']
for k, v in c4.items():
    col, pos = k.split('#')
    lvl = {'auto': 'auto', 'ai': 'ai', 'pending': 'pending'}[v['lv']]
    out.append(dict(vol=4, col=col, pos=int(pos), ch=v['ch'], lvl=lvl, tier=v.get('tier', ''), ref=v.get('r') or '', src=v.get('src', '')))

# ---- v5: 第二轮账本（主行）
dec5 = json.load(open(P + '/jimao-v5-review/第二轮/decisions_v2.json'))
for k, v in dec5.items():
    if v.get('stream') != 'main': continue
    col, pos = k.split('#')
    out.append(dict(vol=5, col=col, pos=int(pos), ch=v['ch'], lvl=v['level'], tier=v.get('tier', ''), ref=v.get('r') or '', src=v.get('src', '')))

with open('/home/user/work/out/ledger.jsonl', 'w', encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
cnt = collections.Counter((o['vol'], o['lvl']) for o in out)
for v in (1, 2, 3, 4, 5):
    print(v, sum(n for (vv, l), n in cnt.items() if vv == v), {l: n for (vv, l), n in cnt.items() if vv == v})
print(len(out))
