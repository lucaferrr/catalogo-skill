import cv2, numpy as np
from PIL import Image
I=Image.open('52_comp.png'); icc=I.info.get('icc_profile'); C=np.asarray(I.convert('RGB')); O=np.asarray(Image.open('orig4k.png').convert('RGB')); V=np.asarray(Image.open('../52_v1_borsa_grande_4K.png').convert('RGB')); m=cv2.imread('mask.png',0)
H,W=C.shape[:2]; s=W/1280; X,Y,w,h=int(700*s),int(735*s),int(70*s),int(55*s); u=w/1120
src=np.float32([(187,265),(942,278),(548,670)])*u; dst=np.float32([(212,154),(882,165),(535,511)])*u
A=cv2.getAffineTransform(src,dst); n=4; M=(np.float32([[n,0,1.5],[0,n,1.5],[0,0,1]])@np.vstack([A,[0,0,1]]))[:2]
wp=lambda z:cv2.resize(cv2.warpAffine(z,M,(w*n,h*n),flags=cv2.INTER_CUBIC),(w,h),interpolation=cv2.INTER_AREA)
P=V[Y:Y+h,X:X+w].astype(np.float32); e=np.zeros((h*4,w*4),np.uint8)
cv2.fillPoly(e,[np.int32(np.float32([(150,206),(980,226),(1010,255),(1005,300),(590,722),(545,736),(505,722),(128,300),(124,235)])*u*4)],255)
e=cv2.resize(e,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32); e=cv2.GaussianBlur(np.clip(wp(e),0,255),(0,0),.7)[...,None]/255
R=C.copy(); D=C[Y:Y+h,X:X+w].astype(np.float32); R[Y:Y+h,X:X+w]=np.clip(D*(1-e)+wp(P)*e+.5,0,255)
print('fuori maschera diversi:',int((R[m==0]!=O[m==0]).sum()))
row=R[int(800*s),:].max(1).astype(int); b=np.where(row[int(540*s):int(920*s)]<75)[0]; print('larghezza borsa',round((b[-1]-b[0])/s),'px a 1280 =',round((b[-1]-b[0])/s/16.1,1),'cm')
col=R[:,int(800*s)].max(1).astype(int); b=np.where(col[int(690*s):int(920*s)]<75)[0]; print('altezza',round((b[-1]-b[0])/s))
hsv=cv2.cvtColor(R,cv2.COLOR_RGB2HSV)
for n_,bx in (('pelle sopra calza dx originale',(690,912,800,935)),('pelle ricostruita',(690,878,800,895))): print(n_,R[int(bx[1]*s):int(bx[3]*s),int(bx[0]*s):int(bx[2]*s)].reshape(-1,3).mean(0).round(1))
Image.fromarray(R).save('../52_finale_4K.png',icc_profile=icc); Image.fromarray(R).save('../52.jpg',quality=97,subsampling=0,icc_profile=icc,dpi=(300,300))
Image.fromarray(cv2.resize(R[Y:Y+h,X:X+w],(1120,int(1120*h/w)),interpolation=cv2.INTER_CUBIC)).save('f_logo.png')
r=lambda i:cv2.resize(i,(800,1000),interpolation=cv2.INTER_AREA); g=np.full((1000,16,3),255,np.uint8); Image.fromarray(np.hstack([r(O),g,r(V),g,r(R)])).save('../52_confronto.jpg',quality=92)
# verifica giunte a contrasto aumentato
z=R[int(440*s):int(940*s),int(520*s):int(940*s)].astype(np.float32); Image.fromarray(np.clip((z-200)*4.5,0,255).astype(np.uint8)).resize((1000,1190)).save('f_giunte.jpg')
