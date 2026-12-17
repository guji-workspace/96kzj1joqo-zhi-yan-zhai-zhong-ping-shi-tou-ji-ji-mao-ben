import pypdfium2 as pdfium, pypdfium2.raw as raw
pdf = pdfium.PdfDocument('dl_nlc/v1.pdf'); print('pages', len(pdf))
sizes = []
for i in range(len(pdf)):
    p = pdf[i]
    imgs = [o for o in p.get_objects(filter=[raw.FPDF_PAGEOBJ_IMAGE])]
    big = max(imgs, key=lambda o: o.get_px_size()[0] * o.get_px_size()[1])
    w, h = big.get_px_size()
    im = big.get_bitmap().to_pil()
    im.save(f'nlc_pages/{i+1:03d}.png'); sizes.append((w, h, len(imgs), im.mode))
print(sizes[:6], sizes[20])
from PIL import Image, ImageDraw
s = Image.new('RGB', (10*200, 7*320), 'white'); d = ImageDraw.Draw(s)
for i in range(len(pdf)):
    im = Image.open(f'nlc_pages/{i+1:03d}.png').convert('RGB'); im.thumbnail((196, 300))
    x, y = (i % 10) * 200, (i // 10) * 320; s.paste(im, (x, y+18)); d.text((x+4, y+2), str(i+1), fill=(255,0,0))
s.save('viz/nlc_sheet.png')
