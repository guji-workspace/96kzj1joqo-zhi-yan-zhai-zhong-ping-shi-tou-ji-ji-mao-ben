import json,os
P='/tmp/w2/ai_dec.json'
def load(): return json.load(open(P)) if os.path.exists(P) else {}
def add(page, edits, note=''):
    """edits: dict like {'c4#5':'黛玉','c3#2':'?'}；未列出的待审格视为已看图确认机器字"""
    d=load(); d[str(page)]=dict(edits=edits,note=note); json.dump(d,open(P,'w'),ensure_ascii=False,indent=0)
def merge(page, edits, note=''):
    d=load(); e=d.get(str(page),dict(edits={},note='')); e['edits'].update(edits)
    if note: e['note']=(e.get('note','')+' '+note).strip()
    d[str(page)]=e; json.dump(d,open(P,'w'),ensure_ascii=False,indent=0)
