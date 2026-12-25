import sys; ROOT = sys.argv[1].rstrip('/')
# Splits the paintings into moving parts and bakes their maps. map: red = hair (0 root, 1 tip), green = coat, blue = face. bone: red = head, green = arm.
import numpy as np, cv2, json
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, binary_dilation, label
d=ROOT+'/'; o=d+'rig/'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rd=lambda n:np.asarray(Image.open(d+n+'.png').convert('RGBA'),np.float32)/255
def poly(shape,pts,blur=1.2): m=np.zeros(shape,np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],1); return G(m.astype(np.float32),blur)
def save(n,A,box=None):
    if box: A=A[box[1]:box[3],box[0]:box[2]]
    Image.fromarray((A.clip(0,1)*255).astype(np.uint8)).save(o+n+'.png'); return A
def fill(A,m,r=7): rgb=(A[...,:3]*255).astype(np.uint8); f=cv2.inpaint(rgb,(m>0.02).astype(np.uint8),r,cv2.INPAINT_TELEA).astype(np.float32)/255; return np.dstack([f,A[...,3]])
def maps(n,A,face,rface,hairok,coatok,scalp,hr,head,arm,k=4):
    H,W=A.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(np.float32); hs=cv2.cvtColor((A[...,:3]*255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32); hu,sa,va,al=hs[...,0]*2,hs[...,1]/255,hs[...,2]/255,A[...,3]
    fd=np.hypot((x-face[0])/rface[0],(y-face[1])/rface[1]); hair=(((hu<27)|(hu>350))&(sa>0.6)&(va>0.12)|((hu>200)&(hu<250)&(sa>0.2)))&(al>0.25)&hairok(x,y); hair=G(hair.astype(np.float32),5)>0.4; hair=G(maximum_filter(hair.astype(np.float32),int(H/70)|1),H/110)
    coat=((hu>27)&(hu<54)&(sa>0.5))&(al>0.25); cw=np.clip(coatok(x,y),0,1); coat=G((G(coat.astype(np.float32),7)>0.35).astype(np.float32),6); coat=G(maximum_filter(coat,int(H/60)|1)*cw,H/90)
    keep=1-G((fd<1.12).astype(np.float32),H/140); h=hair*sm(hr[0],hr[1],np.hypot(x-scalp[0],y-scalp[1]))*keep; b=np.sqrt(np.clip(1-fd**2,0,1))**1.0; f=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((W//k,H//k),Image.BILINEAR)
    m1=[f(h),f(coat*(1-hair*0.8)),f(G(b,3))]; m2=[f(np.clip(head(x,y,hair),0,1)),f(np.clip(arm(x,y),0,1)),f(x*0)]; Image.merge('RGB',m1).save(o+n+'-map.png'); Image.merge('RGB',m2).save(o+n+'-bone.png'); Image.fromarray(((A[...,:3]*A[...,3:]*0.3+0.7*np.dstack([np.asarray(q.resize((W,H)),np.float32)/255 for q in m1])).clip(0,1)*255).astype(np.uint8)).resize((int(W*420/H),420)).save(o+n+'-v.png'); return h,coat*(1-hair*0.8),np.clip(head(x,y,hair),0,1)
# ---------- standing ----------
A=rd('stand'); sh=A.shape[:2]; hs=cv2.cvtColor((A[...,:3]*255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32); coin=poly(sh,cv2.ellipse2Poly((80,279),(20,22),0,0,360,8),0.8); finger=poly(sh,[(74,300),(72,292),(77,286),(84,285),(90,290),(90,300)],0.8); coin*=1-finger
reg=poly(sh,[(50,282),(112,282),(132,306),(160,345),(158,366),(174,404),(188,430),(203,440),(206,476),(200,520),(188,530),(160,500),(120,410),(66,372),(50,330)],0.8); skin=((hs[...,1]/255<0.74)|(sh[0]<0))&(hs[...,0]*2<34); yy,xx=np.mgrid[0:sh[0],0:sh[1]]; armm=reg*np.where(yy<425,1,G((skin|(yy<440)).astype(np.float32),1.0)>0.45)*(1-coin); armm=G(armm,0.6)
FA=A.copy(); f2=fill(FA,np.where((armm<0.5)&(yy>380)&(yy<560)&(xx<230),1,0).astype(np.float32),5); arma=np.maximum(armm*A[...,3],poly(sh,[(150,455),(204,455),(206,520),(188,540),(166,520)],2)); FA=np.dstack([np.where((armm>0.5)[...,None],A[...,:3],f2[...,:3]),arma]); save('arm',FA,(40,250,220,560))
CO=A.copy(); cf=fill(CO,finger,4); CO=np.dstack([cf[...,:3],np.maximum(coin*A[...,3],poly(sh,cv2.ellipse2Poly((80,279),(18,20),0,0,360,8),0.8))]); save('coin',CO,(56,254,104,304))
jarp=poly(sh,[(419,566),(424,560),(440,574),(447,576),(452,560),(490,560),(494,585),(506,610),(508,655),(498,676),(470,688),(440,687),(424,668),(418,640),(418,600)],1.0); J=A.copy(); J[...,3]=jarp*A[...,3]; save('jar',J,(410,552,516,696))
BD=A.copy(); gone=np.clip(armm+coin+finger,0,1); hole=(gone>0.03); ins=hole&(yy>452); BD=fill(BD,ins.astype(np.float32),6); BD[...,3]=np.where(hole&~ins,A[...,3]*(1-np.clip(gone*1.2,0,1)),BD[...,3]); BD=fill(BD,maximum_filter(jarp,7),9); jr=G(maximum_filter(jarp,9),6)[...,None]; BD=np.dstack([BD[...,:3]*(1-0.45*jr),BD[...,3]]); save('body',BD)
SL=A.copy(); SL[...,3]=A[...,3]*poly(sh,[(148,482),(160,474),(170,500),(186,524),(204,524),(206,600),(150,600)],1.0)*(1-armm); save('sleeve',SL,(140,466,216,604))
maps('body',BD,(418,150),(56,76),lambda x,y:(y<450)&~((y>255)&(x>262)&(x<560))&~((x<178)&(y>240))&~((x>515)&(y>330)),lambda x,y:sm(520,1090,y)*np.clip(np.abs(x-400)/170,0.25,1),(415,120),(60,330),lambda x,y,h:np.maximum(sm(285,215,y)*(np.abs(x-410)<230),h*sm(500,230,y)),lambda x,y:x*0)
# ---------- the two attack paintings, for the cut-ins ----------
B=rd('steal'); sh=B.shape[:2]; yy,xx=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32); raw=np.asarray(Image.open(d+'src/5.webp').convert('RGB'),np.float32)/255; br=raw.max(-1)
bag=poly(sh,[(176,352),(216,352),(216,392),(252,412),(256,440),(290,474),(286,502),(252,490),(262,506),(288,520),(290,560),(270,578),(248,574),(240,620),(200,644),(130,634),(80,600),(64,560),(80,500),(120,462),(80,466),(80,424),(136,430),(136,392),(172,388)],1.0); BG=np.dstack([raw,bag*np.clip(sm(0.05,0.13,G(br,1.5))+poly(sh,[(100,480),(220,470),(238,600),(200,630),(130,620),(80,570)],8),0,1)]); save('bag',BG,(56,344,300,652))
for i,(cx,cy,r) in enumerate(((232,740,52),(320,630,34),(78,697,38))): q=np.dstack([raw,poly(sh,cv2.ellipse2Poly((cx,cy),(r,r),0,0,360,8),1.0)*sm(0.16,0.34,G(br,0.8))]); save('gold%d'%i,q,(cx-r-3,cy-r-3,cx+r+3,cy+r+3))
wipe=np.clip(maximum_filter(bag,5)+((xx<300)&(yy>372))+((xx<372)&(yy>560)),0,1); B[...,3]*=1-G(wipe.astype(np.float32),0.8); core=(xx<560)&(yy>540); B[...,3]=np.where(core,B[...,3]*sm(0.16,0.32,G(br,3)),B[...,3]); save('steal',B)
Sm=maps('steal',B,(1080,185),(110,150),lambda x,y:(y<540)&(x>425)&~((x>880)&(x<1210)&(y>290))&~((x<760)&(y>315))&~((x>715)&(x<960)&(y>262))&~((x>1180)&(y>560)),lambda x,y:np.maximum(sm(560,800,y)*(x<760),sm(1160,1420,x)*(y>300)),(1060,110),(110,560),lambda x,y,h:np.maximum(sm(330,250,y)*(np.abs(x-1060)<170),h*sm(700,150,np.hypot(x-1060,y-150))),lambda x,y:sm(800,690,x+0.25*(y-300))*sm(600,560,y)*np.maximum(sm(262,300,y),sm(450,425,x)))
D=rd('jar'); raw=np.asarray(Image.open(d+'src/4.webp').convert('RGB'),np.float32)/255; D[...,3]*=1-G(((xx>1318)|((xx>1262)&(yy>610))|((xx>1262)&(yy<440))).astype(np.float32),1.5); save('throw',D)
Dm=maps('throw',D,(690,215),(105,135),lambda x,y:(y<540)&~((x>470)&(y>290))&~((x>395)&(y>430))&~((x<330)&(y>395)),lambda x,y:np.maximum(sm(470,150,x)*(y>440),sm(600,860,y)*(x>740)*(x<1160)),(690,120),(110,560),lambda x,y,h:np.maximum(sm(345,262,y)*(np.abs(x-690)<160),h*sm(700,150,np.hypot(x-690,y-150))),lambda x,y:sm(780,960,x)*sm(760,640,y-0.12*(x-760))*sm(255,315,y))
F=rd('face'); save('face',F); maps('face',F,(655,315),(155,225),lambda x,y:(y<1050)&~((x>470)&(y>520)&(x<900))&~((x>300)&(y>700)&(x<900))&~((x>250)&(y>830)),lambda x,y:sm(800,1500,y)*0.7,(640,200),(150,800),lambda x,y,h:np.maximum(sm(590,440,y)*(np.abs(x-640)<330),h*sm(1000,420,y)),lambda x,y:x*0)
# ---------- whole attack poses: the painting's upper body on the standing legs ----------
L0=np.dstack([fill(A,maximum_filter(jarp,15),9)[...,:3],A[...,3]]); L0=np.dstack([L0[...,:3]*(1-0.4*G(maximum_filter(jarp,15),10)[...,None]),L0[...,3]]); lp=poly(L0.shape[:2],[(255,585),(425,585),(500,640),(520,760),(560,900),(612,985),(625,1060),(665,1090),(660,1135),(655,1300),(720,1420),(720,1511),(600,1511),(600,1380),(590,1290),(520,1130),(500,1040),(440,900),(372,790),(345,800),(300,985),(300,1060),(290,1130),(230,1290),(230,1440),(130,1475),(40,1475),(40,1400),(120,1300),(150,1130),(145,1085),(175,1030),(178,960),(195,860),(215,700)],2.0); L0=np.dstack([L0[...,:3],np.ones(lp.shape)])*(lp*A[...,3])[...,None]
def wa(P,s,rot,src,dst,size): M=cv2.getRotationMatrix2D(src,rot,s); M[:,2]+=np.array(dst)-np.array(src); return cv2.warpAffine(P.astype(np.float32),M,size,flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def whole(n,U,extra,mp,hip,ang,leg,s=0.6,off=(20,30),size=(1010,1620)):
    U=U.copy(); y,x=np.mgrid[0:U.shape[0],0:U.shape[1]].astype(np.float32); f=1-poly(U.shape[:2],leg,14)*sm(hip[1]-30,hip[1]+80,y); U[...,3]*=f*(1-sm(845,896,y+10*np.sin(x*0.05)+6*np.sin(x*0.13)))
    if extra is not None: U=np.dstack([U[...,:3]*(1-extra[...,3:])+extra[...,:3]*extra[...,3:],np.maximum(U[...,3],extra[...,3])])
    P=np.dstack([U[...,:3]*U[...,3:],U[...,3]]); u=wa(P,s,0,(0,0),off,size); h=(hip[0]*s+off[0],hip[1]*s+off[1]); l=wa(L0,1.0,ang,(340,600),h,size); C=u+l*(1-u[...,3:]); a=C[...,3:]; C=np.dstack([np.where(a>0.01,C[...,:3]/np.maximum(a,0.01),0),a]).clip(0,1); ys,xs=np.nonzero(C[...,3]>0.03); b=(max(0,xs.min()-4),max(0,ys.min()-4),xs.max()+5,ys.max()+5); save(n,C,b); W,H=b[2]-b[0],b[3]-b[1]
    q=[wa(m,s,0,(0,0),off,size)[b[1]:b[3],b[0]:b[2]] for m in mp]; q[1]=q[1]*0.9; z=q[0]*0; f=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR); Image.merge('RGB',[f(q[0]),f(q[1]),f(z)]).save(o+n+'-map.png'); Image.merge('RGB',[f(q[2]),f(z),f(z)]).save(o+n+'-bone.png'); print(n,(W,H),'hip',(round(h[0]-b[0]),round(h[1]-b[1])))
whole('leap',B,BG,Sm,(800,735),-14,[(540,690),(760,640),(1070,770),(1090,899),(540,899)]); whole('cast',D,None,Dm,(560,700),10,[(150,899),(210,760),(400,640),(760,760),(760,899)])
v=[Image.open(o+n+'-v.png') for n in('body','steal','throw','face')]; w=[Image.open(o+n+'.png') for n in('body','arm','coin','jar','sleeve','bag','leap','cast')]; O=Image.new('RGBA',(2000,1180),(70,95,125,255)); X=0
for i in v: O.paste(i,(X,0)); X+=i.width+6
X=0
for i in w: k=min(1,740/i.height)*(1 if i.height>740 else 1); i=i.resize((int(i.width*k),int(i.height*k))); O.alpha_composite(i,(X,430)); X+=i.width+8
O.convert('RGB').save(d+'rv.png')
