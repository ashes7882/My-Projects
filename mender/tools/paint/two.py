import sys; ROOT = sys.argv[1].rstrip('/')
# Mr Pruett and the stranger: out of their grey backgrounds, split into parts, maps baked. Pictures of any size; worked at 1024x1536 and 1254x1254.
# map: red = hair, green = coat, blue = face. bone: red = head, green = arm, blue = jaw.
import os, numpy as np, cv2
from PIL import Image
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
hat=poly(sh,[(360,95),(388,80),(438,78),(452,48),(480,26),(522,14),(575,22),(606,55),(616,100),(610,135),(636,163),(642,196),(612,210),(584,176),(524,144),(452,124),(400,118),(366,108)],1.2); HT=A.copy(); HT[...,3]*=hat; save('phat',HT,(350,4,656,220))
B=A.copy(); under=(maximum_filter(hat,5)>0.03); dome=poly(sh,cv2.ellipse2Poly((498,142),(98,92),12,0,360,6),2.0); skin=np.array((0.80,0.46,0.33)); shade=(0.62+0.5*np.exp(-((x-450)**2+(y-95)**2)/(2*62**2)))[...,None]; ring=np.exp(-((np.hypot((x-498)/98,(y-142)/92)-0.93)/0.10)**2)*sm(490,560,x); bald=np.clip(skin*shade+ring[...,None]*np.array((0.1,0.16,0.5)),0,1); gone=under&(y<150+0.32*(x-400)); B[...,3]=np.where(gone,dome,B[...,3]); w=np.where(gone,1,0)[...,None]; w=G(w.astype(np.float32),(1.5,1.5,0)); B=np.dstack([B[...,:3]*(1-w)+bald*w,np.where(gone,dome,B[...,3])])
save('pruett',B); st=((H<42)|(H>345))&(Sa>0.45)&(Va>0.35)&(y>195)&(y<268)&(x>330)&(x<548); stm=G(maximum_filter(G(st.astype(np.float32),3)*(G(st.astype(np.float32),3)>0.4),7),5); tip=np.maximum(sm(400,345,x),sm(500,545,x)*0.5); coat=((H>330)|(H<14))&(Sa>0.4)&(A[...,3]>0.3); cw=G(coat.astype(np.float32),8)*np.maximum((x<360)*sm(720,1120,y),(x>740)*sm(760,1080,y))
head=sm(345,262,y)*(x>315)*(x<680); jaw=np.exp(-(((x-455)/88)**2+((y-312)/36)**2)**1.5)*sm(258,276,y); arm=sm(445,335,y)*sm(300,250,x); maps('pruett',sh,[stm*tip,G(cw,8),G(face(x,y,(440,190),(95,85)),4)],[G(head.astype(np.float32),9),G(arm,7),G(jaw,4)])
# ---------- the stranger ----------
A=load('stranger',(1254,1254),[(286,520),(330,520),(352,600),(350,690),(318,690),(296,620)]); sh=A.shape[:2]; y,x=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32); H,Sa,Va=hsv(A)
hand=poly(sh,[(756,392),(790,372),(835,366),(872,374),(928,352),(950,366),(942,392),(892,414),(908,462),(930,508),(910,532),(892,560),(850,560),(838,568),(790,572),(772,552),(796,512),(790,492),(768,488),(750,452)],1.4); sk=G((((H<34)|(H>345))&(Sa>0.22)&(Va>0.3)).astype(np.float32),2.2)>0.35; hm=hand*np.clip(G(np.maximum(sk,poly(sh,[(752,390),(800,372),(812,420),(800,490),(766,488),(748,452)],2)>0.5).astype(np.float32),1.6)*1.4,0,1); HD=A.copy(); HD[...,3]*=hm; save('shand',HD,(736,340,960,584))
B=fill(A,maximum_filter((hm>0.04).astype(np.float32),13),7); out_=(maximum_filter(hm,15)>0.03)&(y<448)&(x>862+0.35*(y-350)); B[...,3]=np.where(out_,0,B[...,3]); save('stranger',B)
hair=(Sa<0.42)&(Va>0.3)&(A[...,3]>0.2)&(y<330)&(((x<395)&(x>270))|((x>545)&(x<660)&(y<285))|(y<70)); hm2=G(maximum_filter((G(hair.astype(np.float32),3)>0.35).astype(np.float32),11),6)*np.maximum(sm(395,310,x),sm(550,640,x)*0.8)*sm(40,250,y); beard=np.exp(-(((x-508)/60)**2+((y-265)/45)**2)**1.4); head=(1-sm(0.86,1.25,np.hypot((x-470)/165,(y-165)/170)))*sm(345,268,y-0.15*(x-470)*0); jaw=np.exp(-(((x-508)/62)**2+((y-262)/46)**2)**1.6)*sm(214,236,y)
maps('stranger',sh,[np.maximum(hm2,beard*0.12),x*0,G(face(x,y,(472,165),(82,110)),4)],[G(np.maximum(head,(hair&(y<330))*1.0).astype(np.float32),8),x*0,G(jaw,4)])
O=Image.new('RGBA',(1900,760),(70,95,125,255)); X=0
for n in('pruett','phat','stranger','shand'): i=Image.open(o+n+'.png'); k=min(1,740/i.height); i=i.resize((int(i.width*k),int(i.height*k))); O.alpha_composite(i,(X,5)); X+=i.width+10
for n in('pruett','stranger'):
    for s in('-map','-bone'): i=Image.open(o+n+s+'.png').convert('RGBA').resize((180,int(180*sh[0]/sh[1]) if n=='stranger' else 270)); O.alpha_composite(i,(X,5+(0 if n=='pruett' else 300)+0)); X+=185
    X-=370
O.convert('RGB').save(d+'v.png')
