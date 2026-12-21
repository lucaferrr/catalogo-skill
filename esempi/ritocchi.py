import cv2, numpy as np
from PIL import Image
I=Image.open('comp.png'); icc=I.info.get('icc_profile'); C=np.asarray(I.convert('RGB')); O=np.asarray(Image.open('orig4k.png').convert('RGB')); m=cv2.imread('mask.png',0)
H,W=C.shape[:2]; s=W/1280; R=C.copy()
# secondo bottone: tessuto preso accanto
def clone(cx,cy,rx,ry,dx,dy):
    global R
    x0,y0,x1,y1=[int(v*s) for v in (cx-rx-6,cy-ry-6,cx+rx+6,cy+ry+6)]; ox,oy=int(dx*s),int(dy*s); src=R[y0+oy:y1+oy,x0+ox:x1+ox].copy()
    k=np.zeros(src.shape[:2],np.uint8); cv2.ellipse(k,(k.shape[1]//2,k.shape[0]//2),(int(rx*s),int(ry*s)),0,0,360,255,-1)
    R=cv2.seamlessClone(src,R,k,((x0+x1)//2,(y0+y1)//2),cv2.NORMAL_CLONE)
clone(659,1371,12.5,15,32,-1)
b=np.s_[int(1108*s):int(1130*s),int(682*s):int(700*s)]; z=R[b].copy(); L=z.max(2); k=(L.astype(int)-cv2.medianBlur(L,31)>35).astype(np.uint8); k=cv2.dilate(k,np.ones((9,9))); R[b]=cv2.inpaint(z,k,7,cv2.INPAINT_TELEA); print('punto argento px',int(k.sum()))
R[m==0]=O[m==0]
# cuciture piu' scure, solo pelle della borsa, lontano dal metallo
F=R.astype(np.float32); g=cv2.cvtColor(R,cv2.COLOR_RGB2GRAY); base=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))).astype(np.float32)
th=g.astype(np.float32)-base; bag=np.zeros((H,W),np.uint8); q=lambda P:np.int32([(x*s,y*s) for x,y in P])
cv2.fillPoly(bag,[q([(305,852),(380,885),(470,940),(570,1000),(640,1035),(690,1066),(682,1120),(650,1230),(580,1362),(555,1355),(145,1135),(150,1100),(185,1030),(240,930)])],255)
met=cv2.dilate((g>135).astype(np.uint8),np.ones((3,3))); n,lb,st,_=cv2.connectedComponentsWithStats(met); big=np.isin(lb,[i for i in range(1,n) if st[i,4]>250]).astype(np.uint8); met=cv2.dilate(big,np.ones((19,19)))
w=np.clip((th-12)/14,0,1)*(bag>0)*(met==0)*(base<75); w=cv2.GaussianBlur(w.astype(np.float32),(0,0),1)
new=base+th*.4; F*=(1-w*(1-new/np.maximum(g,1)))[...,None]
sat=F.mean(2,keepdims=True); F=np.where(w[...,None]>0,F*(1-w[...,None]*.6)+sat*w[...,None]*.6,F); R=np.clip(F+.5,0,255).astype(np.uint8); R[m==0]=O[m==0]
print('fuori maschera diversi:',int((R[m==0]!=O[m==0]).sum()))
v=R[int(1180*s):int(1230*s),int(400*s):int(520*s)].reshape(-1,3); print('nero pelle',np.median(v,0))
Image.fromarray(R).save('../57_finale_4K.png',icc_profile=icc); Image.fromarray(R).save('../57.jpg',quality=97,subsampling=0,icc_profile=icc,dpi=(300,300))
def box(i,x0,y0,x1,y1,wd): z=i[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]; return cv2.resize(z,(wd,int(wd*z.shape[0]/z.shape[1])),interpolation=cv2.INTER_AREA)
Image.fromarray(box(R,110,800,780,1440,1500)).save('f_bag.jpg',quality=93)
Image.fromarray(np.hstack([box(R,430,430,630,700,700),box(R,600,1090,800,1420,700)[:945]])).save('f_det.jpg',quality=93)
a=box(O,0,0,1280,1600,900); Image.fromarray(np.hstack([a,np.full((a.shape[0],20,3),255,np.uint8),box(R,0,0,1280,1600,900)])).save('../57_confronto.jpg',quality=92)
