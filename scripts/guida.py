# uso: guida.py [guida.json]   (nella cartella della pagina) -> up/5_guida.jpg e c_guida.jpg
# Incolla lo still life sullo scatto: solo specchio, rotazione e scala, mai deformato.
# Poi rimette SOPRA braccia, mani, capelli e abiti che coprivano la borsa originale.
import sys, json, os, cv2, numpy as np
from PIL import Image
J=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'guida.json'))
if 'davanti' not in J: sys.exit('Manca "davanti": elencare le parti che coprono la borsa, oppure [] se nulla la copre')
I=Image.open('scatto.jpg'); icc=I.info.get('icc_profile'); o=np.asarray(I.convert('RGB')); H,W=o.shape[:2]; s=W/1280
S=np.asarray(Image.open(J.get('still','still.jpg')).convert('RGB')); k=S.shape[1]/1068
q=lambda P,u:np.int32([(x*u,y*u) for x,y in P])
def pol(Ps,u,h,w):
    z=np.zeros((h,w),np.uint8)
    for P in Ps: cv2.fillPoly(z,[q(P,u)],255,cv2.LINE_AA)
    return z
def met(A,m,c): m=(m.astype(np.float32)/255)[...,None]; return A*(1-m)+c*m
# 1. toglie la borsa vecchia (riempimento grezzo: serve solo da guida)
old=pol(J.get('togli',[]),s,H,W); f=600/W
sm=lambda a,i=cv2.INTER_AREA:cv2.resize(a,None,fx=f,fy=f,interpolation=i)
fill=cv2.resize(cv2.inpaint(sm(o),((sm(old)>0)*255).astype(np.uint8),5,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC)
G=met(o.astype(np.float32),cv2.GaussianBlur(old,(0,0),2),fill)
# 2. manici dietro la borsa, still life, manici davanti
def manici(G,dietro):
    for M in J.get('manici',[]):
        if bool(M.get('dietro'))!=dietro: continue
        z=np.zeros((H,W),np.uint8); cv2.polylines(z,[q(M['punti'],s)],False,255,max(1,int(M['spessore']*s)),cv2.LINE_AA); G=met(G,z,np.float32(M['colore']))
    return G
G=manici(G,True)
a=np.radians(J['angolo']); c=J['scala']; ax,ay=J['ancora_still']; bx,by=J['ancora_scatto']; v=-1 if J.get('specchia') else 1
R=c*np.float32([[v*np.cos(a),-np.sin(a)],[v*np.sin(a),np.cos(a)]])     # still 1068 -> scatto 1280
M=np.hstack([R*s/k,(np.float32([bx,by])*s-R@np.float32([ax,ay])*s)[:,None]])
m=pol([J['contorno']],k,*S.shape[:2])
if J.get('scontorna',True):   # toglie lo sfondo chiaro; mettere false per prodotti bianchi o chiari
    z=cv2.bitwise_and(m,((S.min(2)<225)*255).astype(np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(z)
    cn,_=cv2.findContours(((lab==1+np.argmax(st[1:,4]))*255).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m=np.zeros_like(m); cv2.drawContours(m,cn,-1,255,-1); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((15,15)))
m=cv2.erode(m,np.ones((7,7)))
if J.get('logo'): S=cv2.inpaint(S,pol(J['logo'],k,*S.shape[:2]),9,cv2.INPAINT_TELEA)   # cancella le scritte, che con lo specchio uscirebbero al contrario
elif J.get('specchia'): print('ATTENZIONE: still life specchiato senza "logo": le scritte escono al contrario')
bag=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_AREA); G=met(G,bag,cv2.warpAffine(S,M,(W,H),flags=cv2.INTER_AREA).astype(np.float32))
G=manici(G,False)
# 3. ombra di contatto e parti davanti, prese dallo scatto
front=cv2.GaussianBlur(pol(J['davanti'],s,H,W),(0,0),1.5)
sh=cv2.GaussianBlur(front,(0,0),14*s).astype(np.float32)/255*.6*(bag/255.); G*=(1-sh)[...,None]
G=np.clip(met(G,front,o.astype(np.float32)),0,255).astype(np.uint8)
os.makedirs('up',exist_ok=True); n=J.get('uscita','up/5_guida.jpg'); Image.fromarray(G).save(n,quality=94,icc_profile=icc)
h=round(900*H/W); Image.fromarray(np.hstack([cv2.resize(x,(900,h),interpolation=cv2.INTER_AREA) for x in (o,G)])).save('c_guida.jpg',quality=90)
print('scritta',n,'- guardare c_guida.jpg')
