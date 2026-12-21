import cv2, numpy as np
from PIL import Image
I=Image.open('57_prima_del_logo.png'); icc=I.info.get('icc_profile'); B=np.asarray(I.convert('RGB')); R=B.copy(); S=np.asarray(Image.open('still.jpg').convert('RGB')); m=cv2.imread('mask.png',0); O=np.asarray(Image.open('orig4k.png').convert('RGB'))
rng=np.random.default_rng(3)
def erase(x,y,w,h,polys,u,thr,dark):
    z=R[y:y+h,x:x+w].copy(); g=cv2.cvtColor(z,cv2.COLOR_RGB2GRAY).astype(np.float32); p=np.zeros((h,w),np.uint8)
    for P in polys: cv2.fillPoly(p,[np.int32(np.float32(P)*u)],1)
    med=np.median(g[p>0]); k=((np.abs(g-med)>thr)&(p>0)).astype(np.uint8); k=cv2.dilate(k,np.ones((5,5)))*p
    f=cv2.inpaint(z,k,5,cv2.INPAINT_TELEA).astype(np.float32); f+=(k>0)[...,None]*cv2.GaussianBlur(rng.normal(0,2.2,(h,w)).astype(np.float32),(0,0),.8)[...,None]
    return z.astype(np.float32),np.clip(f,0,255),k
# targhetta: scritta vera dallo still life
x,y,w,h=1334,3208,119,108; u=w/1000; P=[(205,395),(330,425),(660,610),(640,790),(520,790),(110,550)]; z,f,k=erase(x,y,w,h,[P],u,9,False)
K=.90; c=np.float32([390,590])*u; t_=np.float32([20,8])*u; n=6
M2=np.float32([[K*n,0,n*(c[0]*(1-K)+t_[0])+(n-1)/2],[0,K*n,n*(c[1]*(1-K)+t_[1])+(n-1)/2]])
dl=np.where(k[...,None]>0,z-f,0).astype(np.float32); d2=cv2.resize(cv2.warpAffine(dl,M2,(w*n,h*n),flags=cv2.INTER_CUBIC),(w,h),interpolation=cv2.INTER_AREA)
R[y:y+h,x:x+w]=np.clip(f+np.maximum(d2,-6)+.5,0,255)
# chiusura: CITY alla proporzione vera (54%)
x,y,w,h=1027,3165,125,105; u=w/1000; P=[(270,465),(580,600),(545,710),(215,565)]; z,f,k=erase(x,y,w,h,[P],u,14,True)
K=.885; c=np.float32([392,606])*u; r=np.clip(z/np.maximum(f,1),0,1.05); M2=np.float32([[K*n,0,n*c[0]*(1-K)+(n-1)/2],[0,K*n,n*c[1]*(1-K)+(n-1)/2]])
r=np.where(k[...,None]>0,r,1).astype(np.float32); r2=cv2.resize(cv2.warpAffine(r,M2,(w*n,h*n),flags=cv2.INTER_CUBIC,borderValue=(1,1,1)),(w,h),interpolation=cv2.INTER_AREA)
R[y:y+h,x:x+w]=np.clip(f*r2+.5,0,255)
R[m==0]=O[m==0]; d=np.where((R!=B).any(2)); print('area modificata x',d[1].min(),d[1].max(),'y',d[0].min(),d[0].max(),'fuori maschera',int((R[m==0]!=O[m==0]).sum()))
Image.fromarray(R).save('../57_finale_4K.png',icc_profile=icc); Image.fromarray(R).save('../57.jpg',quality=97,subsampling=0,icc_profile=icc,dpi=(300,300))
Z=lambda i,x,y,w,h:cv2.resize(i[y:y+h,x:x+w],(800,int(800*h/w)),interpolation=cv2.INTER_CUBIC)
Image.fromarray(np.vstack([np.hstack([Z(i,1305,3180,170,150) for i in (B,R)]),np.hstack([Z(i,1010,3150,160,130) for i in (B,R)])])).save('l4.png')
Image.fromarray(R[2900:3560,850:1650]).save('l5.png')
q=lambda i:cv2.resize(i,(900,1125),interpolation=cv2.INTER_AREA); Image.fromarray(np.hstack([q(O),np.full((1125,20,3),255,np.uint8),q(R)])).save('../57_confronto.jpg',quality=92)
