#!/usr/bin/env python3
"""整列识别：把列图逆时针转 90° 当横行喂 PP-OCR 识别模型。用法: rec_cols.py <模型名> <列图目录> <输出json> [前缀过滤]"""
import sys, glob, json, os, cv2, numpy as np, time
from paddleocr import TextRecognition
nm,d,out=sys.argv[1:4]; pref=sys.argv[4] if len(sys.argv)>4 else ''
m=TextRecognition(model_name=nm)
res=json.load(open(out)) if os.path.exists(out) else {}
fs=[f for f in sorted(glob.glob(f'{d}/{pref}*.png')) if os.path.basename(f)[:-4] not in res]
t=time.time()
for i in range(0,len(fs),8):
    b=fs[i:i+8]; ims=[]
    for f in b:
        g=cv2.imread(f,0); r=cv2.rotate(g,cv2.ROTATE_90_COUNTERCLOCKWISE)
        ims.append(cv2.cvtColor(r,cv2.COLOR_GRAY2BGR))
    for f,o in zip(b,m.predict(ims,batch_size=8)):
        res[os.path.basename(f)[:-4]]=dict(t=o['rec_text'],s=round(float(o['rec_score']),4))
    json.dump(res,open(out,'w'),ensure_ascii=False)
    if (i//8)%10==0: print(i,len(fs),round(time.time()-t),flush=True)
print('done',len(res))
