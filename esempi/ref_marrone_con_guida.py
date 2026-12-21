import cv2, numpy as np
from PIL import Image
I=Image.open('scatto.jpg'); I.save('up/1_scatto.jpg',quality=96,subsampling=0,icc_profile=I.info.get('icc_profile'))
S=np.asarray(Image.open('still.jpg').convert('RGB')); k=S.shape[1]/1068; H,W=S.shape[:2]
g=cv2.cvtColor(S,cv2.COLOR_RGB2GRAY)
# larghezza tracolla, perpendicolare, in px1068 e cm (verticale 15 cm = 295 px circa)
for y in (400,500,800,900):
    for lo,hi,nm in ((200,480,'sx'),(560,800,'dx')):
        x=np.where(g[int(y*k),int(lo*k):int(hi*k)]<150)[0]; x2=np.where(g[int((y+20)*k),int(lo*k):int(hi*k)]<150)[0]
        sl=(x2.mean()-x.mean())/(20*k); w=(x[-1]-x[0])/k/np.sqrt(1+sl*sl); print(nm,y,round(w,1),'px',round(w/19.2,2),'cm')
bg=(g>236).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(bg,connectivity=4)
big=np.isin(lb,[i for i in range(1,n) if st[i,4]>60000]); obj=cv2.morphologyEx((~big).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))
n,lb,st,_=cv2.connectedComponentsWithStats(obj); obj=np.isin(lb,[i for i in range(1,n) if st[i,4]>20000]).astype(np.uint8)
a=cv2.GaussianBlur(cv2.erode(obj,np.ones((3,3))).astype(np.float32),(0,0),1.2)[...,None]
f=g.astype(np.float32); F=S.astype(np.float32)
# nero -> Rovere: campione 116,71,48; corpo 99,71,66; patta 95,61,47. Nuvolatura ambrata a bassa frequenza
rng=np.random.default_rng(7); N=sum(cv2.resize(rng.normal(size=(H//d,W//d)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for d,w in ((700,.5),(300,.35),(120,.2)))
N=np.clip(cv2.GaussianBlur(N,(0,0),30),-1,1)
L=np.interp(f,[0,8,18,32,50,80,130,255],[20,36,49,59,70,86,106,140]).astype(np.float32)*(1+.10*N)
hue=np.float32([1.37,.90,.70])+N[...,None]*np.float32([.05,0,-.08]); Y=L[...,None]*hue
gold=np.clip((F[...,0]-F[...,2]-22)/25,0,1); gold=np.maximum(gold,cv2.dilate((gold>.5).astype(np.uint8),np.ones((5,5))).astype(np.float32)*(f>110))[...,None]
R=Y*(1-gold)+F*gold; R=np.clip(R*a+np.float32([236,236,236])*(1-a),0,255).astype(np.uint8)
P=Image.fromarray(R); P.save('still_rovere.png'); Im=Image.open('still.jpg').convert('RGB')
P.crop([int(v*k) for v in (190,160,880,1360)]).save('up/2_still_rovere.jpg',quality=94)
c=lambda Q,b,w:(lambda z:z.resize((w,round(w*z.height/z.width)),3))(Q.crop([int(v*k) for v in b]))
X=Image.new('RGB',(2100,2000),(236,236,236))
X.paste(c(P,(300,625,385,740),700),(0,0)); X.paste(c(P,(310,1140,365,1195),650),(720,0)); X.paste(c(P,(770,980,855,1280),560),(1500,0)); X.paste(c(P,(515,1135,600,1185),1400),(0,1000)); X.save('up/3_dettagli.jpg',quality=94)
C=Image.open('catalogo.png').convert('RGB'); q=2100/1600; d=lambda b,w:(lambda z:z.resize((w,round(w*z.height/z.width)),3))(C.crop([int(v*q) for v in b]))
Z=Image.new('RGB',(1500,1300),'white'); Z.paste(d((578,515,818,655),1500),(0,0)); Z.paste(d((20,975,102,1027),600),(0,900)); Z.save('up/4_colore_catalogo.jpg',quality=94)
# guida
o=np.asarray(I.convert('RGB')); GW,GH=2400,2999; o=cv2.resize(o,(GW,GH)); s=GW/1280; q=lambda P:np.int32([(x*s,y*s) for x,y in P])
old=np.zeros((GH,GW),np.uint8)
cv2.fillPoly(old,[q([(335,1030),(380,1035),(740,1100),(762,1150),(752,1400),(700,1445),(620,1445),(285,1365),(262,1340),(285,1180)]),q([(415,870),(425,780),(455,710),(545,715),(540,790),(505,890)])],255)
cv2.polylines(old,[q([(355,1045),(400,960),(455,870),(520,740),(570,640),(605,565),(650,505),(700,485)])],False,255,int(62*s))
old=cv2.dilate(old,np.ones((35,35)))
m=cv2.resize(old,None,fx=.25,fy=.25,interpolation=0); B=cv2.resize(cv2.inpaint(cv2.resize(o,(m.shape[1],m.shape[0]),interpolation=3),m,7,cv2.INPAINT_TELEA),(GW,GH)); B=np.where(old[...,None]>0,B,o).astype(np.float32)
br=np.float32([98,62,47])
def fill(z,msk,col): mm=cv2.GaussianBlur(msk.astype(np.float32),(0,0),1.5)[...,None]; return z*(1-mm)+col*mm
def ln(P,w): z=np.zeros((GH,GW),np.uint8); cv2.polylines(z,[q(P)],False,1,int(w*s),cv2.LINE_AA); return z
TW=30
B=fill(B,ln([(305,1075),(345,1040),(395,962),(450,870),(512,745),(565,640),(600,568),(645,508),(690,484)],TW),br); B=fill(B,ln([(690,484),(725,486),(765,503),(812,538)],13),br*.9)
z=np.zeros((GH,GW),np.uint8); cv2.fillPoly(z,[q([(725,1122),(775,1112),(768,1200),(752,1372),(735,1392),(690,1398)])],1); B=fill(B,z,br*.72)
B=fill(B,ln([(752,1110),(742,1225)],22),br*.95)
src=np.float32([(270,1015),(802,990),(802,1287),(272,1328)])*k; dst=np.float32([(292,1052),(738,1122),(694,1404),(246,1320)])*s
M=cv2.getPerspectiveTransform(src,dst); body=np.zeros((H,W),np.uint8); cv2.fillPoly(body,[np.int32([(x*k,y*k) for x,y in [(268,1012),(400,995),(770,986),(803,992),(803,1290),(268,1335)]])],1)
aa=cv2.warpPerspective(a[...,0]*body,M,(GW,GH),flags=cv2.INTER_AREA)[...,None]; bb=cv2.warpPerspective(R,M,(GW,GH),flags=cv2.INTER_AREA); B=B*(1-aa)+bb*aa
# portachiavi
tg=np.zeros((H,W),np.uint8); cv2.fillPoly(tg,[np.int32([(x*k,y*k) for x,y in [(803,1030),(806,985),(822,985),(822,1150),(838,1152),(850,1235),(830,1256),(836,1275),(800,1275),(795,1250)]])],1)
TM=np.float32([[.95*s/k,0,(768-812*.95)*s],[0,.95*s/k,(1112-1000*.95)*s]]); ta=cv2.warpAffine(a[...,0]*tg*(g<215),TM,(GW,GH),flags=cv2.INTER_AREA)[...,None]; tb=cv2.warpAffine(R,TM,(GW,GH),flags=cv2.INTER_AREA); B=B*(1-ta)+tb*ta
# braccio davanti
arm=np.zeros((GH,GW),np.uint8); cv2.fillPoly(arm,[q([(697,930),(715,1000),(730,1080),(757,1105),(762,1140),(800,1157),(850,1120),(880,900)])],1); B=np.where(arm[...,None]>0,o,B)
G=np.clip(B,0,255).astype(np.uint8); Image.fromarray(G).save('up/5_guida.jpg',quality=93)
V=Image.new('RGB',(2000,1250),'white'); V.paste(Image.open('up/2_still_rovere.jpg').resize((560,974)),(0,0)); V.paste(X.resize((640,610)),(570,0)); V.paste(Z.resize((640,555)),(570,640)); V.paste(Image.fromarray(G).crop((300,800,1800,3000)).resize((780,1144)),(1215,0)); V.save('p_ref.jpg',quality=92)
