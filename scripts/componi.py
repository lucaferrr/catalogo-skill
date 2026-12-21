import cv2, numpy as np, json
from PIL import Image
J=json.load(open('maschera.json')); I=Image.open('scatto.jpg'); icc=I.info.get('icc_profile'); o=np.asarray(I.convert('RGB')); g=np.asarray(Image.open('grezza.png').convert('RGB'))
H,W=g.shape[:2]; s=W/1280; sy=H/round(1280*o.shape[0]/o.shape[1])
O=np.clip(cv2.resize(o,(W,H),interpolation=cv2.INTER_LANCZOS4),0,255).astype(np.uint8)
m=np.zeros((H,W),np.uint8); q=lambda P:np.int32([(x*s,y*sy) for x,y in P])
for P in J.get('poligoni',[]): cv2.fillPoly(m,[q(P)],255)   # uno per volta: se passati insieme, le zone sovrapposte si annullano (pari-dispari)
for L in J.get('linee',[]): cv2.polylines(m,[q(L['punti'])],False,255,int(L['spessore']*s))
k=900/W; sm=lambda a:cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
val=(cv2.dilate(sm(m),np.ones((15,15)))==0).astype(np.uint8)*255
# Allineamento: SIFT (punti riconoscibili fuori maschera) come base, ECC solo come rifinitura e controllo.
o2,g2=cv2.cvtColor(sm(O),7),cv2.cvtColor(sm(g),7)
def res(A): w=cv2.warpAffine(g2,A,o2.shape[::-1],flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); return float(np.abs(w.astype(np.float32)-o2)[val>0].mean())
sf=cv2.SIFT_create(4000); a_,da=sf.detectAndCompute(o2,val); b_,db=sf.detectAndCompute(g2,val)
gd=[x for x,y in cv2.BFMatcher().knnMatch(da,db,k=2) if x.distance<.7*y.distance]
As,inl=cv2.estimateAffine2D(np.float32([a_[x.queryIdx].pt for x in gd]),np.float32([b_[x.trainIdx].pt for x in gd]),method=cv2.RANSAC,ransacReprojThreshold=2)
As=As.astype(np.float32); print('sift: coppie',len(gd),'buone',int(inl.sum()),'scarto',round(res(As),2))
try: cc,Ae=cv2.findTransformECC(o2,g2,As.copy(),cv2.MOTION_AFFINE,(3,200,1e-7),val,5); re=res(Ae)
except cv2.error: cc,re=0,1e9
print('ecc',round(cc,5),'scarto',round(re,2) if re<1e9 else 'fallito')
A=Ae if re<res(As) and np.abs(Ae-As).max()<2 else As; print('uso',"ecc (rifinisce sift)" if A is Ae else "sift")
if res(A)>6: print('ATTENZIONE: allineamento dubbio, controlla i bordi della maschera a schermo')
A=A.copy(); A[:,2]/=k
G=cv2.warpAffine(g,A,(W,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
so,sg,smk=[cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).astype(np.float32) for a in (O,G,m)]
w=(cv2.dilate(smk,np.ones((5,5)))==0).astype(np.float32); d=so-sg; w*=(np.abs(cv2.GaussianBlur(d,(0,0),3)).max(2)<14)
R_=((12,1),(50,.05),(150,.002)); num=sum(cv2.GaussianBlur(d*w[...,None],(0,0),r)*a for r,a in R_); den=sum(cv2.GaussianBlur(w,(0,0),r)*a for r,a in R_)[...,None]+1e-6
c=cv2.resize(cv2.GaussianBlur(num/den,(0,0),6),(W,H),interpolation=cv2.INTER_CUBIC); print('correzione luce',c[m>0].mean(0).round(2))
a=cv2.GaussianBlur(cv2.erode(m,np.ones((21,21))),(0,0),5).astype(np.float32)[...,None]/255; a[m==0]=0
R=np.clip(O*(1-a)+(G+c)*a+.5,0,255).astype(np.uint8); print('pixel diversi fuori maschera:',int((R[m==0]!=O[m==0]).sum()))
Image.fromarray(R).save('comp.png',icc_profile=icc); Image.fromarray(O).save('orig4k.png'); cv2.imwrite('mask.png',m)
def box(i,x0,y0,x1,y1,wd): z=i[int(y0*sy):int(y1*sy),int(x0*s):int(x1*s)]; return cv2.resize(z,(wd,int(wd*z.shape[0]/z.shape[1])),interpolation=cv2.INTER_AREA)
v=R.copy(); cn,_=cv2.findContours(m,0,1); cv2.drawContours(v,cn,-1,(0,255,255),5); h9=round(900*H/W)
Image.fromarray(np.hstack([cv2.resize(x,(900,h9),interpolation=cv2.INTER_AREA) for x in (v,R)])).save('c_full.jpg',quality=92)
for n,b in J.get('zoom',{}).items(): Image.fromarray(np.hstack([box(i,*b,800) for i in (O,R)])).save(f'c_{n}.jpg',quality=92)
# Foglio unico per il controllo: tutti gli zoom (prima | dopo) in una sola immagine larga 1560 px, da guardare al posto dei singoli c_*.jpg
P=[]
for n,b in J.get('zoom',{}).items():
    t=np.hstack([box(i,*b,380) for i in (O,R)]); t=np.vstack([np.full((34,t.shape[1],3),255,np.uint8),t]); cv2.putText(t,n+'  prima | dopo',(8,25),0,.8,(0,0,0),2); P.append(t)
if P:
    righe=[]
    for i in range(0,len(P),2):
        r=P[i:i+2]; hh=max(x.shape[0] for x in r); r=[np.vstack([x,np.full((hh-x.shape[0],x.shape[1],3),255,np.uint8)]) for x in r]
        if len(r)==1: r.append(np.full((hh,r[0].shape[1],3),255,np.uint8))
        righe.append(np.hstack([r[0],np.full((hh,40,3),255,np.uint8),r[1]]))
    Image.fromarray(np.vstack(righe)).save('c_foglio.jpg',quality=88); print('foglio controllo: c_foglio.jpg')
