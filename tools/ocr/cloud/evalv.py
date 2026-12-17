import json,sys
exec(open('score.py',encoding='utf-8').read())
from collections import Counter
import difflib
def project(b,o):
    out=[None]*len(b)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,b,o,autojunk=False).get_opcodes():
        if tag in('equal','replace'):
            for x in range(min(i2-i1,j2-j1)): out[i1+x]=j1+x
    return out
def Ns(s): return ''.join((N(c) or c)[0] for c in s)
test=[f"{r['page']}-{r['col']}" for r in cols]
def gold_correct(chars_by_key):
    """returns dict key-> list of (correct?) per char of hyp; correctness vs gold alignment (None=unaligned->wrong)"""
    out={}
    for ci,k in enumerate(test):
        h=''.join(Ns(x) for x in chars_by_key[k]); g=GOLD[ci]
        gm=project(h,''.join(x[0] for x in g))
        out[k]=[ (gm[i] is not None and (h[i] in g[gm[i]] or '*' in g[gm[i]])) for i in range(len(h))]
    return out
