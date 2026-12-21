import cv2, numpy as np
from PIL import Image
I=Image.open('scatto.jpg'); I.save('up/1_scatto.jpg',quality=96,subsampling=0,icc_profile=I.info.get('icc_profile'))
S=np.asarray(Image.open('still.jpg').convert('RGB')); k=S.shape[1]/1068
hsv=cv2.cvtColor(S,cv2.COLOR_RGB2HSV).astype(np.float32); g=cv2.cvtColor(S,cv2.COLOR_RGB2GRAY).astype(np.float32)
w=np.clip((hsv[...,1]-60)/50,0,1); body=cv2.morphologyEx((w>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)))
hi=((hsv[...,1]<=110)&(g>140)&(body>0)&(cv2.blur((w>.5).astype(np.float32),(25,25))>.6)).astype(np.float32); w=np.maximum(w,cv2.GaussianBlur(hi,(0,0),1))
w=cv2.GaussianBlur(w,(0,0),1.2)[...,None]
gs=np.minimum(g,cv2.medianBlur(g.astype(np.uint8),9).astype(np.float32)+8); b=np.interp(gs,[0,40,90,130,170,255],[3,9,24,42,72,130]); N=np.stack([b*1.0,b*.985,b*.99],-1)
R=(S*(1-w)+N*w).astype(np.uint8); Image.fromarray(R).save('still_nero.png'); Image.fromarray(R).save('up/2_still_nero.jpg',quality=93)
c=lambda x0,y0,x1,y1:R[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]
Image.fromarray(c(490,700,980,1230)).save('up/3_dettaglio.jpg',quality=94)
C=Image.open('catalogo.png').convert('RGB'); C.crop((150,330,580,840)).resize((1290,1530),3).save('up/4_catalogo_nero.jpg',quality=94)
q=np.asarray(C.crop((35,1290,125,1340))).reshape(-1,3).mean(0); print('campione nero',q.round(1))
z=lambda i,w_:cv2.resize(i,(w_,int(w_*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA)
a=z(R,700); d=z(c(490,700,980,1230),970)[:1048]; Image.fromarray(np.hstack([a[:1048],d])).save('p_ref.jpg')
