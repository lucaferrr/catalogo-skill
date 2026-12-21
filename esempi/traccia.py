import cv2, numpy as np
from PIL import Image
K=.87; C=np.asarray(Image.open('../52_v1_borsa_grande_4K.png').convert('RGB')); H,W=C.shape[:2]; s=W/1280
q=lambda P:np.int32([(x*s,y*s) for x,y in P])
bag=np.zeros((H,W),np.uint8); cv2.fillPoly(bag,[q([(545,712),(556,704),(566,698),(640,694),(728,695),(820,698),(890,704),(897,686),(908,688),(918,735),(920,760),(908,770),(905,880),(890,899),(575,899),(556,880),(552,845),(530,845),(530,800),(538,740)])],255)
hole=cv2.dilate(bag,np.ones((25,25))); lines=np.zeros_like(bag)
for P in ([(697,318),(660,430),(600,590),(556,712)],[(772,338),(830,480),(875,620),(900,700)]): cv2.polylines(lines,[q(P)],False,255,int(16*s))
f=.25; sm=lambda a,i=cv2.INTER_AREA:cv2.resize(a,None,fx=f,fy=f,interpolation=i)
def fill(img,m): z=cv2.inpaint(sm(img),(sm(m)>0).astype(np.uint8),5,cv2.INPAINT_TELEA); z=cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(m,(0,0),3)[...,None]/255.; return (img*(1-a)+z*a).astype(np.uint8)
B=fill(fill(C,hole),lines)
M=np.float32([[K,0,728*s*(1-K)],[0,K,700*s*(1-K)]]); b2=cv2.warpAffine(C,M,(W,H),flags=cv2.INTER_AREA); a2=cv2.GaussianBlur(cv2.warpAffine(bag,M,(W,H)),(0,0),2)[...,None]/255.
R=(B*(1-a2)+b2*a2).astype(np.uint8)
t=lambda x,y:(728+(x-728)*K,700+(y-700)*K)
for P in ([(697,318),t(556,706)],[(772,338),t(902,690)]): cv2.polylines(R,[q(P)],False,(196,158,84),int(5*s),cv2.LINE_AA)
R=cv2.resize(R,(2400,3000),interpolation=cv2.INTER_AREA); I=Image.open('scatto.jpg'); Image.fromarray(R).save('up/1_traccia.jpg',quality=96,subsampling=0,icc_profile=I.info.get('icc_profile'))
Image.fromarray(R).resize((1280,1600)).crop((300,0,950,1000)).save('p_traccia.jpg')
