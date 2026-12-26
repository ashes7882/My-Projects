import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
# Shadow beasts in ink: 3D shapes give the form, the fur is drawn as layered brush tufts. beasts.py fib|whopper
import sys, json, math, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, binary_erosion, binary_dilation, distance_transform_edt
from scipy.optimize import minimize
S=W+''; n=sys.argv[1]; who={'fib':'fibfox','whopper':'whopbeast'}[n]; FOX=n=='fib'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); rs=np.random.default_rng(3)
f=OpenEXR.File(S+'b3d/lines/%s.exr'%who); P={}
for p in f.parts:
    for k,c in p.channels.items(): P[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
J=json.load(open(S+'b3d/lines/%s.exr.json'%who)); mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; objs={v:int(k) for k,v in J['objs'].items()}
N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; M=np.round(P['Material Index.X']).astype(int); O=np.round(P['Object Index.X']).astype(int); al=P['Combined'][...,3]
H,W=Z.shape; solid=al>0.5; skb=M==mats['skb']; eye=np.isin(M,[v for k,v in mats.items() if k.startswith('em') and k!='em']); maw=M==mats['em']; void=M==mats['void']; fang=M==mats['fang']; horn=(M==mats['horn']) if 'horn' in mats else np.zeros_like(solid); nose=M==mats['nose']
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_/=np.linalg.norm(U_); U_*=np.sign(U_[2])
ys,xs=np.nonzero(skb); px=np.linalg.lstsq(np.c_[X[ys,xs]@R,np.ones(len(xs))],xs,rcond=None)[0][0]; print('pixels per cm',round(px,2))
key=-0.62*R+0.70*U_+0.42*d; key/=np.linalg.norm(key); Ns=np.stack([G(N[...,i]*skb,3)/np.maximum(G(skb.astype(np.float32),3),1e-3) for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3)
kl=Ns@key; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R); up=Ns@U_
INK=(9,6,16); T0,T1,T2=(16,12,31),(37,28,70),(74,56,132); GOLD=(255,166,46); GOLD2=(196,92,26); BLUE=(120,150,255)
def tone(y,x): # flat tones, as an animator would pick them
    e,l,u,k=edge[y,x],left[y,x],up[y,x],kl[y,x]+rs.normal()*0.07
    if e>0.64 and l>0.42: return GOLD if e>0.76 else GOLD2
    if e>0.72 and l<-0.42: return BLUE
    return T2 if k>0.86 else T1 if k>0.47 else T0
if FOX:
    tailP=np.array(((-17,0,14),(-27,-2,14),(-36,-4,22),(-39,-5,35),(-33,-4,47),(-25,-3,53)),float); td=np.gradient(tailP,axis=0); td/=np.linalg.norm(td,axis=1,keepdims=True)
    def flow(p,o):
        if o==objs['tl']: i=np.argmin(np.linalg.norm(tailP-p,axis=1)); return td[i]*1.0
        if o in(objs['ear'],objs['ear.001']): return np.array((-0.35,0.15*np.sign(p[1]),1.0))
        return np.array((-1.0+0.25*math.sin(p[2]*0.5),0.35*math.sin(p[0]*0.4+p[2]*0.3),-0.42))
    def LEN(p,o):
        if o==objs['tl']: return 9.0
        if o in(objs['ear'],objs['ear.001']): return 2.4+2.2*(p[2]>47)
        face=np.clip((p[0]-15)/7,0,1)*(p[2]>23); chest=math.exp(-((p[0]-10)/6)**2-((p[2]-22)/8)**2); return max(1.0,(4.6*(1-face)+1.5*face+3.4*chest-2.6*(p[2]<7)*(1-face)))
    step=12
else:
    flow=lambda p,o:np.array((-0.8+0.4*math.sin(p[2]*0.13+p[1]*0.08),0.5*math.sin(p[0]*0.12+p[2]*0.1)+0.012*p[1],-0.95+0.3*math.cos(p[0]*0.1)))
    def LEN(p,o): face=np.clip((p[0]-40)/14,0,1)*(p[2]>52)*(abs(p[1])<24); return max(3.0,14.5*(1-face)+4.0*face+8*math.exp(-((p[0]+5)/26)**2)*(p[2]>96)-7*(p[2]<22))
    step=13
near=np.where(solid,Z,1e6); T=[]
for gy in range(0,H,step):
    for gx in range(0,W,step):
        x,y=int(gx+rs.uniform(0,step)),int(gy+rs.uniform(0,step))
        if x>=W or y>=H or not skb[y,x]: continue
        p,nn=X[y,x],Ns[y,x]; o=O[y,x]; t=flow(p,o); t=t/np.linalg.norm(t); t=t-nn*(t@nn)+nn*0.45; L=LEN(p,o)*px*rs.uniform(0.75,1.25); v=np.array((t@R,-(t@U_)))*L
        l=np.hypot(*v)
        if l<5: continue
        tx,ty=int(x+v[0]),int(y+v[1])
        q=[(int(x+v[0]*s),int(y+v[1]*s)) for s in(0.35,0.7,1.0)]; dz=0.05 if FOX else 0.16
        if any(0<=b<H and 0<=a<W and (near[b,a]<near[y,x]-dz or (not skb[b,a] and solid[b,a] and near[b,a]<near[y,x]+dz*3)) for a,b in q): v*=0.30; l*=0.30
        T.append((float(p@(t/np.linalg.norm(t))) if o!=(objs.get('tl',-9)) else 1000+float(np.argmin(np.linalg.norm(tailP-p,axis=1))*10+p@t*0.1),-near[y,x],x,y,v,l,tone(y,x),nn))
# far things first, then downstream tufts first, so that each row covers the roots of the next
zq=np.array([t[1] for t in T]); zb=np.round((zq-zq.min())/(0.12 if FOX else 0.5)); T=[T[i] for i in np.lexsort((-np.array([t[0] for t in T]),zb))]
base=np.zeros((H,W,4),np.uint8); lv=np.where((kl>0.86)[...,None],T2,np.where((kl>0.47)[...,None],T1,T0)); base[...,:3]=lv; base[...,3]=(skb*255); base[~skb]=0; base=np.ascontiguousarray(base); Q=np.linspace(0,1,9)[:,None]; qd=lambda a,b,c:(1-Q)**2*a+2*Q*(1-Q)*b+Q*Q*c; fx=lambda p:np.round(p*16).astype(np.int32)
def tuft(x,y,v,l,col,w=0.17,bend=None,ink=False):
    a=np.array((x,y),float); u=v/l; m=np.array((-u[1],u[0])); b=rs.uniform(-0.22,0.22) if bend is None else bend; w_=l*w; e=a+v+m*b*l*0.6; h=a+v*0.45+m*b*l*-0.1; s=a-u*l*0.12
    cv2.fillPoly(base,[fx(np.r_[qd(s+m*w_*0.7,h+m*w_*1.25,e),qd(e,h-m*w_*1.1,s-m*w_*0.7)])],(*col,255),cv2.LINE_AA,4)
    if ink: k_=max(1.0,min(2.1,l*0.026)); A_=qd(s+(e-s)*0.15-m*w_*0.9,h-m*w_*1.15,e); t_=np.sin(np.linspace(0.15,1,9)*math.pi)[:,None]*k_; cv2.fillPoly(base,[fx(np.r_[A_+m*t_,(A_-m*t_)[::-1]])],(*INK,255),cv2.LINE_AA,4)
for _,_,x,y,v,l,col,nn in T: tuft(x,y,v,l,col,ink=rs.random()<(0.34 if col in(T1,T2) else 0.2))
A=base.astype(np.float32)/255; a=A[...,3]; C=A[...,:3]
# lines where one part passes in front of another
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(2*zz-np.roll(zz,-1,1)-np.roll(zz,1,1)),np.abs(2*zz-np.roll(zz,-1,0)-np.roll(zz,1,0))); ln=(jump>(0.035 if FOX else 0.11))&(maximum_filter(skb,5)); ln=G(maximum_filter(ln.astype(np.float32),5),0.9)*(G(rs.normal(size=(H,W)),9)*9*2+0.95).clip(0,1); C=C*(1-0.9*ln[...,None])+np.array(INK)/255*0.9*ln[...,None]; a=np.maximum(a,ln*solid)
def put(m,col): # a flat shape with an ink edge
    global C,a
    e=G(maximum_filter(m.astype(np.float32),7),0.8); s=G(m.astype(np.float32),0.7)[...,None]; C=C*(1-e[...,None])+np.array(INK)/255*e[...,None]; C=C*(1-s)+np.asarray(col)*s; a=np.maximum(a,e)
sh=N@key
if maw.any(): yy=np.mgrid[0:H,0:W][0]; cy=yy[maw]; t=np.clip((yy-cy.min())/max(1,np.ptp(cy)),0,1)[...,None]; put(maw,np.array((0.24,0.02,0.05))*(1-t)+np.array((0.85,0.20,0.05))*t)
put(horn,np.where((sh>0.62)[...,None],(0.80,0.74,0.80),np.where((sh>0.2)[...,None],(0.46,0.40,0.54),(0.20,0.15,0.28))))
if horn.any(): # rings on the horns
    r_=np.abs(cv2.Sobel(G((sh*horn).astype(np.float32),1.5),cv2.CV_32F,1,0))+np.abs(cv2.Sobel(G((sh*horn).astype(np.float32),1.5),cv2.CV_32F,0,1)); inn=binary_erosion(horn,iterations=4); k=sm(0.45,0.8,r_)*inn*0.75; C=C*(1-k[...,None])+np.array(INK)/255*k[...,None]
whisk=fang&~binary_dilation(binary_erosion(fang,iterations=2),iterations=4); put(fang&~whisk,np.where((sh>0.35)[...,None],(1.0,0.96,0.86),(0.70,0.60,0.66)))
if whisk.any(): w_=G(whisk.astype(np.float32),0.6)[...,None]*0.9; C=C*(1-w_)+np.array((0.72,0.68,0.85))*w_; a=np.maximum(a,w_[...,0])
put(nose,np.where((N@(key*0.6+d*0.6)>0.93)[...,None],(0.75,0.78,1.0),(0.05,0.03,0.08)))
ey=eye|void
if ey.any():
    dt=distance_transform_edt(ey); C0=C; e=G(maximum_filter(ey.astype(np.float32),11),1.0)[...,None]; C=C*(1-e)+np.array(INK)/255*e; a=np.maximum(a,e[...,0]); lab=cv2.connectedComponentsWithStats(ey.astype(np.uint8))
    for i in range(1,lab[0]):
        m=lab[1]==i; r=dt[m].max(); t=np.clip(dt/r,0,1)[...,None]; y0,hh=lab[2][i][1],lab[2][i][3]; yy=np.mgrid[0:H,0:W][0]; col=np.where(t>0.55,(1.0,0.93,0.45),np.where(t>0.22,(1.0,0.72,0.12),(0.95,0.42,0.05))); col=np.where((yy<y0+hh*0.26)[...,None],col*0.62,col); s=G(m.astype(np.float32),0.7)[...,None]; C=C*(1-s)+col*s
    s=G(maximum_filter(void.astype(np.float32),3),0.7)[...,None]; C=C*(1-s)+np.array((0.05,0.02,0.05))*s
    g=np.stack([G(ey*k,16)*0.9+G(ey*k,42)*1.5 for k in(1.0,0.55,0.12)],-1)*(1-e*0.75); C=1-(1-C)*(1-np.clip(g,0,0.85))
a=np.clip(a,0,1); o_=G(maximum_filter(a,7),0.8); out=np.dstack([C*a[...,None]+np.array(INK)/255*(1-a[...,None]),np.maximum(a,np.clip(o_*1.15,0,1))]).clip(0,1)
# line up with the joints already made for this beast
old=np.asarray(Image.open(S+'nim/rig/%s.png'%n),np.float32)[...,3]/255; om=cv2.morphologyEx((old>0.6).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)).astype(np.float32); h0,w0=old.shape; nm=(out[...,3]>0.6).astype(np.float32); K=2
def warp(im,q,k=1,ff=cv2.INTER_AREA): return cv2.warpAffine(im,np.array([[q[0]*k,0,q[1]*k],[0,q[0]*k,q[2]*k]],np.float32),(w0*k,h0*k),flags=cv2.INTER_LINEAR)
nm4=cv2.resize(nm,(W//2,H//2),interpolation=cv2.INTER_AREA); by,bx=np.nonzero(nm>0); oy,ox=np.nonzero(om>0); s0=np.ptp(oy)/np.ptp(by); q0=[s0*2,ox.min()-bx.min()*s0,oy.min()-by.min()*s0]; loss=lambda q:-np.minimum(warp(nm4,q),om).sum()/np.maximum(warp(nm4,q),om).sum()
best=min((minimize(loss,[q0[0]*k,q0[1],q0[2]],method='Nelder-Mead',options=dict(initial_simplex=[[q0[0]*k,q0[1],q0[2]],[q0[0]*k*1.06,q0[1],q0[2]],[q0[0]*k,q0[1]+15,q0[2]],[q0[0]*k,q0[1],q0[2]+15]],maxiter=120)) for k in(0.94,1.0,1.06)),key=lambda r:r.fun); q=[best.x[0]/2,best.x[1],best.x[2]]; q=q if FOX else [q[0]*0.985,q[1]+4,q[2]+3]; print(n,'overlap',round(-best.fun,3),'scale',round(q[0],3))
PM=np.dstack([out[...,:3]*out[...,3:],out[...,3]]).astype(np.float32); PM=cv2.GaussianBlur(PM,(0,0),max(0.01,0.35/ (q[0]*K))) if q[0]*K<0.9 else PM; F=warp(PM,q,K); al2=F[...,3:]; F=np.dstack([np.where(al2>0.01,F[...,:3]/np.maximum(al2,0.01),0),al2]).clip(0,1); Image.fromarray((F*255).astype(np.uint8)).save(S+'nim/anime/rig/%s.png'%n); print('edge',[round(float(v.max()),2) for v in(F[0,:,3],F[-1,:,3],F[:,0,3],F[:,-1,3])]); ye,xe=np.nonzero(warp(ey.astype(np.float32),q)>0.5); print('eyes',[(round(float(xe[xe<k].mean())),round(float(ye[xe<k].mean()))) for k in(9999,)])
