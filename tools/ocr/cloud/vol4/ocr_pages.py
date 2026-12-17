import os,sys,json,time
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK']='True'
from paddleocr import PaddleOCR
import numpy as np
from PIL import Image
src,out=sys.argv[1],sys.argv[2]; pages=[int(x) for x in sys.argv[3:]]
o=PaddleOCR(use_doc_orientation_classify=False,use_doc_unwarping=False,use_textline_orientation=False,enable_mkldnn=False,return_word_box=True)
os.makedirs(out,exist_ok=True)
for p in pages:
    f=f'{out}/{p:03d}.json'
    if os.path.exists(f): continue
    a=np.array(Image.open(src.format(p)).convert('RGB'))
    r=o.predict(a)[0]
    lines=[]
    for t,s,poly,w,wb in zip(r['rec_texts'],r['rec_scores'],r['rec_polys'],r['text_word'],r['text_word_boxes']):
        lines.append(dict(text=t,score=float(s),poly=np.asarray(poly).tolist(),chars=list(w),boxes=[np.asarray(b).tolist() for b in wb]))
    json.dump(dict(page=p,W=a.shape[1],H=a.shape[0],lines=lines),open(f,'w'),ensure_ascii=False)
    print(p,len(lines),flush=True)
