import os,sys,json,time
os.environ['PADDLE_PDX_MODEL_SOURCE']='modelscope'
from paddleocr import PaddleOCR
src=sys.argv[1]; out=sys.argv[2]; a,b=int(sys.argv[3]),int(sys.argv[4])
os.makedirs(out,exist_ok=True)
ocr=PaddleOCR(text_detection_model_name='PP-OCRv6_medium_det',text_recognition_model_name='PP-OCRv6_medium_rec',use_doc_orientation_classify=False,use_doc_unwarping=False,use_textline_orientation=False,enable_mkldnn=False)
for i in range(a,b):
    f=f'{out}/{i:03d}.json'
    if os.path.exists(f) or not os.path.exists(f'{src}/{i:03d}.png'): continue
    t=time.time()
    x=ocr.predict(f'{src}/{i:03d}.png')[0]
    json.dump(dict(polys=[[[float(v) for v in q] for q in p] for p in x['rec_polys']],texts=list(x['rec_texts']),scores=[float(s) for s in x['rec_scores']]),open(f,'w'),ensure_ascii=False)
    print(i,round(time.time()-t,1),flush=True)
