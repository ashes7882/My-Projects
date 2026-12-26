import os; W=os.environ.get('WORK','work').rstrip('/')+'/'
# Soot in ink: fur drawn as layered brush tufts over the 3D shapes, eyes and props painted on top. cub.py a|b|c
import sys, json, math, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, label
S=W+''; V=sys.argv[1]; n='soot'+V; rs=np.random.default_rng(7); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
f=OpenEXR.File(S+'b3d/lines/%s.exr'%n); P={}
for p in f.parts:
    for k,c in p.channels.items(): P[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
J=json.load(open(S+'b3d/lines/%s.exr.json'%n)); MT=json.load(open(S+'b3d/lines/%s.exr.cub.json'%n)); al=P['Combined'][...,3]; ys,xs=np.nonzero(al>0.1); pad=330; y0,y1,x0,x1=max(0,ys.min()-pad),min(al.shape[0],ys.max()+pad),max(0,xs.min()-pad),min(al.shape[1],xs.max()+pad); P={k:v[y0:y1,x0:x1] for k,v in P.items()}
N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; M=np.round(P['Material Index.X']).astype(int); O=np.round(P['Object Index.X']).astype(int); al=P['Combined'][...,3]; H,W=Z.shape; solid=al>0.5
mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; objs={}; [objs.setdefault(v.split('.')[0],[]).append(int(k)) for k,v in J['objs'].items()]; is_=lambda m:(M==mats[m]) if m in mats else np.zeros((H,W),bool); skb,eye,nose,cloth=is_('skb'),is_([k for k in mats if k.startswith('em')][0]),is_('nose'),is_('cloth')
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_)
yy,xx=np.nonzero(solid); pick=rs.choice(len(yy),4000); A_=[]; b_=[] # the camera, from the picture itself
for i in pick:
    q=X[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+= [[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+= [u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
px=np.linalg.norm(pr(np.array(MT['head'])+R*5)-pr(MT['head']))/5; print(n,(W,H),'pixels per cm',round(px,1),'camera error',round(float(np.abs(pr(X[yy[pick],xx[pick]])-np.c_[xx[pick],yy[pick]]).max()),2))
key=-0.55*R+0.72*U_+0.45*d; key/=np.linalg.norm(key); w_=np.maximum(G(skb.astype(np.float32),3),1e-3); Ns=np.stack([G(N[...,i]*skb,3)/w_ for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3)
kl=Ns@key; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R)
INK=(9,6,16); BODY=((15,11,31),(37,28,72),(74,56,136)); PALE=((104,86,164),(162,140,212),(218,204,246)); EMB=((150,36,22),(232,104,28),(255,208,96)); MOON=((52,60,130),(104,132,214),(190,222,255)); GOLD,GOLD2,BLUE=(255,170,50),(204,100,30),(130,160,255)
tl={k:np.array(v) for k,v in MT['tails'].items()}; td={k:(lambda g:g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6))(np.gradient(v,axis=0)) for k,v in tl.items()}; oname={i:k for k,v in objs.items() for i in v}
hc,ns=np.array(MT['head']),np.array(MT['nose']); fw=(ns-hc)/np.linalg.norm(ns-hc); HU=np.array((0,0,1.))-fw*fw[2]; HU/=np.linalg.norm(HU); HS=np.cross(HU,fw); feet=np.array(MT.get('feet',[[99,0,0]]))
def region(p,o,nn): # palette, flow, fur length
    k=oname.get(o,'bod')
    if k in tl:
        i=int(np.argmin(np.linalg.norm(tl[k]-p,axis=1))); u=i/(len(tl[k])-1); pal=BODY
        if V=='a': pal=EMB if u>0.80+rs.normal()*0.035 else BODY
        if V=='b': pal=PALE if u>0.80+rs.normal()*0.03 else BODY
        if V=='c': pal=MOON if u>0.70+rs.normal()*0.08 else BODY
        return pal,td[k][i],(5.2 if V!='c' else 3.6)*(1-0.35*(V=='c')*u),1000+u*100
    if k=='ear': inner=(nn@fw)>0.72; e=p-hc; e=e/np.linalg.norm(e); return (PALE if inner else BODY),e+np.array((0,0,0.5)),(2.0 if inner else 1.7)+1.2*(np.linalg.norm(p-hc)>20),500+(p@e)
    if k=='hed':
        t=p-ns; r=np.linalg.norm(t); b=float((p-hc)@fw); h=float((p-hc)@HU); y_=float((p-hc)@HS); sd=abs(y_); mask=h<-2.6+0.10*max(0,b-6) and b>-3.5; bridge=b>7.5 and h<-0.9 and sd>1.0; ck=math.exp(-((h+3.6)/2.8)**2)*math.exp(-((b-0.5)/3.6)**2)*(sd>4); crown=math.exp(-((h-10)/3)**2-(b/4)**2-(y_/3)**2); t=t/max(r,1e-3)+HS*np.sign(y_)*0.9*ck-HU*0.5*ck+HU*1.4*crown
        return (PALE if mask or bridge else BODY),t,0.85+0.08*min(r,14)+3.6*ck+(3.4 if V=='b' else 1.6)*crown,300+r
    chest=nn@np.array((0.9,0,0.1))>0.55 and abs(p[1])<4.2 and p[2]>8.5; near=np.linalg.norm(feet-p,axis=1).min()<3.6; sock=near and V=='b'; return (PALE if chest or sock else BODY),np.array((-0.35+0.75*chest,0.25*np.sign(p[1]),-1.0)),(3.7 if chest else 1.2 if near else 2.5),100-p[2]
near=np.where(solid,Z,1e6); T=[]; step=max(9,int(px*0.42))
for gy in range(0,H,step):
    for gx in range(0,W,step):
        x,y=int(gx+rs.uniform(0,step)),int(gy+rs.uniform(0,step))
        if x>=W or y>=H or not skb[y,x]: continue
        p,nn,o=X[y,x],Ns[y,x],O[y,x]; pal,t,L,order=region(p,o,nn); t=t/np.linalg.norm(t); t=t-nn*(t@nn)+nn*0.42; L*=px*rs.uniform(0.75,1.25); v=np.array((t@R,-(t@U_)))*L; l=float(np.hypot(*v))
        if l<4: continue
        if any(0<=b<H and 0<=a<W and (near[b,a]<near[y,x]-0.018 or eye[b,a] or nose[b,a]) for a,b in((int(x+v[0]*s),int(y+v[1]*s)) for s in(0.35,0.7,1.0))): v*=0.3; l*=0.3
        k=kl[y,x]+rs.normal()*0.07; e,lf=edge[y,x],left[y,x]; col=pal[2] if k>0.88 else pal[1] if k>0.46 else pal[0]
        if pal is BODY: col=(GOLD if e>0.80 else GOLD2) if e>0.68 and lf>0.40 and V!='c' else BLUE if e>0.70 and (lf<-0.40 or (V=='c' and lf>0.4)) else col
        T.append((order,-near[y,x],x,y,v,l,col,pal))
zq=np.array([t[1] for t in T]); zb=np.round((zq-zq.min())/0.045); T=[T[i] for i in np.lexsort((-np.array([t[0] for t in T]),zb))]
base=np.zeros((H,W,4),np.uint8); lv=np.where((kl>0.88)[...,None],BODY[2],np.where((kl>0.46)[...,None],BODY[1],BODY[0])); base[...,:3]=lv; base[...,3]=skb*255; base[~skb]=0; base=np.ascontiguousarray(base); Q=np.linspace(0,1,9)[:,None]; qd=lambda a,b,c:(1-Q)**2*a+2*Q*(1-Q)*b+Q*Q*c; fx=lambda p:np.round(p*16).astype(np.int32)
def tuft(x,y,v,l,col,ink):
    a=np.array((x,y),float); u=v/l; m=np.array((-u[1],u[0])); b=rs.uniform(-0.25,0.25); w=l*0.19; e=a+v+m*b*l*0.6; h=a+v*0.45-m*b*l*0.1; s=a-u*l*0.30; cv2.fillPoly(base,[fx(np.r_[qd(s,h+m*w*1.7,e),qd(e,h-m*w*1.6,s)])],(*map(int,col),255),cv2.LINE_AA,4)
    if ink: k_=max(0.9,min(2.4,l*0.028)); A2=qd(s+(e-s)*0.15-m*w*0.9,h-m*w*1.15,e); t_=np.sin(np.linspace(0.15,1,9)*math.pi)[:,None]*k_; cv2.fillPoly(base,[fx(np.r_[A2+m*t_,(A2-m*t_)[::-1]])],(*INK,255),cv2.LINE_AA,4)
for _,_,x,y,v,l,col,pal in T: tuft(x,y,v,l,col,rs.random()<(0.20 if pal is BODY else 0.13))
A=base.astype(np.float32)/255; C,a=A[...,:3].copy(),A[...,3].copy(); ink=np.array(INK)/255
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(2*zz-np.roll(zz,-1,1)-np.roll(zz,1,1)),np.abs(2*zz-np.roll(zz,-1,0)-np.roll(zz,1,0))); ln=(jump>0.016)&solid&(maximum_filter((~solid).astype(np.uint8),9)==0); grp=np.zeros((H,W),np.int32); [grp.__setitem__(np.isin(O,ids),{'hed':1,'ear':1,'bod':2,'tl':3,'t2':4,'t3':5}.get(k_,6)) for k_,ids in objs.items()]; ln&=(maximum_filter(grp,7)!=-maximum_filter(-grp,7))|(jump>0.06); ln=G(maximum_filter(ln.astype(np.float32),5),0.9); C=C*(1-0.9*ln[...,None])+ink*0.9*ln[...,None]; a=np.maximum(a,ln)
Y,XX=np.mgrid[0:H,0:W].astype(np.float32); sh=N@key
def over(col,m): global C,a; m=np.clip(m,0,1)[...,None]; C=C*(1-m)+np.asarray(col)*m; a=np.maximum(a,m[...,0])
def put(m,col,r=7): over(ink,G(maximum_filter(m.astype(np.float32),r),0.8)); over(col,G(m.astype(np.float32),0.7))
def stroke(P2,w,col,taper=True): # a brush line through points on the picture
    P2=np.asarray(P2,float); t=np.linspace(0,1,len(P2)); u=np.linspace(0,1,40); Pq=np.c_[np.interp(u,t,P2[:,0]),np.interp(u,t,P2[:,1])]; g=np.gradient(Pq,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; ww=(w/2*(np.sin(np.clip(u*0.9+0.1,0,1)*math.pi)**0.6 if taper else np.ones(40)))[:,None]; b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(np.r_[Pq+m*ww,(Pq-m*ww)[::-1]])],255,cv2.LINE_AA,4); over(np.array(col)/255,b.astype(np.float32)/255)
if cloth.any(): # a strip of Nim's coat
    fold=G(rs.normal(size=(H,W)).astype(np.float32),(7,3)); fold/=fold.std(); k=sh+0.05*fold; put(cloth,np.where((k>0.78)[...,None],(1.0,0.80,0.28),np.where((k>0.28)[...,None],(0.86,0.58,0.12),(0.50,0.27,0.05)))); lap=np.abs(cv2.Laplacian(G(np.where(cloth,sh,0).astype(np.float32),2.2),cv2.CV_32F,ksize=5)); k=sm(0.35,0.9,lap)*G(cv2.erode(cloth.astype(np.uint8),np.ones((13,13),np.uint8)).astype(np.float32),1)*0.8; over(ink,k*cloth)
    ln2=G(maximum_filter(((jump>0.012)&maximum_filter(cloth,5)).astype(np.float32),5),0.8); over(ink,ln2*0.95)
put(nose,np.where((N@(key*0.6+d*0.6)>0.93)[...,None],(0.78,0.80,1.0),(0.06,0.04,0.10)))
for s in MT['spots']: stroke(pr(s),px*1.05,(168,148,222) if V!='c' else (176,206,255))
lab,k=label(eye); E=[]; IR={'a':((0.80,0.32,0.04),(1.0,0.86,0.30)),'b':((0.80,0.32,0.04),(1.0,0.86,0.30)),'c':((0.24,0.42,0.92),(0.84,0.97,1.0))}[V]
for i in range(1,k+1):
    m=lab==i
    if m.sum()<300: continue
    ye,xe=np.nonzero(m); q0,q1=np.percentile(xe,(1,99)),np.percentile(ye,(1,99)); E.append((q0.mean(),q1.mean(),np.ptp(q0)/2*1.06,np.ptp(q1)/2*1.06))
E.sort(); gl=np.zeros((H,W),np.float32)
for j,(cx,cy,rx,ry) in enumerate(E):
    til=(-0.10 if j==0 else 0.10); ca,sa=math.cos(til),math.sin(til); u=((XX-cx)*ca+(Y-cy)*sa)/rx; v=(-(XX-cx)*sa+(Y-cy)*ca)/ry; r=np.hypot(u,v); aa=1.2/min(rx,ry); inside=np.clip((1-r)/aa,0,1)
    lid={'a':-9,'b':-0.62,'c':-0.74}[V]; cutl=np.clip((v-(lid+(-0.18 if (V=='b')==(j==0) else 0.18)*u*(1 if V=='b' else 0.3)))/aa*0.8,0,1); vis=inside*cutl
    over(ink,np.clip((1.16-np.hypot(u,(v+0.07)))/aa,0,1)); t=np.clip((v+0.9)/1.8,0,1)[...,None]; iris=np.array(IR[0])*(1-t)+np.array(IR[1])*t; iris=np.where((r>0.86)[...,None],iris*0.62,iris); iris=np.where(((v>0.42)&(r<0.80)&(r>0.55))[...,None],np.minimum(iris*1.12+0.06,1),iris); over(iris,vis)
    gx,gy=0.10,(-0.08 if V=='a' else 0.02); pw,ph={'a':(0.60,0.70),'b':(0.46,0.64),'c':(0.26,0.66)}[V]; pr_=np.hypot((u-gx)/pw,(v-gy)/ph); over((0.06,0.03,0.10),np.clip((1-pr_)/aa*0.45,0,1)*vis); over((0.30,0.14,0.32) if V!='c' else (0.16,0.20,0.52),np.clip((1-np.hypot((u-gx)/(pw*0.62),(v-gy-ph*0.42)/(ph*0.36)))/aa*0.3,0,1)*vis*0.75)
    over((1,1,1),np.clip((1-np.hypot((u-gx+0.26)/0.24,(v-gy+0.34)/0.27))/aa*0.25,0,1)*vis); over((1,1,1),np.clip((1-np.hypot((u-gx-0.26)/0.10,(v-gy-0.36)/0.11))/aa*0.12,0,1)*vis); over((0.02,0.01,0.05),vis*np.clip((0.30-(v-lid if lid>-5 else v+1.02))/0.30,0,1)*0.45); gl+=vis
    if lid>-5: over(ink,inside*(1-cutl)*0+np.clip(1-np.abs(v-(lid+(-0.18 if (V=='b')==(j==0) else 0.18)*u*(1 if V=='b' else 0.3)))/0.09,0,1)*inside); fur=inside*np.clip(-(v-(lid+(-0.18 if (V=='b')==(j==0) else 0.18)*u*(1 if V=='b' else 0.3))-0.02)/aa*0.8,0,1); over(np.array(BODY[1])/255,fur)
for m in MT['mouth']: stroke(pr(m),px*0.42,INK)
if V=='b': fg=pr(MT['fang']); b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(fg)],255,cv2.LINE_AA,4); put(b>127,(1,0.97,0.9),5)
for m in MT.get('folds',[]): stroke(pr(m),px*0.42,(120,66,12))
for m in MT.get('ends',[]): # loose threads where the cloth was torn
    for k_ in range(9): q=np.array(m[k_]); g=np.array(m[9]); e=q+g*rs.uniform(1.0,2.6)+np.array((0,0,rs.normal()*0.5)); stroke([pr(q-g*0.6),pr((q+e)/2+np.array((0,0,rs.normal()*0.25))),pr(e)],px*0.95,INK); stroke([pr(q-g*0.6),pr((q+e)/2),pr(e)],px*0.5,(236,168,44))
halo=np.zeros((H,W,3),np.float32); lite=np.zeros((H,W,3),np.float32)
if V=='a': # the night light, and the ember at the end of the tail
    from scipy.interpolate import CubicSpline; cd=pr(MT['cord']); cs=CubicSpline(np.linspace(0,1,len(cd)),cd)(np.linspace(0,1,40)); stroke(cs,px*1.05,INK,False); stroke(cs,px*0.55,(150,92,44),False); j_=np.asarray(Image.open(S+'nim/anime/rig/jar.png').convert('RGBA'),np.float32)/255; hh=int(MT['jarh']*px); ww=int(hh*j_.shape[1]/j_.shape[0]); big=np.asarray(Image.open(S+'nim/anime/soot-jar.png').convert('RGBA').resize((ww,hh),Image.LANCZOS),np.float32)/255; jx,jy=pr(MT['jar']); ix,iy=int(jx-ww/2),int(jy); m=np.zeros((H,W),np.float32); cc=np.zeros((H,W,3),np.float32); m[iy:iy+hh,ix:ix+ww]=big[...,3]; cc[iy:iy+hh,ix:ix+ww]=big[...,:3]; over(cc,m); jc=(jx,iy+hh*0.62); r=np.hypot(XX-jc[0],Y-jc[1])/px; lite+=np.exp(-(r/6.5)**2)[...,None]*np.array((0.62,0.34,0.08)); halo+=np.exp(-(r/8.0)**2)[...,None]*np.array((1,0.62,0.18))*0.55
    tp=pr(tl['tl'][-5]); r=np.hypot(XX-tp[0],(Y-tp[1])*0.8)/px; lite+=np.exp(-(r/6.0)**2)[...,None]*np.array((0.50,0.20,0.03)); halo+=np.exp(-(r/9.0)**2)[...,None]*np.array((1,0.45,0.10))*0.6
    for i in range(16): q=tp+np.array((rs.normal()*5.5,-min(1.7,abs(rs.normal()))*7-2))*px; s=rs.uniform(0.18,0.45)*px; over((1.0,rs.uniform(0.6,0.9),0.3),np.clip((s-np.hypot(XX-q[0],Y-q[1]))/1.2,0,1))
if V=='c':
    mk=pr(MT['mark']); mc=mk.mean(0); s=np.linalg.norm(mk[1]-mk[0])*1.5; g=(mk[1]-mk[0])/np.linalg.norm(mk[1]-mk[0]); mx=np.array((-g[1],g[0])); u=((XX-mc[0])*mx[0]+(Y-mc[1])*mx[1])/s; v=((XX-mc[0])*g[0]+(Y-mc[1])*g[1])/s; cr=np.clip((1-np.hypot(u/0.8,v))*s/1.2,0,1)*np.clip((np.hypot((u-0.42)/0.72,(v-0.10)/0.86)-1)*s/1.6,0,1); over((0.86,0.95,1.0),cr); halo+=G(cr,px*0.8)[...,None]*np.array((0.5,0.7,1.0))*1.2; lite+=G(cr,px*0.7)[...,None]*np.array((0.3,0.45,0.8))
    for k in tl: # the ends of the tails come apart and drift away as smoke
        c=pr(tl[k][-1]); g=pr(tl[k][-1])-pr(tl[k][-5]); g=g/np.linalg.norm(g)
        for i in range(13):
            f_=i/12; a_=math.atan2(g[1],g[0])+rs.normal()*0.35-0.5*f_*(1 if k!='tl' else -1); q=c+np.array((math.cos(a_),math.sin(a_)))*px*(0.4+7.5*f_**1.15)+rs.normal(size=2)*px*0.45; l=px*(3.4-2.5*f_)*rs.uniform(0.8,1.2); v=np.array((math.cos(a_+rs.normal()*0.3),math.sin(a_+rs.normal()*0.3)))*l; ax,ay=int(q[0]),int(q[1])
            if not(0<=ax<W and 0<=ay<H) or near[ay,ax]<1e5 and i>1: continue
            m2=np.array((-v[1],v[0]))/l; w=l*0.24; b_=np.zeros((H,W),np.uint8); cv2.fillPoly(b_,[fx(np.r_[qd(q-v*0.35,q+m2*w*1.7,q+v*0.8+m2*w*0.7),qd(q+v*0.8+m2*w*0.7,q-m2*w*1.5,q-v*0.35)])],255,cv2.LINE_AA,4); put(b_>127,np.array(MOON[2] if rs.random()<0.45 else MOON[1])/255,5)
    for i in range(16): k=list(tl)[i%3]; q=pr(tl[k][-1])+rs.normal(size=2)*px*4.2; over((0.72,0.86,1.0),np.clip((rs.uniform(0.12,0.32)*px-np.hypot(XX-q[0],Y-q[1]))/1.2,0,1))
    for k in tl: q=pr(tl[k][-3]); r_=np.hypot(XX-q[0],Y-q[1])/px; halo+=np.exp(-(r_/6)**2)[...,None]*np.array((0.35,0.55,1.0))*0.5; lite+=np.exp(-(r_/4.5)**2)[...,None]*np.array((0.10,0.22,0.45))
ey=np.array((1.0,0.55,0.12)) if V!='c' else np.array((0.35,0.6,1.0)); halo+=(G(gl,px*0.7)*0.5+G(gl,px*2.0)*0.7)[...,None]*ey; keep=1-gl[...,None]*0.9; C=1-(1-C)*(1-np.clip((halo*0.42+lite)*keep,0,0.9)); a=np.clip(a,0,1); o_=np.clip(G(maximum_filter(a,7),0.8)*1.15,0,1); af=np.maximum(a,o_); body=C*a[...,None]+ink*(1-a[...,None]); Image.fromarray((np.dstack([body,af]).clip(0,1)*255).astype(np.uint8)).save(S+'nim/anime/%s.png'%n)
hm=np.clip(halo.max(-1),0,1); Image.fromarray((np.dstack([halo/np.maximum(hm,1e-3)[...,None],hm*0.8]).clip(0,1)*255).astype(np.uint8)).save(S+'nim/anime/%s-glow.png'%n); json.dump({'px':float(px),'w':W,'h':H,'foot':float(pr(feet[0])[1]+1.8*px) if V!='c' else float(np.nonzero(af>0.5)[0].max())},open(S+'nim/anime/%s.json'%n,'w'))
