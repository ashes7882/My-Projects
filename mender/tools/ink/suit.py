import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
# The Lamplighter in ink: clothes, brass, wax and glass from 3D shapes, in flat tones with brush lines, hatching and painted fire. suit.py <lampa|lampb|lampc>
import sys, json, math, subprocess, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, label
S=W; name=sys.argv[1]; LAY=sys.argv[2] if len(sys.argv)>2 else ''; OUT=sys.argv[3] if len(sys.argv)>3 else ''; LIVE=bool(OUT); V='w' if name=='wick' else name[-1]; rs=np.random.default_rng(5); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); PAD=210 if not LIVE else 60
P={}
def load(p):
    P={}
    for q in OpenEXR.File(p).parts:
        for k,c in q.channels.items(): P[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
    return P
P=load(S+'b3d/lines/%s.exr'%name)
J=json.load(open(S+'b3d/lines/%s.exr.json'%name)); MT=json.load(open(S+'b3d/lines/%s.exr.cub.json'%name)); al=P['Combined'][...,3]; ys,xs=np.nonzero(al>0.1); hh,ww=al.shape; y0,y1,x0,x1=max(0,ys.min()-PAD),min(hh,ys.max()+70),max(0,xs.min()-PAD),min(ww,xs.max()+PAD); P={k:v[y0:y1,x0:x1] for k,v in P.items()}; P0=P
if LAY: P={k:v[y0:y1,x0:x1] for k,v in load(S+'b3d/lines/%s%s.exr'%(name,LAY)).items()}
N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; M=np.round(P['Material Index.X']).astype(int); O=np.round(P['Object Index.X']).astype(int); solid=P['Combined'][...,3]>0.5; H,W=Z.shape; mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; is_=lambda m:(M==mats[m]) if m in mats else np.zeros((H,W),bool); lampm=is_([k for k in mats if k.startswith('em')][0]) if any(k.startswith('em') for k in mats) else np.zeros((H,W),bool)
oname={int(k):v.split('.')[0] for k,v in J['objs'].items()}; obj=lambda n:np.isin(O,[k for k,v in oname.items() if v==n])
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_); X0=np.stack([P0['Position.'+c] for c in 'XYZ'],-1)*100; yy,xx=np.nonzero(P0['Combined'][...,3]>0.5); pk=rs.choice(len(yy),4000); A_=[]; b_=[]
for i in pk: q=X0[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+=[[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+=[u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
px=np.linalg.norm(pr(R*20+np.array((0,0,100)))-pr(np.array((0,0,100.))))/20; INK=np.array((9,6,16))/255.
PALS={'a':dict(coat=((15,17,36),(36,44,84),(74,90,150)),lin=((72,10,22),(134,22,36),(196,52,50)),vest=((66,30,14),(140,66,24),(206,120,46)),trs=((18,18,32),(42,44,72),(82,88,132)),blk=((10,9,16),(26,25,40),(74,78,116)),wht=((120,112,140),(206,196,200),(255,248,236)),glove=((120,112,140),(210,202,206),(255,250,240))),
 'b':dict(coat=((150,128,156),(240,228,216),(255,253,244)),lin=((20,14,44),(40,30,88),(70,56,142)),vest=((26,18,34),(52,38,66),(92,72,112)),trs=((128,110,140),(218,204,202),(252,244,232)),blk=((18,12,24),(40,28,48),(88,70,104)),wht=((130,114,140),(222,210,206),(255,250,238)),glove=((26,18,34),(56,42,70),(104,84,124))),
 'c':dict(coat=((44,12,52),(94,28,98),(152,58,144)),lin=((44,12,52),(94,28,98),(152,58,144)),vest=((60,20,20),(120,44,30),(180,90,50)),trs=((20,16,30),(40,34,58),(70,64,100)),blk=((12,8,14),(28,20,30),(64,54,74)),wht=((150,130,140),(226,214,206),(255,250,240)),glove=((150,130,140),(226,214,206),(255,250,240))),
 'l':dict(blk=((14,18,32),(38,48,76),(90,110,156)),coat=((38,12,24),(86,30,46),(142,60,74)),glove=((58,32,20),(120,74,42),(188,128,78)),wht=((140,118,92),(216,196,158),(248,236,206)),lin=((3,3,9),(6,7,16),(14,16,32))),
 'w':dict(blk=((12,16,36),(30,42,82),(72,98,160)),wht=((96,112,150),(186,204,228),(244,250,255)))}[V]
PALS.update(mask=((176,96,20),(240,176,52),(255,236,150)),ruby=((90,8,20),(190,24,40),(255,120,110)),gld=((96,48,14),(206,130,32),(255,222,120)),glass=((40,22,14),(96,52,18),(180,110,40)),pale=((150,134,160),(226,216,220),(255,252,244)),wax=((168,104,58),(234,192,128),(255,240,196)))
if V=='w': PALS['gld']=((26,34,62),(88,112,158),(206,228,252))
key=-0.55*R+0.70*U_+0.50*d; key/=np.linalg.norm(key); sh=N@key; sh=sh+0.05*G(rs.normal(size=(H,W)).astype(np.float32),(16,5))*28; edge=1-np.clip(N@d,0,1); left=-(N@R); up=N@U_
C=np.zeros((H,W,3),np.float32); a=solid.astype(np.float32); T1,T2={'gld':(0.10,0.80),'wax':(0.22,0.70)},0
for m,pal in PALS.items():
    k=is_(m)
    if not k.any(): continue
    lo,hi={'gld':(0.16,0.78),'wax':(0.18,0.62),'mask':(-0.05,0.62),'ruby':(0.2,0.7),'blk':(0.45,0.90),'wht':(0.20,0.55),'glove':(0.20,0.58),'pale':(0.15,0.5),'lin':(0.45,0.92),'coat':(0.38,0.86),'trs':(0.40,0.86),'vest':(0.40,0.86)}.get(m,(0.3,0.8)); t=np.where((sh>hi)[...,None],pal[2],np.where((sh>lo)[...,None],pal[1],pal[0])); C=np.where(k[...,None],np.array(t,np.float32)/255,C)
from scipy.ndimage import distance_transform_edt as edt; rim=solid&~is_('glass')&~lampm&(edt(solid)<2.6*px); g=rim&(edge>0.62)&(left>0.45); C=np.where(g[...,None],np.where((edge>0.78)[...,None],(1.0,0.72,0.26),(0.86,0.46,0.14)) if V!='b' else (1.0,0.84,0.46),C); b=rim&(edge>0.66)&(left<-0.45); C=np.where(b[...,None],(0.46,0.62,1.0),C)
Y,XX=np.mgrid[0:H,0:W].astype(np.float32)
def over(col,m): global C,a; m=np.clip(m,0,1)[...,None]; C=C*(1-m)+np.asarray(col)*m; a=np.maximum(a,m[...,0])
Q=np.linspace(0,1,9)[:,None]; qd=lambda a,b,c:(1-Q)**2*a+2*Q*(1-Q)*b+Q*Q*c; fx=lambda p:np.round(np.asarray(p)*16).astype(np.int32)
def poly2(P2): b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(P2)],255,cv2.LINE_AA,4); return b.astype(np.float32)/255
def stroke(P2,w,col,taper=True):
    P2=np.asarray(P2,float); t=np.linspace(0,1,len(P2)); u=np.linspace(0,1,40); Pq=np.c_[np.interp(u,t,P2[:,0]),np.interp(u,t,P2[:,1])]; g=np.gradient(Pq,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; w2=(w/2*(np.sin(np.clip(u*0.9+0.1,0,1)*math.pi)**0.6 if taper else np.ones(40)))[:,None]; over(np.asarray(col),poly2(np.r_[Pq+m*w2,(Pq-m*w2)[::-1]]))
# hatching, where the light turns into shadow
hat=np.zeros((H,W),np.uint8); cl=is_('coat')|is_('trs')|is_('vest')|(is_('blk') if V=='l' else is_('trs')); lo_=np.where(is_('wax')|is_('pale'),0.17,0.40); band=cl&(sh<lo_+0.03)&(sh>lo_-0.16); by,bx=np.nonzero(band)
for i in rs.choice(len(by),min(len(by),int(len(by)/(px*px*(7.5 if V!='b' else 13))))):
    x,y=bx[i],by[i]; n_=N[y,x]; t=np.array((-0.15,0,-1.0)); t=t-n_*(t@n_); v=np.array((t@R,-(t@U_)))+rs.normal(size=2)*0.05; l=rs.uniform(4.0,9.5)*px; v=v/max(np.hypot(*v),1e-3)*l; m=np.array((-v[1],v[0]))/l; w=px*rs.uniform(0.13,0.26); e=(x+v[0],y+v[1]); ix,iy=int(e[0]),int(e[1])
    if not(0<=ix<W and 0<=iy<H) or O[iy,ix]!=O[y,x]: continue
    s_=np.array((x,y),float); cv2.fillPoly(hat,[fx(np.r_[qd(s_,s_+v*0.4+m*w*1.6,np.array(e)),qd(np.array(e),s_+v*0.4-m*w*1.6,s_)])],255,cv2.LINE_AA,4)
over(INK,hat/255.*0.88)
# lines from the shapes
step=lambda q:np.maximum(np.abs(q-np.roll(q,-1,1)),np.abs(q-np.roll(q,-1,0))); zz=np.where(solid,Z,Z[solid].max()+2); jump=np.maximum(np.abs(2*zz-np.roll(zz,-1,1)-np.roll(zz,1,1)),np.abs(2*zz-np.roll(zz,-1,0)-np.roll(zz,1,0))); nd=1-np.minimum((N*np.roll(N,-1,1)).sum(-1),(N*np.roll(N,-1,0)).sum(-1)); wob=(G(rs.normal(size=(H,W)).astype(np.float32),14)*14*1.6+1).clip(0.35,1.5)
heavy=(jump>0.035)|(step(M)>0.5); light=(step(O)>0.5)|(nd>0.22)
def fat(m,r): return G(maximum_filter(m.astype(np.float32),2*r+1),0.75)
light=light&~is_('glass'); L1=fat(heavy&solid,2 if px>8 else 1); L2=fat(light&solid,1)*0.9*np.clip(wob,0,1); over(INK,np.maximum(L1,L2)*solid)
# embroidery and fur spots, laid on the cloth itself
def motif(p,n,r_,kind,col): 
    t1=np.cross(n,(0,0,1.)); t1/=np.linalg.norm(t1); t2=np.cross(t1,n); at=lambda a_,b_:p+n*0.2+t1*a_*r_+t2*b_*r_
    if kind=='sun':
        th=np.linspace(0,2*math.pi,30); stroke(pr([at(0.42*math.cos(q),0.42*math.sin(q)) for q in th]),px*0.42,col,False)
        for i in range(8): q=i*math.pi/4; stroke(pr([at(0.6*math.cos(q),0.6*math.sin(q)),at((1.0 if i%2 else 0.84)*math.cos(q),(1.0 if i%2 else 0.84)*math.sin(q))]),px*0.45,col)
    elif kind=='flame': stroke(pr([at(-0.1,-0.8),at(-0.55,-0.1),at(-0.05,0.35),at(0.05,1.0)]),px*0.5,col); stroke(pr([at(0.0,-0.8),at(0.55,-0.2),at(0.2,0.3)]),px*0.45,col)
    else: stroke(pr([at(0,0.7),at(0.1,0),at(-0.05,-0.8)]),px*r_*0.42,col)
def scatter(m,gap,zr,kind,r_,col,tries=5000,jz=None):
    got=[]; qy,qx=np.nonzero(m&(edge<0.62)); 
    if not len(qy): return
    for i in rs.choice(len(qy),min(tries,len(qy)),replace=False):
        p,n=X[qy[i],qx[i]],N[qy[i],qx[i]]
        if not(zr[0]<p[2]<zr[1]) or any(np.linalg.norm(p-g_)<gap for g_ in got) or abs(n[2])>0.8: continue
        got.append(p); motif(p,n,r_,kind,np.asarray(col))
trim=(0.86,0.58,0.16) if V!='b' else (0.80,0.52,0.14)
if V=='a': scatter(is_('coat'),11.5,(31.5,34.5),'sun',4.2,trim); scatter(is_('coat')&obj('coat'),9.5,(44,46.5),'flame',2.6,trim)
if V=='b': scatter(is_('coat')&obj('clk'),12.0,(16,19.5),'sun',4.6,trim); scatter(is_('coat')&obj('clk'),10.5,(30,32.5),'flame',2.8,trim); scatter(is_('coat')&obj('coat'),11.5,(32,35),'sun',3.8,trim)
if V=='c': scatter(is_('coat')&obj('robe'),15.0,(15,19),'sun',5.6,(0.95,0.70,0.24)); scatter(is_('coat')&obj('robe'),13.0,(32,35.5),'flame',3.4,(0.95,0.70,0.24)); scatter(is_('coat')&(obj('robe')|obj('arms')),23.0,(48,112),'sun',2.6,(0.80,0.50,0.30)); scatter(is_('pale'),7.2,(0,140),'spot',1.9,INK,9000)
sil=solid&(maximum_filter((~solid).astype(np.uint8),3)>0); over(INK,fat(sil,2))
def flame(p,h,w,lean=0.0,seed=0): # a painted flame: ink, orange, yellow, white
    x,y=p; r_=np.random.default_rng(seed); sw=r_.uniform(-0.25,0.25)+lean
    def shape(k,dy=0): L=[(-0.10,0),(-0.62,0.14),(-0.92,0.36),(-0.66,0.62),(-0.42,0.70),(-0.34,0.92),(0.02+sw,1.22),(0.20,0.88),(0.52,0.74),(0.74,0.50),(0.88,0.30),(0.56,0.10),(0.10,0)]; Pq=np.array(L)*np.array((w*k,h*k)); from_=np.c_[x+Pq[:,0],y-dy-Pq[:,1]]; from scipy.interpolate import splprep,splev; tck,_=splprep(np.r_[from_,from_[:1]].T,s=0,per=True); return np.array(splev(np.linspace(0,1,90),tck)).T
    over(INK,G(maximum_filter(poly2(shape(1.0)),max(3,int(px*0.7)|1)),0.8)); over((0.95,0.42,0.08),poly2(shape(1.0))); over((1.0,0.74,0.20),poly2(shape(0.74,h*0.05))); over((1.0,0.97,0.78),poly2(shape(0.42,h*0.09)))
halo=np.zeros((H,W,3),np.float32); lite=np.zeros((H,W,3),np.float32)
def glow(p,r,k=1.0,c=(1,0.58,0.16)): global halo,lite; q=np.hypot(XX-p[0],Y-p[1])/px; halo+=np.exp(-(q/r)**2)[...,None]*np.array(c)*k*0.75; lite+=np.exp(-(q/(r*0.8))**2)[...,None]*np.array((0.46,0.22,0.05) if c[0]>c[2] else (0.05,0.16,0.42))*k
if V=='l' and obj('bell').any(): # two pale eyes behind the bars, and the bills nailed to him
    over((0.34,0.58,1.0),G(lampm.astype(np.float32),0.7)); 
    for e in MT['eyes']: c=pr(e); over((0.93,0.98,1.0),np.clip((px*1.7-np.hypot(XX-c[0],(Y-c[1])*1.15))/1.5,0,1)*lampm); glow(c,9,0.5,(0.35,0.6,1.0))
    for nt in MT['notes']:
        for k_,ln_ in enumerate(nt): stroke(pr(ln_),px*(0.9 if k_==0 else 0.5),INK,False)
if LIVE and V in 'aw': gm=is_('glass')&(obj('hdglass')|obj('wglass')); C[gm]=0; a=a*(1-G(maximum_filter(gm.astype(np.float32),1),0.5)*(gm))
if V=='a' and not LIVE: # a face made of fire, behind glass
    F=MT['face']; o=np.array(F['o']); ez=(np.array(F['z'])-o); c3=o+ez*15.2; c=pr(c3); upv=pr(c3+ez*5)-pr(c3-ez*5); upv/=np.linalg.norm(upv); rt=np.array((-upv[1],upv[0])); gm=is_('glass')&obj('hdglass'); u=((XX-c[0])*rt[0]+(Y-c[1])*rt[1])/px; v=((XX-c[0])*upv[0]+(Y-c[1])*upv[1])/px; gr=np.clip((v+13)/28,0,1)[...,None]; ms=G(gm.astype(np.float32),0.7); bg_=np.array((0.62,0.20,0.05))*(1-gr)+np.array((0.16,0.05,0.09))*gr; over(bg_,ms)
    pt=lambda q:np.array([c+rt*(a_-1.0)*px*1.16+upv*(b_+0.6)*px*1.22 for a_,b_ in q]); from scipy.interpolate import splprep,splev
    def blob(L): tck,_=splprep(np.r_[np.array(L,float),np.array(L[:1],float)].T,s=0,per=True); return pt(np.array(splev(np.linspace(0,1,160),tck)).T)
    fl=[(0.5,-12.2),(-6.0,-11.2),(-9.6,-6),(-10.2,0.5),(-8.6,5),(-8.8,9.2),(-5.4,6.8),(-3.8,10.4),(-2.6,14.8),(0.6,11.2),(2.4,8.2),(4.6,12.6),(6.4,7.2),(9.0,8.4),(9.4,3),(10.4,-1),(9.6,-7),(6.6,-11.2)]; f1=poly2(blob(fl))*ms; over((0.96,0.45,0.08),f1); over((1.0,0.70,0.18),poly2(blob([(a_*0.80,b_*0.80-1.4) for a_,b_ in fl]))*ms); over((1.0,0.90,0.52),poly2(blob([(a_*0.52+0.4,b_*0.46-5.6) for a_,b_ in fl]))*ms*0.9)
    for s in (-1,1): # eyes, narrow and amused
        cx=1.0+s*4.5; E=[(cx-s*2.9,-0.1),(cx-s*0.6,1.2),(cx+s*2.6,3.4),(cx+s*3.3,2.0),(cx+s*1.4,-0.5),(cx-s*1.2,-1.0)]; over(INK,poly2(pt(E))*ms); over((1.0,0.98,0.80),poly2(blob([(cx+s*0.55+0.75*math.cos(t),0.75+1.0*math.sin(t)) for t in np.linspace(0,2*math.pi,9)[:-1]]))*ms); stroke(pt([(cx-s*3.4,2.0),(cx-s*0.3,3.3),(cx+s*3.4,6.0)]),px*0.75,INK)
    up_=[(x_,-4.6+0.055*(x_-1)**2+(0.16*abs(x_-1)**1.2 if 0 else 0)) for x_ in np.linspace(-5.8,7.8,15)]; lo=[(x_,-4.6+0.055*(x_-1)**2-3.9*(1-((x_-1)/6.8)**2)**0.8) for x_ in np.linspace(7.8,-5.8,15)]; mo=poly2(pt(up_+lo))*ms; over(INK,mo)
    for i in range(7): x_=-4.0+i*1.72; yu=-4.6+0.055*(x_-1)**2; over((1.0,0.93,0.60),poly2(pt([(x_-0.72,yu-0.25),(x_+0.72,yu-0.25),(x_+0.05,yu-1.9)]))*ms)
    for i in range(6): x_=-3.1+i*1.72; yl=-4.6+0.055*(x_-1)**2-3.9*max(0,1-((x_-1)/6.8)**2)**0.8; over((1.0,0.93,0.60),poly2(pt([(x_-0.66,yl+0.3),(x_+0.66,yl+0.3),(x_,yl+1.5)]))*ms)
    over((1,1,1),poly2(pt([(-9.6,10.5),(-7.2,12.5),(-9.6,-5),(-10.6,-5)]))*ms*0.30); over((1,1,1),poly2(pt([(9.8,11.5),(10.8,11),(9.6,1),(9.0,2)]))*ms*0.25); keep=obj('t')&is_('gld'); glow(c,24,0.95); glow(c,60,0.28)
    sp=pr(MT['smoke'])
if V in 'bc':
    ew=MT['eyew']
    for i,e in enumerate(MT['eyes']):
        c=pr(e); s=-1 if i==0 else 1; f_=1.0 if (i==0)==(V=='b') else 0.86; w_=ew*px*f_
        if V=='b': E=[(-1.05,0.10),(-0.45,0.62),(0.35,0.60),(1.05,-0.05),(0.3,-0.30),(-0.5,-0.26)]; P2=[c+np.array((x_*w_,-y_*w_*0.85)) for x_,y_ in E]; over(INK,maximum_filter(poly2(P2),5)); q=np.hypot(XX-c[0]-0.05*w_,Y-c[1]+0.12*w_); over((1.0,0.62,0.12),np.clip((w_*0.36-q)/1.2,0,1)); over((1,0.98,0.85),np.clip((w_*0.16-q)/1.2,0,1)); glow(c,5,0.5)
        else: m=lampm&(np.hypot(XX-c[0],Y-c[1])<w_*1.6); over((1.0,0.72,0.16),G(m.astype(np.float32),0.7)); over((1.0,0.94,0.62),G(m.astype(np.float32),0.7)*np.clip((w_*0.52-np.hypot(XX-c[0],Y-c[1]-0.12*w_))/2,0,1)); over(INK,np.clip((w_*0.20-np.hypot(XX-c[0]-0.18*w_,(Y-c[1])*0.62))/1.2,0,1)); lid=[c+np.array((x_*w_,y_*w_)) for x_,y_ in ((-1.5*1,-0.62-0.34*s*-1),(0,-0.62),(1.5,-0.62-0.34*s))]; over(np.array(PALS['wax'][1])/255,poly2(lid+[c+np.array((1.5*w_,-1.7*w_)),c+np.array((-1.5*w_,-1.7*w_))])*G(m.astype(np.float32),0.7)); stroke(lid,px*0.9,INK); glow(c,9,0.55)
    sl=pr(MT['smile']); stroke(sl,px*(0.85 if V=='b' else 1.2),INK); [stroke([sl[k]+np.array((0,-px*0.9)),sl[k]+np.array((px*0.35*(1 if k else -1),px*0.7))],px*0.55,INK) for k in (0,-1)]
    if V=='b': lw=[p+np.array((0,px*2.1*(1-((i-8)/8.)**2)**0.7)) for i,p in enumerate(sl)]; over(INK,poly2(np.r_[sl,np.array(lw)[::-1]])); over((1.0,0.97,0.86),poly2(np.r_[sl[2:-2]+np.array((0,px*0.35)),(np.array(lw)[2:-2]-np.array((0,px*0.5)))[::-1]])); [stroke([sl[k]+np.array((0,px*0.2)),np.array(lw)[k]-np.array((0,px*0.2))],px*0.28,INK,False) for k in range(4,14,2)]
if V=='b':
    vis=lampm; over((1.0,0.70,0.20),G(vis.astype(np.float32),0.7)); 
    for p in MT['lamps']:
        c=pr(p); ix,iy=int(c[0]),int(c[1])
        if 0<=ix<W and 0<=iy<H and lampm[iy,ix]: over((1.0,0.97,0.80),np.clip((px*1.35-np.hypot(XX-c[0],(Y-c[1])*0.8))/1.5,0,1)*vis); glow(c,7,0.42)
if V=='c': gm=lampm&(Y<pr((0,0,160))[1]+px*6)&(Y>0); jw=gm&obj('Sphere')
for i,(p,h_,w_) in enumerate([] if LIVE else MT.get('flames',[])):
    c=pr(p); iy,ix=int(np.clip(c[1],0,H-1)),int(np.clip(c[0],0,W-1)); dep=float(np.linalg.norm(0)); 
    q=np.array(p); behind=(i>0 or V=='c') and solid[iy,ix] and (X[iy,ix]-q)@d>4.0
    if behind: continue
    flame(c,h_*px*0.82,w_*px*0.62*1.15,0.08,i); glow(c-np.array((0,h_*px*0.4)),max(7,h_*1.25),0.62 if h_>10 else 0.36)
if 'vial' in MT and (is_('glass')&obj('vial')).any(): # bottled daylight
    a_,b2=pr(MT['vial'][0]),pr(MT['vial'][1]); vm=G((is_('glass')&obj('vial')).astype(np.float32),0.7); t=np.clip((Y-b2[1])/(a_[1]-b2[1]),0,1)[...,None]; over(np.array((1.0,0.93,0.62))*(1-t)+np.array((1.0,0.72,0.18))*t,vm); c=(a_+b2)/2; over((1,1,0.95),np.clip((px*2.3-np.hypot(XX-c[0],(Y-c[1]-px)*0.7))/3,0,1)*vm); over((1,1,1),np.clip((px*0.45-np.abs(XX-c[0]+px*2.4))/1.5,0,1)*vm*(Y>c[1]-3*px)); glow(c,17,0.9,(1,0.78,0.30))
    for i in range(10): an=2*math.pi*i/10; q0,q1=c+np.array((math.cos(an),math.sin(an)))*px*7.0,c+np.array((math.cos(an),math.sin(an)))*px*(11.5 if i%2 else 9.4); LIVE or over((0,0,0),X[...,0]*0); m_=(0 if LIVE else 1)*poly2([q0+np.array((-math.sin(an),math.cos(an)))*px*0.42,q1,q0-np.array((-math.sin(an),math.cos(an)))*px*0.42]); over((1.0,0.86,0.42),m_*(1-solid))
if 'spark' in MT: # a stolen spark
    c=pr(MT['spark']); glow(c,16,0.9,(1,0.78,0.30)); q=np.hypot(XX-c[0],Y-c[1])/px
    for i in range(10): an=2*math.pi*i/10; v=np.array((math.cos(an),math.sin(an))); n_=np.array((-v[1],v[0])); m_=poly2([c+v*px*4.6+n_*px*0.7,c+v*px*(9.6 if i%2 else 7.4),c+v*px*4.6-n_*px*0.7]); over(INK,maximum_filter(m_,3)*0.0); over((1.0,0.84,0.36),m_)
    over(INK,np.clip((4.7-q)*px/1.2,0,1)); over((1.0,0.72,0.18),np.clip((4.1-q)*px/1.2,0,1)); over((1.0,0.97,0.78),np.clip((2.7-q)*px/1.2,0,1))
if 'smoke' in MT and V!='b' and not LIVE: # a curl of smoke
    c=pr(MT['smoke']); t=np.linspace(0,1,40); s_=1 if V=='a' else 0.8; P2=np.c_[c[0]+np.sin(t*7.5)*px*(1.0+4.2*t)*s_,c[1]-t*px*17*s_]; stroke(P2,px*2.5,INK); stroke(P2,px*1.5,(0.46,0.44,0.62))
lite=np.minimum(lite,0.55); C=1-(1-C)*(1-np.clip(lite,0,0.8)*(1-0.6*(C.mean(-1,keepdims=True)>0.8))); a=np.clip(a,0,1)
# the line-art enlarger cleans the pen lines
gr=0.80; F=C*a[...,None]+gr*(1-a[...,None]); t1,t2=S+'nim/anime/%s-1.png'%(name+LAY),S+'nim/anime/%s-2.png'%(name+LAY); Image.fromarray((F.clip(0,1)*255).astype(np.uint8)).resize((W//2,H//2),Image.LANCZOS).save(t1); subprocess.run([S+'nim/up/bin/python',S+'nim/enlarge.py',t1,t2],check=True,stdout=subprocess.DEVNULL); B=np.asarray(Image.open(t2).resize((W,H),Image.LANCZOS),np.float32)/255; F=np.clip((B-gr*(1-a[...,None]))/np.maximum(a[...,None],0.25),0,1); F=np.where((a>0.98)[...,None],B,F)
if LIVE:
    Image.fromarray((np.dstack([F,a]).clip(0,1)*255).astype(np.uint8)).save(S+'nim/anime/rig/%s.png'%OUT); from scipy.ndimage import distance_transform_edt as edt2; idx=edt2(~solid,return_distances=False,return_indices=True); z_=X[...,2]; z0=np.zeros((H,W),np.float32); y_=X[...,1]; coat=z0.copy(); limb=z0.copy(); L=lambda p:[round(float(v),1) for v in pr(p)]
    if V=='a':
        p0,p1=np.array(MT['pole'][0]),np.array(MT['pole'][1]); u=p1-p0; u/=np.linalg.norm(u); w_=X-p0; dist=np.linalg.norm(w_-(w_@u)[...,None]*u,axis=-1); tail=(is_('coat')|is_('lin')|(is_('gld')&(dist>4.5)))&(z_<96); coat=np.where(tail,sm(96,22,z_),0); limb=np.where((z_>92)&(y_>19),sm(20,30,y_),0)
    elif V=='l': limb=np.zeros_like(y_) # his arm and key are pictures of their own
    else:
        p0,p1=np.array(MT['wand'][0]),np.array(MT['wand'][1]); u=p1-p0; u/=np.linalg.norm(u); w_=X-p0; dist=np.linalg.norm(w_-(w_@u)[...,None]*u,axis=-1); limb=np.where((y_<-19)|((dist<8)&(z_>40)&(y_<-12))|(dist<2.6),1.0,0); limb=np.maximum(limb,np.where((y_<-11.5)&(z_>21)&(z_<34),sm(-12,-20,y_),0))
    f_=lambda q,b:Image.fromarray((np.clip(G(q[idx[0],idx[1]].astype(np.float32),b),0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR); Image.merge('RGB',[f_(z0,1),f_(coat,7),f_(z0,1)]).save(S+'nim/anime/rig/%s-map.png'%OUT); Image.merge('RGB',[f_(z0,1),f_(limb,5),f_(z0,1)]).save(S+'nim/anime/rig/%s-bone.png'%OUT)
    info=dict(w=W,h=H,px=round(float(px),2),neck=L(MT['neck']),arm=L(MT['arm']),pane=[L(p) for p in MT['pane']],face=L(np.array(MT['face']['o'])+(np.array(MT['face']['z'])-np.array(MT['face']['o']))*15),up=L(np.array(MT['face']['o'])+(np.array(MT['face']['z'])-np.array(MT['face']['o']))*25),foot=L((0,0,0)))
    if 'eyes' in MT: info['eyes']=[L(e) for e in MT['eyes']]
    if V=='a': info.update(flame=L(MT['flames'][0][0]),vial=L((np.array(MT['vial'][0])+np.array(MT['vial'][1]))/2),smoke=L(MT['smoke']))
    json.dump(info,open(S+'nim/anime/rig/%s.json'%OUT,'w')); print(OUT,info); sys.exit()
Image.fromarray((np.dstack([F,a]).clip(0,1)*255).astype(np.uint8)).save(S+'nim/anime/%s.png'%name); ef=np.minimum.reduce([XX,W-1-XX,Y,H-1-Y])/(PAD*0.9); hm=np.clip(halo.max(-1),0,1)*sm(0,1,ef); Image.fromarray((np.dstack([halo/np.maximum(hm,1e-3)[...,None],hm*0.75]).clip(0,1)*255).astype(np.uint8)).save(S+'nim/anime/%s-glow.png'%name); json.dump(dict(w=W,h=H,px=float(px),foot=float(pr((0,0,0))[1]),cx=float(pr((0,0,60))[0])),open(S+'nim/anime/%s.json'%name,'w')); print(name,(W,H),'px/cm',round(px,2))
