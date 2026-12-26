import sys; ROOT = sys.argv[1].rstrip('/')
# Mr Pruett and the stranger: out of their grey backgrounds, split into parts, maps baked. Pictures of any size; worked at 1024x1536 and 1254x1254.
# map: red = hair, green = coat, blue = face. bone: red = head, green = arm, blue = jaw.
import os, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, maximum_filter, binary_erosion, binary_dilation
from rembg import remove, new_session
from pymatting import estimate_alpha_cf, estimate_foreground_ml
d=ROOT+'/two/'; o=ROOT+'/rig/'; ses=new_session('isnet-general-use'); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def load(n,size,pocket=None):
    p=d+n+'.webp'; im=Image.open(p if os.path.exists(p) else d+n+'-small.png').convert('RGB').resize(size,Image.LANCZOS); m=np.asarray(remove(im,session=ses,only_mask=True),np.float32)/255; I=np.asarray(im,np.float64)/255
    edge=np.concatenate([I[:16].reshape(-1,3),I[:,:16].reshape(-1,3),I[:,-16:].reshape(-1,3)]); D=np.linalg.norm(I-np.median(edge,0),axis=-1); bg=(G(D,1)<0.045)&(m<0.55); tri=np.full(m.shape,0.5); tri[binary_erosion(m>0.93,iterations=4)&(G(D,1.5)>0.06)]=1; tri[binary_erosion(binary_erosion(m>0.97,iterations=16))]=1; tri[binary_erosion(m<0.04,iterations=6)|binary_erosion(bg,iterations=2)]=0
    if pocket is not None: pk=poly(m.shape,pocket,0.1)>0.5; tri[pk&(G(D,1)<0.10)]=0; tri[pk&(G(D,1)>=0.10)&(tri==1)]=0.5
    a=estimate_alpha_cf(I,tri); a=np.clip((a-0.04)/0.92,0,1); F=estimate_foreground_ml(I,a); A=np.dstack([F,a]).astype(np.float32).clip(0,1); print(n,'from',p if os.path.exists(p) else 'preview'); return A
def poly(sh,pts,blur=1.4): m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],1); return G(m.astype(np.float32),blur)
def fill(A,m,r=9): return np.dstack([cv2.inpaint((A[...,:3]*255).astype(np.uint8),(m>0.02).astype(np.uint8),r,cv2.INPAINT_TELEA).astype(np.float32)/255,A[...,3]])
def save(n,A,box=None): A=A if box is None else A[box[1]:box[3],box[0]:box[2]]; Image.fromarray((A.clip(0,1)*255).astype(np.uint8)).save(o+n+'.png')
def maps(n,sh,m1,m2,k=4): f=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((sh[1]//k,sh[0]//k),Image.BILINEAR); Image.merge('RGB',[f(a) for a in m1]).save(o+n+'-map.png'); Image.merge('RGB',[f(a) for a in m2]).save(o+n+'-bone.png')
hsv=lambda A:(lambda h:(h[...,0]*2.,h[...,1]/255.,h[...,2]/255.))(cv2.cvtColor((A[...,:3]*255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32))
face=lambda x,y,c,r:np.sqrt(np.clip(1-((x-c[0])/r[0])**2-((y-c[1])/r[1])**2,0,1))
# ---------- Mr Pruett ----------
A=load('pruett',(1024,1536)); sh=A.shape[:2]; y,x=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32); H,Sa,Va=hsv(A)
hat=poly(sh,[(374,100),(377,92),(386,88),(400,87),(420,88),(432,84),(437,69),(448,47),(462,32),(480,24),(500,20),(520,21),(546,27),(571,39),(591,57),(605,77),(612,100),(611,125),(606,149),(622,166),(635,184),(636,197),(629,205),(612,207),(604,200),(590,181),(572,163),(550,149),(520,136),(490,127),(460,121),(430,118),(413,120),(400,133),(388,124),(378,111)],0.9); HT=A.copy(); HT[...,3]*=hat; save('phat',HT,(350,4,656,220))
# under it he is quite bald, but for three hairs
B=A.copy(); edge_=(maximum_filter(hat,19)>0.02)&(hat<0.5)&((y<116)|((x>606)&(y<206))|((x<398)&(y<136))); gone=(maximum_filter(hat,7)>0.02)|edge_; cx,cy,rx,ry=503,152,99,104; e=np.hypot((x-cx)/rx,(y-cy)/ry); dome=sm(1.008,0.985,e); zz=np.sqrt(np.clip(1-e**2,0,1)); nx,ny=(x-cx)/rx,(y-cy)/ry; warm=np.clip(-0.62*nx-0.42*ny+0.66*zz,0,1); cool=np.clip(0.95*nx-0.25*ny,0,1)*np.clip((e-0.62)/0.38,0,1)
bald=np.array((0.45,0.20,0.14))+np.array((0.52,0.37,0.28))*warm[...,None]**1.15+np.array((0.12,0.24,0.85))*cool[...,None]**1.3; spec=np.exp(-(((x-452)/24)**2+((y-92)/17)**2)); bald=bald+spec[...,None]*np.array((0.32,0.36,0.34)); bald=bald*(1-0.55*sm(0.955,0.995,e)*(1-cool))[...,None]; bald+=np.random.default_rng(2).normal(0,0.012,sh)[...,None]; im=Image.fromarray((np.dstack([bald,dome]).clip(0,1)*255).astype(np.uint8)).resize((sh[1]*2,sh[0]*2)); dr=ImageDraw.Draw(im)
for (ax,ay),(bx,by),(tx,ty) in (((494,54),(484,30),(466,38)),((505,53),(506,26),(494,28)),((517,54),(532,31),(550,42))):
    P=[((1-t)**2*ax+2*t*(1-t)*bx+t*t*tx,(1-t)**2*ay+2*t*(1-t)*by+t*t*ty) for t in np.linspace(0,1,40)]; [dr.ellipse((px*2-w,py*2-w,px*2+w,py*2+w),fill=(206,104,30,255)) for (px,py),w in zip(P,np.linspace(2.6,0.9,40))]
bd=np.asarray(im.resize((sh[1],sh[0]),Image.LANCZOS),np.float32)/255; skinline=118+np.clip(x-430,0,None)*0.10+np.clip(x-500,0,None)**1.5*0.028; sl=np.clip(skinline[0]+9,0,sh[0]-20).astype(int); fc=np.stack([np.stack([A[sl+q,np.arange(sh[1]),c] for q in range(0,9)]).mean(0) for c in range(3)],-1); fc[:408]=fc[408]; fc[588:]=fc[588]; fc=G(fc,(9,0)); near=np.exp(-np.clip(skinline-y+2,0,None)/26)[...,None]; bd=np.dstack([bd[...,:3]*(1-near)+fc[None]*near*np.where(cool>0.25,1,1)[...,None],bd[...,3]]); k=gone&(y<skinline+10); k=G(k.astype(np.float32),(4.5,1.6)); rgb=B[...,:3]*(1-k[...,None])+bd[...,:3]*k[...,None]; B=np.dstack([rgb,np.where(gone,np.maximum(bd[...,3],B[...,3]*(1-maximum_filter(hat,5))*(~edge_)),B[...,3])])
save('pruett',B); st=((H<42)|(H>345))&(Sa>0.45)&(Va>0.35)&(y>195)&(y<268)&(x>330)&(x<548); stm=G(maximum_filter(G(st.astype(np.float32),3)*(G(st.astype(np.float32),3)>0.4),7),5); tip=np.maximum(sm(400,345,x),sm(500,545,x)*0.5); coat=((H>330)|(H<14))&(Sa>0.4)&(A[...,3]>0.3); cw=G(coat.astype(np.float32),8)*np.maximum((x<360)*sm(720,1120,y),(x>740)*sm(760,1080,y))
head=sm(345,262,y)*(x>315)*(x<680); jaw=np.exp(-(((x-440)/84)**2+((y-296)/42)**2)**1.7)*sm(250,270,y); arm=sm(445,335,y)*sm(300,250,x); maps('pruett',sh,[stm*tip,G(cw,8),G(face(x,y,(440,190),(95,85)),4)],[G(head.astype(np.float32),9),G(arm,7),G(jaw,4)])
# ---------- the stranger ----------
A=load('stranger',(1254,1254),[(286,520),(330,520),(352,600),(350,690),(318,690),(296,620)]); sh=A.shape[:2]; y,x=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32); H,Sa,Va=hsv(A)
hand=poly(sh,[(838,382),(862,378),(880,376),(890,367),(906,362),(926,362),(939,373),(937,390),(920,402),(900,405),(889,411),(884,424),(888,442),(895,456),(907,470),(918,504),(918,522),(908,530),(894,524),(889,512),(890,524),(884,543),(866,557),(853,550),(846,556),(828,564),(815,556),(815,549),(796,553),(778,551),(770,540),(776,531),(792,524),(794,512),(786,500),(778,480),(774,458),(775,440),(783,420),(797,404),(815,392)],1.0); sk=((H<46)|(H>340))&(Sa>0.16)&(Va>0.34); sk=cv2.morphologyEx(sk.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))); sk=maximum_filter(sk,3); hm=G(sk.astype(np.float32),0.9)*hand; HD=A.copy(); HD[...,3]*=hm; save('shand',HD,(736,340,960,584))
mk=(maximum_filter(hm,9)>0.04).astype(np.uint8); rgb=cv2.inpaint((A[...,:3]*(A[...,3:]>0.4)*255).astype(np.uint8),mk,9,cv2.INPAINT_TELEA).astype(np.float32)/255; al=cv2.inpaint((A[...,3]*255).astype(np.uint8),mk,9,cv2.INPAINT_TELEA).astype(np.float32)/255; al=np.where(mk>0,sm(0.45,0.75,G(al,2)),A[...,3]); w=G(mk.astype(np.float32),1.2)[...,None]; B=np.dstack([A[...,:3]*(1-w)+rgb*w*0.8,al]); save('stranger',B)
hair=((Sa<0.42)|((H>30)&(H<62)&(Va>0.5)))&(Va>0.3)&(A[...,3]>0.2)&(y<330)&(((x<395)&(x>270))|((x>545)&(x<660)&(y<285))|(y<70)); hm2=G(maximum_filter((G(hair.astype(np.float32),3)>0.35).astype(np.float32),11),6)*np.maximum(sm(395,310,x),sm(550,640,x)*0.8)*sm(40,250,y); beard=np.exp(-(((x-508)/60)**2+((y-265)/45)**2)**1.4); head=(1-sm(0.86,1.25,np.hypot((x-470)/165,(y-165)/170)))*sm(345,268,y-0.15*(x-470)*0); jaw=np.exp(-(((x-508)/62)**2+((y-262)/46)**2)**1.6)*sm(214,236,y)
maps('stranger',sh,[np.maximum(hm2,beard*0.12),x*0,G(face(x,y,(472,165),(82,110)),4)],[G(np.maximum(head,(hair&(y<330))*1.0).astype(np.float32),8),x*0,G(jaw,4)])
O=Image.new('RGBA',(1900,760),(70,95,125,255)); X=0
for n in('pruett','phat','stranger','shand'): i=Image.open(o+n+'.png'); k=min(1,740/i.height); i=i.resize((int(i.width*k),int(i.height*k))); O.alpha_composite(i,(X,5)); X+=i.width+10
for n in('pruett','stranger'):
    for s in('-map','-bone'): i=Image.open(o+n+s+'.png').convert('RGBA').resize((180,int(180*sh[0]/sh[1]) if n=='stranger' else 270)); O.alpha_composite(i,(X,5+(0 if n=='pruett' else 300)+0)); X+=185
    X-=370
O.convert('RGB').save(d+'v.png')
