import sys, json, glob, os, time, numpy as np, cv2
from paddleocr import TextRecognition
name,srcdir,out=sys.argv[1],sys.argv[2],sys.argv[3]
lim=int(sys.argv[4]) if len(sys.argv)>4 else None
m=TextRecognition(model_name=name,enable_mkldnn=False)
files=sorted(glob.glob(f'{srcdir}/p*.png'))[:lim]
res=json.load(open(out)) if os.path.exists(out) else {}
t=time.time(); B=8
todo=[f for f in files if os.path.basename(f)[:-4] not in res]
for i in range(0,len(todo),B):
    fs=todo[i:i+B]; ims=[np.rot90(cv2.cvtColor(cv2.imread(f,0),cv2.COLOR_GRAY2BGR)) for f in fs]
    r=m.predict(ims,batch_size=B)
    for f,x in zip(fs,r):
        j=x.json; j=j.get('res',j)
        res[os.path.basename(f)[:-4]]=dict(text=j['rec_text'],score=float(j['rec_score']))
    if (i//B)%10==0: json.dump(res,open(out,'w'),ensure_ascii=False); print(i+len(fs),len(todo),round(time.time()-t),flush=True)
json.dump(res,open(out,'w'),ensure_ascii=False)
