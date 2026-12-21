# uso: esporta.py NN [file.png]   (predefinito: comp.png)
import sys, numpy as np
from PIL import Image
n=sys.argv[1]; f=sys.argv[2] if len(sys.argv)>2 else 'comp.png'; icc=Image.open('scatto.jpg').info.get('icc_profile')
R=Image.open(f).convert('RGB'); O=Image.open('orig4k.png').convert('RGB'); m=np.asarray(Image.open('mask.png').convert('L'))
print(R.size,'pixel diversi fuori maschera:',int((np.asarray(R)[m==0]!=np.asarray(O)[m==0]).sum()))
R.save(f'../{n}_finale_4K.png',icc_profile=icc); R.save(f'../{n}.jpg',quality=97,subsampling=0,icc_profile=icc,dpi=(300,300))
# confronto: sopra le foto intere, sotto la borsa ingrandita. Originale | generazione grezza | finale
import os
from PIL import ImageDraw, ImageFont
G=Image.open('grezza.png').convert('RGB').resize(O.size,Image.LANCZOS) if os.path.exists('grezza.png') else None
V=[(O,'ORIGINALE')]+([(G,'GENERAZIONE (grezza)')] if G else [])+[(R,'FINALE')]
ys,xs=np.nonzero(m>0); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); p=int(.12*max(x1-x0,y1-y0))
x0,y0,x1,y1=max(0,x0-p),max(0,y0-p),min(O.width,x1+p),min(O.height,y1+p)
W=900; gap=20; hf=round(W*R.height/R.width); hz=round(W*(y1-y0)/(x1-x0)); bar=50
c=Image.new('RGB',(len(V)*W+(len(V)-1)*gap,bar+hf+gap+hz),'white'); d=ImageDraw.Draw(c)
try: fnt=ImageFont.load_default(size=30)
except TypeError: fnt=ImageFont.load_default()
for i,(im,lab) in enumerate(V):
    x=i*(W+gap); d.text((x+W//2,bar//2),lab,fill='black',font=fnt,anchor='mm')
    c.paste(im.resize((W,hf),Image.LANCZOS),(x,bar))
    c.paste(im.crop((x0,y0,x1,y1)).resize((W,hz),Image.LANCZOS),(x,bar+hf+gap))
    d.rectangle([x+round(x0*W/R.width),bar+round(y0*hf/R.height),x+round(x1*W/R.width),bar+round(y1*hf/R.height)],outline=(230,60,60),width=2)
c.save(f'../{n}_confronto.jpg',quality=92); print('confronto:',c.size,'| grezza inclusa' if G else '| grezza.png mancante: confronto a due colonne')
