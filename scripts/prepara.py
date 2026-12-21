from PIL import Image, ImageDraw
import os
i=Image.open('scatto.jpg'); print('scatto',i.size,'ICC' if i.info.get('icc_profile') else 'senza ICC'); i=i.convert('RGB'); h=round(1280*i.height/i.width); i=i.resize((1280,h)); d=ImageDraw.Draw(i)
for v in range(50,max(1280,h),50):
    if v<h: d.line([(0,v),(1280,v)],fill=(0,200,255)); d.text((2,v+2),str(v),fill=(255,0,0))
    if v<1280: d.line([(v,0),(v,h)],fill=(0,200,255)); d.text((v+2,2),str(v),fill=(255,0,0))
i.save('g_scatto.jpg',quality=90)
for n,o,w in (('still.jpg','p_still.jpg',1068),('catalogo.png','p_cat.jpg',1600)):
    a=Image.open(n).convert('RGB'); print(n,a.size); a.resize((w,round(w*a.height/a.width))).save(o,quality=92)
os.makedirs('up',exist_ok=True)
