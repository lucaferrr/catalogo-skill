import cv2, numpy as np
from PIL import Image
I=Image.open('comp.png'); icc=I.info.get('icc_profile'); C=np.asarray(I.convert('RGB')); O=np.asarray(Image.open('orig4k.png').convert('RGB')).astype(np.float32); m=cv2.imread('mask.png',0)
H,W=C.shape[:2]; s=W/1280; R=C.astype(np.float32); q=lambda P:np.int32([(x*s,y*s) for x,y in P]); LU=np.float32([.299,.587,.114])
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def pol(*P,w=0):
    z=np.zeros((H,W),np.uint8)
    for p in P: cv2.polylines(z,[q(p)],False,1,int(w*s)) if w else cv2.fillPoly(z,[q(p)],1)
    return z
# 1 maglietta: sfumatura larga verso l'originale a destra della tracolla
d=cv2.distanceTransform((m>0).astype(np.uint8),cv2.DIST_L2,5)/s
reg=cv2.GaussianBlur(pol([(585,585),(700,585),(700,860),(600,900),(530,960),(500,960),(500,895),(530,860),(560,780)]).astype(np.float32),(0,0),6*s)
a=(1-(1-st(d,2,30))*reg)[...,None]; R=O*(1-a)+R*a
# 2 colore pelle verso catalogo (patta 95,61,47; corpo 99,71,66; campione 116,71,48)
L=R@LU; sat=(R.max(2)-R.min(2))/np.maximum(R.max(2),1)
z=pol([(300,1045),(740,1120),(770,1125),(770,1235),(815,1240),(815,1385),(740,1390),(715,1405),(600,1400),(240,1345),(240,1260),(250,1180),(262,1070)])|pol([(268,1130),(285,1060),(330,985),(400,870),(470,760),(540,620),(590,540),(640,490),(690,478),(740,486),(790,515),(815,542)],w=46)
z&=1-pol([(712,960),(738,1060),(752,1098),(764,1125),(775,1148),(805,1165),(870,1100),(870,960)]); z&=1-pol([(806,530),(800,495),(900,480),(900,620),(815,560)])
w=cv2.GaussianBlur((z*st(sat,.22,.38)*(1-st(L,105,150))).astype(np.float32),(0,0),1.5)[...,None]
T=R*np.float32([1.04,1.13,1.18])*(1+.12*cv2.resize(cv2.GaussianBlur(cv2.resize(pol([(200,1235),(300,1238),(700,1308),(780,1308),(780,1450),(200,1450)]).astype(np.float32),None,fx=.25,fy=.25),(0,0),16*s/4),(W,H)))[...,None]
R=R*(1-w)+T*w
# 3 CITY 93%
x0,y0,x1,y1=[int(v*s) for v in (482,1232,516,1248)]; P=R[y0:y1,x0:x1].copy(); l=P@LU; bgm=cv2.medianBlur(np.clip(l,0,255).astype(np.uint8),51).astype(np.float32); zz=pol([(483,1233.5),(513,1238.5),(513,1247),(483,1242.5)])[y0:y1,x0:x1]; k=cv2.dilate((l-bgm>14).astype(np.uint8)&zz,E(9))&cv2.dilate(zz,E(3)); yy,xx=np.where((l-bgm>30)&(zz>0))
B=cv2.inpaint(np.clip(P,0,255).astype(np.uint8),k,5,cv2.INPAINT_TELEA).astype(np.float32); gr=np.random.default_rng(1).normal(0,1.5,B.shape[:2]).astype(np.float32); B+=cv2.GaussianBlur(gr,(0,0),1)[...,None]*k[...,None]
D=(P-B)*cv2.GaussianBlur(k.astype(np.float32),(0,0),1)[...,None]; cx,cy=(xx.min()+xx.max())/2,(yy.min()+yy.max())/2; print('CITY largo',round((xx.max()-xx.min())/s,1))
D=cv2.warpAffine(D,np.float32([[.93,0,cx*.07],[0,.93,cy*.07]]),(x1-x0,y1-y0),flags=cv2.INTER_CUBIC); R[y0:y1,x0:x1]=B+D
# still life
S=np.asarray(Image.open('still.jpg').convert('RGB')).astype(np.float32); ks=4016/1068; K=3
def gold(F,t=22): return st(F[...,0]-F[...,2],t,t+25)
def ell(F,c,r,u,t):
    X0,Y0=int((c[0]-r)*u),int((c[1]-r)*u); P=F[Y0:int((c[1]+r)*u),X0:int((c[0]+r)*u)]; g=((P[...,0]-P[...,2]>t)&(P@LU>95)).astype(np.uint8); g=cv2.morphologyEx(cv2.morphologyEx(g,cv2.MORPH_CLOSE,E(15)),cv2.MORPH_OPEN,E(15)); cn=max(cv2.findContours(g,0,2)[0],key=cv2.contourArea); h=cv2.convexHull(cn); x,y,ww,hh=cv2.boundingRect(h); return np.array([X0+x+ww/2,Y0+y+hh/2]),ww/2,hh/2
# 4 bottoni veri
for gc,sc in (((319.7,1194.1),(336.4,1167.4)),((689.6,1250.3),(771.4,1132.4))):
    G,gw,gh=ell(R,gc,19,s,30); Q,sw,sh=ell(S,sc,22,ks,30); print('bottone',(G/s).round(1),round(gw*2/s,1),round(gh*2/s,1),'still',(Q/ks).round(1),round(sw*2/ks,1),round(sh*2/ks,1))
    f=(gw+gh)/(sw+sh); t=np.deg2rad(15); A=np.float32([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])@np.diag([gw/sw,gh/sh]).astype(np.float32); M=np.float32(np.c_[A,G-A@Q])
    b=cv2.warpAffine(cv2.GaussianBlur(S,(0,0),.5),M,(W,H),flags=cv2.INTER_AREA); Y,X=np.mgrid[:H,:W]; rr=np.sqrt(((X-G[0])/gw)**2+((Y-G[1])/gh)**2); al=np.clip((1.0-rr)*gw/1.6,0,1).astype(np.float32)[...,None]
    i=rr<.9; b=b*(R[i].mean(0)/b[i].mean(0))**.6; R=R*(1-al)+b*al
np.save('prima_fibbia.npy',R[int(725*s):int(835*s),int(415*s):int(510*s)])
# 5 fibbia vera
src=np.float32([(334,643.1),(371.6,646.2),(360.6,695.5)])*ks; dst=np.float32([(460,742),(488.4,756),(478.4,797)])*s; M=cv2.getAffineTransform(src,dst)
bx=np.zeros(S.shape[:2],np.float32); cv2.fillPoly(bx,[np.int32([(x*ks,y*ks) for x,y in [(325,637),(378,637),(378,700),(350,700),(350,672),(325,678)]])],1)
gs=cv2.GaussianBlur(cv2.morphologyEx((gold(S)*bx>.4).astype(np.uint8),cv2.MORPH_CLOSE,E(7)).astype(np.float32),(0,0),1); al=cv2.warpAffine(gs,M,(W,H),flags=cv2.INTER_AREA); b=cv2.warpAffine(S,M,(W,H),flags=cv2.INTER_AREA)
zb=pol([(448,735),(495,735),(497,805),(470,805),(466,775),(448,772)]); ll=R@LU; og=((R[...,0]-R[...,2]>45)&(ll>82)&(zb>0)).astype(np.uint8); og=cv2.morphologyEx(og,cv2.MORPH_OPEN,E(5)); og=cv2.dilate(cv2.morphologyEx(og,cv2.MORPH_CLOSE,E(9)),E(11))
X0,Y0,X1,Y1=[int(v*s) for v in (440,725,505,815)]; sl=lambda z:z[Y0:Y1,X0:X1]
clean=cv2.inpaint(np.clip(sl(R),0,255).astype(np.uint8),sl(og),7,cv2.INPAINT_TELEA).astype(np.float32); ww=cv2.GaussianBlur(sl(og).astype(np.float32),(0,0),1)[...,None]; N=sl(R)*(1-ww)+clean*ww
def clona(N,P,dx,dy):
    pm=cv2.GaussianBlur(pol([(440+x/10,725+y/10) for x,y in P]).astype(np.float32),(0,0),2.5)[Y0:Y1,X0:X1,None]; big=R.copy(); big[Y0:Y1,X0:X1]=N
    return N*(1-pm)+np.roll(big,(-int(round(dy/10*s)),-int(round(dx/10*s))),(0,1))[Y0:Y1,X0:X1]*pm
N=clona(N,[(320,235),(335,150),(425,95),(445,200),(410,265)],55,-91)
N=clona(N,[(85,400),(165,380),(195,440),(110,475)],-62,90)
sd=cv2.GaussianBlur(np.roll(sl(al),(6,4),(0,1)),(0,0),5)[...,None]; N=N*(1-.28*sd)
aa=sl(al)[...,None]; gp=sl(b); om=sl(og)>0; gp=gp*(np.median(sl(R)[om],0)/np.median(gp[sl(al)>.8],0))**.4; R[Y0:Y1,X0:X1]=N*(1-aa)+gp*aa
R=np.clip(R+.5,0,255).astype(np.uint8); Ou=O.astype(np.uint8); R[m==0]=Ou[m==0]; print('fuori maschera diversi:',int((R[m==0]!=Ou[m==0]).sum()))
Image.fromarray(R).save('finale.png',icc_profile=icc)
t=lambda i,b_,w_:cv2.resize(i[int(b_[1]*s):int(b_[3]*s),int(b_[0]*s):int(b_[2]*s)],(w_,round(w_*(b_[3]-b_[1])/(b_[2]-b_[0]))),interpolation=cv2.INTER_AREA)
Image.fromarray(t(R,(220,440,900,1480),1150)).save('f_fin.jpg',quality=92)
