import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# Smudge in ink, three versions: fur as layered brush tufts over the 3D shapes, one dark smear across the nose, and then what makes each of them different. smudge.py a|b|c for the pictures to choose from.
# For the game: smudge.py b|d|e <layer> <name>: d leaps, e curls up. Layer full, -tl,crw (no tail, no crown), tl, crw (what shows of the crown), CRW (the whole crown). All layers of a pose share one frame; joints are baked beside them.
import sys, json, math, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, label, distance_transform_edt
V=sys.argv[1]; n='smud'+V; LAY,OUT=(sys.argv[2:]+['',''])[:2]; POSE={'d':'leap','e':'sad'}.get(V,'sit'); V='b' if V in 'de' else V; rs=np.random.default_rng(5); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); L_=W_+'b3d/lines/%s.exr'%n
def load(f):
    q={}
    for p in OpenEXR.File(f).parts:
        for k,c in p.channels.items(): q[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
    return q
F0=load(L_); LF=L_ if LAY in('','full') else L_.replace('.exr','_%s.exr'%LAY.lower().replace('-','no').replace(',','')); P=F0 if LF==L_ else load(LF)
J=json.load(open(LF+'.json')); MT=json.load(open(L_+'.cub.json')); al=F0['Combined'][...,3]; ys,xs=np.nonzero(al>0.1); pad=int(al.shape[0]*(0.05 if LAY else 0.14))
cut=lambda P:{k:np.pad(v[ys.min():ys.max()+1,xs.min():xs.max()+1],((pad,pad),(pad,pad))+((0,0),)*(v.ndim-2)) for k,v in P.items() if k.split('.')[0] in('Normal','Position','Depth','Material Index','Object Index','Combined')}; J0=json.load(open(L_+'.json')); F0=cut(F0); P=F0 if LF==L_ else cut(P)
N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; M=np.round(P['Material Index.X']).astype(int); O=np.round(P['Object Index.X']).astype(int); al=P['Combined'][...,3]; H,W=Z.shape; solid=al>0.5; X0=np.stack([F0['Position.'+c] for c in 'XYZ'],-1)*100; s0=F0['Combined'][...,3]>0.5; O0=np.round(F0['Object Index.X']).astype(int)
if LAY=='crw': solid&=np.isin(O0,[int(k) for k,v in J0['objs'].items() if v.split('.')[0]=='crw']) # only what shows in front of the ears
mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; objs={}; [objs.setdefault(v.split('.')[0],[]).append(int(k)) for k,v in J['objs'].items()]; oname={i:k for k,v in objs.items() for i in v}; is_=lambda m:(M==mats[m])&solid if m in mats else np.zeros((H,W),bool); skb,nose,bark=map(is_,('skb','nose','bark')); eye=is_(([k for k in mats if k.startswith('em')]+['none'])[0])
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_); yy,xx=np.nonzero(s0); pick=rs.choice(len(yy),4000); A_=[]; b_=[]
for i in pick: q=X0[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+=[[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+=[u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
hc,ns=np.array(MT['head']),np.array(MT['nose']); px=np.linalg.norm(pr(hc+R*5)-pr(hc))/5; key=-0.55*R+0.72*U_+0.45*d; key/=np.linalg.norm(key); w_=np.maximum(G(skb.astype(np.float32),3),1e-3); Ns=np.stack([G(N[...,i]*skb,3)/w_ for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3); kl=Ns@key; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R); sh=N@key
INK=(9,6,16); GOLD,GOLD2,BLUE=(255,170,50),(204,100,30),(130,160,255); BODY,PALE,TIP={'a':(((15,14,26),(42,38,62),(88,80,116)),((112,102,134),(170,158,184),(230,222,236)),((60,52,80),(120,108,140),(196,184,206))),'b':(((21,13,29),(58,34,66),(112,72,112)),((132,96,132),(188,152,176),(242,218,224)),((120,44,40),(196,88,44),(250,176,86))),'c':(((10,14,30),(28,40,76),(62,84,136)),((92,116,164),(154,180,218),(222,236,255)),((92,122,190),(150,186,238),(224,242,255)))}[V]; SMEAR=((8,6,13),(17,14,26),(36,30,50))
IR={'a':((0.30,0.42,0.05),(0.90,1.0,0.42)),'b':((0.80,0.32,0.04),(1.0,0.86,0.30)),'c':((0.20,0.42,0.80),(0.84,0.98,1.0))}[V]
tl=np.array(MT['tails']['tl']); td=np.gradient(tl,axis=0); td/=np.linalg.norm(td,axis=1,keepdims=True); fw,HU=np.array(MT['face']),np.array(MT['up']); SD=np.cross(HU,fw); feet=np.array(MT['feet'])
def region(p,o,nn):
    k=oname.get(o,'bod')
    if k=='tl':
        i=int(np.argmin(np.linalg.norm(tl-p,axis=1))); u=i/(len(tl)-1); return (TIP if u>0.80+rs.normal()*0.035 else BODY),td[i],5.2,1000+u*100
    e=p-hc; b,h,y=float(e@fw),float(e@HU),float(e@SD); sd=abs(y)
    if k=='ear': inner=(nn@fw)>0.70; e=e/np.linalg.norm(e); return (PALE if inner else BODY),e+np.array((0,0,0.4)),(1.9 if inner else 1.6)+1.2*(np.linalg.norm(p-hc)>18),500+(p@e)
    if k=='hed':
        t=p-ns; r=np.linalg.norm(t); mask=h<-2.4+0.12*max(0,b-5) and b>-4; ck=math.exp(-((h+3.4)/2.8)**2)*math.exp(-((b+0.5)/3.6)**2)*(sd>4); crown=math.exp(-((h-8.5)/3)**2-(b/4)**2-(y/3)**2); wob=0.9*math.sin(b*1.1+y*0.7)
        sm_=(b>8.2+wob*0.5 and h<1.4 and h>-4.8-0.3*wob) or (abs(h-0.2+0.55*(y+3))<2.2+0.5*wob and y<0.5 and b>3.5) if V!='c' else (b>8.6+wob*0.5 and h<1.2 and h>-4.6) or (abs(h+0.2-0.5*(y-3))<2.0 and y>0.5 and b>3.5) # the smear he is named after
        t=t/max(r,1e-3)+SD*np.sign(y)*0.9*ck-HU*0.5*ck+HU*1.4*crown; return (SMEAR if sm_ else PALE if mask else BODY),t,0.85+0.08*min(r,14)+(4.6 if V=='a' else 3.4)*ck+(3.8 if V=='a' else 2.0)*crown,300+r
    chest=nn@np.array((0.9,0,0.1))>0.50 and abs(p[1])<4.4 and p[2]>(9 if V=='b' else 12) if POSE!='leap' else nn[2]<-0.30 and p[0]>-6 and abs(p[1])<4.6 and p[2]>15; near=np.linalg.norm(feet-p,axis=1).min()<3.4; low=p[2]<10 and V!='b'
    if POSE=='leap': return (PALE if chest else BODY),np.array((-1.0,0.12*np.sign(p[1]),-0.30)),(3.2 if chest else 1.3 if near else 2.9),200-p[0]
    return (PALE if chest else SMEAR if near and V=='a' else BODY),np.array((-0.45+0.75*chest,0.22*np.sign(p[1]),-0.9)),(4.0 if chest else 1.1 if near else 1.7 if low else 2.9 if V!='a' else 3.3),100-p[2]
near=np.where(solid,Z,1e6); T=[]; step=max(8,int(px*0.42))
for gy in range(0,H,step):
    for gx in range(0,W,step):
        x,y=int(gx+rs.uniform(0,step)),int(gy+rs.uniform(0,step))
        if x>=W or y>=H or not skb[y,x]: continue
        p,nn,o=X[y,x],Ns[y,x],O[y,x]; pal,t,L,order=region(p,o,nn); t=t/np.linalg.norm(t); t=t-nn*(t@nn)+nn*(0.42 if V!='a' else 0.52); L*=px*rs.uniform(0.75,1.25); v=np.array((t@R,-(t@U_)))*L; l=float(np.hypot(*v))
        if l<4: continue
        if any(0<=b<H and 0<=a<W and (near[b,a]<near[y,x]-0.018 or eye[b,a] or nose[b,a]) for a,b in((int(x+v[0]*s),int(y+v[1]*s)) for s in(0.35,0.7,1.0))): v*=0.3; l*=0.3
        k=kl[y,x]+rs.normal()*0.08; e,lf=edge[y,x]+rs.normal()*0.04,left[y,x]; col=pal[2] if k>0.88 else pal[1] if k>0.46 else pal[0]
        if pal is not PALE and pal is not TIP: col=(GOLD if e>0.82 else GOLD2) if e>0.70 and lf>0.40 and V!='c' else BLUE if e>0.72 and (lf<-0.40 or (V=='c' and lf>0.4)) else col
        j_=1+rs.normal()*0.06; T.append((order,-near[y,x],x,y,v,l,tuple(min(255,max(0,q_*j_)) for q_ in col),pal))
zq=np.array([t[1] for t in T]); zb=np.round((zq-zq.min())/0.045) if T else zq; T=[T[i] for i in np.lexsort((-np.array([t[0] for t in T]),zb))] if T else T; print(n,(W,H),'px',round(px,1),len(T),'tufts')
base=np.zeros((H,W,4),np.uint8); base[...,:3]=np.where((kl>0.88)[...,None],BODY[2],np.where((kl>0.46)[...,None],BODY[1],BODY[0])); base[...,3]=skb*255; base[~skb]=0; base=np.ascontiguousarray(base); Q=np.linspace(0,1,9)[:,None]; qd=lambda a,b,c:(1-Q)**2*a+2*Q*(1-Q)*b+Q*Q*c; fx=lambda p:np.round(np.asarray(p)*16).astype(np.int32)
def tuft(x,y,v,l,col,ink):
    a=np.array((x,y),float); u=v/l; m=np.array((-u[1],u[0])); b=rs.uniform(-0.25,0.25); w=l*0.19; e=a+v+m*b*l*0.6; h=a+v*0.45-m*b*l*0.1; s=a-u*l*0.30; cv2.fillPoly(base,[fx(np.r_[qd(s,h+m*w*1.7,e),qd(e,h-m*w*1.6,s)])],(*map(int,col),255),cv2.LINE_AA,4)
    if ink: k_=max(0.9,min(2.4,l*0.028)); A2=qd(s+(e-s)*0.15-m*w*0.9,h-m*w*1.15,e); t_=np.sin(np.linspace(0.15,1,9)*math.pi)[:,None]*k_; cv2.fillPoly(base,[fx(np.r_[A2+m*t_,(A2-m*t_)[::-1]])],(*INK,255),cv2.LINE_AA,4)
for _,_,x,y,v,l,col,pal in T: tuft(x,y,v,l,col,rs.random()<(0.20 if pal is BODY else 0.14))
A=base.astype(np.float32)/255; C,a=A[...,:3].copy(),A[...,3].copy(); ink=np.array(INK)/255; Y,XX=np.mgrid[0:H,0:W].astype(np.float32); halo=np.zeros((H,W,3),np.float32); lite=halo.copy()
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(2*zz-np.roll(zz,-1,1)-np.roll(zz,1,1)),np.abs(2*zz-np.roll(zz,-1,0)-np.roll(zz,1,0))); ln=(jump>0.03)&solid&(maximum_filter((~solid).astype(np.uint8),9)==0)&skb; near_=lambda k:maximum_filter(np.isin(O,objs[k]).astype(np.uint8),13)>0; ln&=~(near_('hed')&(near_('bod')|near_('ear'))); ln=G(maximum_filter(ln.astype(np.float32),5),0.9); C=C*(1-0.85*ln[...,None])+ink*0.85*ln[...,None]; a=np.maximum(a,ln*(a>0.3))
def over(col,m): global C,a; m=np.clip(m,0,1)[...,None]; C=C*(1-m)+np.asarray(col)*m; a=np.maximum(a,m[...,0])
def put(m,col,r=7): over(ink,G(maximum_filter(m.astype(np.float32),r),0.8)); over(col,G(m.astype(np.float32),0.7))
def poly(pts): b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(pts)],255,cv2.LINE_AA,4); return b.astype(np.float32)/255
def stroke(P2,w,col,taper=True):
    P2=np.asarray(P2,float); t=np.linspace(0,1,len(P2)); u=np.linspace(0,1,40); Pq=np.c_[np.interp(u,t,P2[:,0]),np.interp(u,t,P2[:,1])]; g=np.gradient(Pq,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; ww=(w/2*(np.sin(np.clip(u*0.9+0.1,0,1)*math.pi)**0.6 if taper else np.ones(40)))[:,None]; over(np.array(col)/255,poly(np.r_[Pq+m*ww,(Pq-m*ww)[::-1]]))
def tone(k,*st):
    k=G(np.where(np.isfinite(k),k,0).astype(np.float32),1.5); o=np.ones((H,W,3))*np.array(st[0])
    for t,c in zip(st[1::2],st[2::2]): m=np.clip((k-t)/0.05+0.5,0,1)[...,None]; o=o*(1-m)+np.array(c)*m
    return o
RUST=((206,98,44),(170,66,42),(232,146,62),(120,52,66),(92,70,132))
def leaf(q,v,c):
    m=np.array((-v[1],v[0])); f=lambda s:np.r_[qd(q,q+v*0.42+m*0.40*s,q+v),qd(q+v,q+v*0.42-m*0.40*s,q)]; o1=f(1.0); l=np.hypot(*v); o1=(o1-o1.mean(0))*(1+px*0.62/l)+o1.mean(0); over(ink,poly(o1)); c=np.array(c)/255; over(c,poly(f(1))); s=1 if m[1]<0 else -1; over(np.minimum(c*1.28+0.04,1),poly(np.r_[qd(q,q+v*0.42+m*0.40*s,q+v),qd(q+v,q+v*0.5,q)])); stroke([q,q+v*0.45+m*0.03,q+v*0.88],px*0.17,INK)
cape=np.zeros((H,W),np.float32)
if V=='b' and 'bod' in objs and (np.isin(O,objs['bod'])&solid).any(): # a cape of dead leaves, pinned on with great ceremony
    before=C.copy(); body=np.isin(O,objs['bod'])&solid; cand=np.argwhere(body); L=[]
    for i in rs.choice(len(cand),9000):
        y,x=cand[i]; p=X[y,x]
        if POSE=='leap':
            if not (17.5<p[2]<30 and -19<p[0]<11): continue
        elif POSE=='sad':
            if not (6.0<p[2] and -15<p[0]<2.5): continue
        elif not (4.2<p[2]<26.5 and p[0]<4.4 and p[0]>-13) or Ns[y,x][0]>0.66 or (p[0]>1.8 and p[2]<13): continue
        if any(math.hypot(x-q[0],y-q[1])<px*1.55 for q in L): continue
        L.append((x,y,p[2]))
    for x,y,z in sorted(L,key=(lambda q:q[2]) if POSE=='sit' else (lambda q:X[q[1],q[0]][0])): nn=Ns[y,x]; t=np.array((-0.55,0.1*np.sign(X[y,x][1]),-1.0) if POSE=='sit' else (-1.0,0.1*np.sign(X[y,x][1]),0.30 if POSE=='leap' else -0.35))+rs.normal(size=3)*0.28; t=t-nn*(t@nn)*0.7+nn*0.25; v=np.array((t@R,-(t@U_))); v=v/max(np.hypot(*v),1e-3)*px*rs.uniform(4.2,6.0); leaf(np.array((x,y),float),v,RUST[rs.choice(5,p=(0.34,0.24,0.16,0.16,0.10))])
    cl=pr({'leap':(12.5,-4.6,27.5),'sad':(2.5,-5.6,9.0)}.get(POSE,(4.6,-3.6,24.8))); [leaf(cl+np.array((0.0,0)),np.array((math.cos(a_),math.sin(a_)))*px*4.4,RUST[c_]) for a_,c_ in((2.2,2),(0.9,0),(1.55,3))]; cape=(np.abs(C-before).sum(-1)>0.02).astype(np.float32)
headon=int(eye.any()); nh=key*0.6+d*0.6; nose.any() and put(nose,tone(np.where(nose,N@(nh/np.linalg.norm(nh)),0),(0.05,0.035,0.09),0.80,(0.15,0.12,0.23),0.955,(0.80,0.83,1.0)))
for m in MT['mouth']*headon: stroke(pr(m),px*0.42,INK)
if V=='a': fg=pr(MT['fang']); b=poly(fg); over(ink,np.clip(G(maximum_filter(b,5),0.7),0,1)); over((1,0.97,0.90),b); [stroke(pr(m),px*0.95,INK) or stroke(pr(m),px*0.5,(214,150,160)) for m in MT['scar']]
lab,k=label(eye); E=[]; gl=np.zeros((H,W),np.float32)
for i in range(1,k+1):
    m=lab==i
    if m.sum()<200: continue
    ye,xe=np.nonzero(m); q0,q1=np.percentile(xe,(1,99)),np.percentile(ye,(1,99)); E.append((q0.mean(),q1.mean(),np.ptp(q0)/2*1.06,np.ptp(q1)/2*1.06))
E.sort(); E=E[:2]; LID={'a':(-0.40,0.40,0.22),'b':{'leap':(-0.62,0.42,0.3),'sad':(-0.34,-0.24,0.3)}.get(POSE,(-0.26,0.10,0.62)),'c':(-0.52,-0.16,0.30)}[V] # half shut: suspicious, bored with you, or tired
for j,(cx,cy,rx,ry) in enumerate(E):
    til=(-0.10 if j==0 else 0.10); ca,sa=math.cos(til),math.sin(til); u=((XX-cx)*ca+(Y-cy)*sa)/rx; v=(-(XX-cx)*sa+(Y-cy)*ca)/ry; r=np.hypot(u,v); aa=1.2/min(rx,ry); ins=np.clip((1-r)/aa,0,1); lid,sl,_=LID; lv=lid+sl*u*(1 if j==0 else -1); cut=np.clip((v-lv)/aa*0.8,0,1); low=np.clip((0.80-v)/aa*0.8,0,1) if V=='a' else 1.0; vis=ins*cut*low
    over(ink,np.clip((1.16-np.hypot(u,(v+0.07)))/aa,0,1)); t=np.clip((v+0.9)/1.8,0,1)[...,None]; iris=np.array(IR[0])*(1-t)+np.array(IR[1])*t; iris=np.where((r>0.86)[...,None],iris*0.62,iris); iris=np.where(((v>0.42)&(r<0.80)&(r>0.55))[...,None],np.minimum(iris*1.12+0.06,1),iris); over(iris,vis); gx,gy={'a':(0.12,0.12),'b':(0.10,0.20) if POSE!='sad' else (0.02,-0.02),'c':(0.10,0.10)}[V]; pw,ph={'a':(0.34,0.60),'b':{'leap':(0.30,0.42),'sad':(0.58,0.74)}.get(POSE,(0.46,0.58)),'c':(0.50,0.66)}[V]
    over((0.06,0.03,0.10),np.clip((1-np.hypot((u-gx)/pw,(v-gy)/ph))/aa*0.45,0,1)*vis); over(np.array((0.28,0.16,0.32)) if V!='c' else np.array((0.16,0.20,0.52)),np.clip((1-np.hypot((u-gx)/(pw*0.62),(v-gy-ph*0.42)/(ph*0.36)))/aa*0.3,0,1)*vis*0.75); over((1,1,1),np.clip((1-np.hypot((u-gx+0.26)/0.21,(v-gy+0.16)/0.21))/aa*0.25,0,1)*vis); over((1,1,1),np.clip((1-np.hypot((u-gx-0.26)/0.10,(v-gy-0.36)/0.11))/aa*0.12,0,1)*vis); over((0.02,0.01,0.05),vis*np.clip((0.26-(v-lv))/0.26,0,1)*0.45); gl+=vis
    over(np.array(BODY[1] if j or V=='c' else SMEAR[1])/255,ins*np.clip(-(v-lv-0.02)/aa*0.8,0,1)); over(ink,np.clip(1-np.abs(v-lv)/0.11,0,1)*ins)
    if V=='a': over(np.array(PALE[0])/255,ins*np.clip((v-0.82)/aa*0.8,0,1)); over(ink,np.clip(1-np.abs(v-0.80)/0.06,0,1)*ins)
for b in MT['brow']*headon: stroke(pr(b),px*0.95,PALE[1])
if V=='a': # a tooth on a string. He says it was a bear's
    cd=pr(MT['cord']); t=np.linspace(0,1,len(cd)); uu=np.linspace(0,1,40); from scipy.interpolate import CubicSpline; cs=CubicSpline(t,cd)(uu); stroke(cs,px*0.95,INK,False); stroke(cs,px*0.46,(150,104,64),False); q=pr(MT['tooth']); g=np.array((0.10,1.0))*px*5.4; m=np.array((1.0,-0.10))*px*1.35; b=poly(np.r_[qd(q-m,q+g*0.45-m*1.25,q+g+m*0.5),qd(q+g+m*0.5,q+g*0.5+m*1.05,q+m)]); over(ink,np.clip(G(maximum_filter(b,7),0.8),0,1)); over((0.93,0.88,0.74),b); over((1.0,0.98,0.90),poly(np.r_[qd(q-m*0.7,q+g*0.45-m*0.95,q+g*0.92+m*0.35),qd(q+g*0.92+m*0.35,q+g*0.45-m*0.2,q-m*0.05)])); over((0.62,0.52,0.42),poly(np.r_[qd(q-m*0.95,q-m*0.1+(0,px*0.9),q+m*0.95),qd(q+m*0.95,q-(0,px*0.5),q-m*0.95)]))
if bark.any(): # the crown, over everything
    gr=G(rs.normal(size=(H,W)).astype(np.float32),(1.2,px*0.4)); gr/=gr.std(); put(bark,tone(np.where(bark,sh+0.10*gr,0),(0.18,0.11,0.17),0.10,(0.46,0.29,0.24),0.62,(0.72,0.50,0.36)),6); bl=(jump>0.012)&bark; over(ink,G(maximum_filter(bl.astype(np.float32),3),0.8)*0.9)
    for q0,g0 in MT['spikes'][::2]: q=pr(q0); v=np.array((np.array(g0)@R,-(np.array(g0)@U_)))+rs.normal(size=2)*0.5; v=v/np.hypot(*v)*px*rs.uniform(2.6,3.6); leaf(q-v*0.25,v,RUST[rs.integers(3)])
if V=='a': # two bites out of his ear
    for B_ in MT['bite']: q=pr(B_); cut_=poly(q); inner=q[1:-1] if len(q)>3 else q[1:2]; earm=G(np.isin(O,objs['ear']).astype(np.float32),px*0.9)>0.02; hole=cut_*earm; rim_=np.clip(G(maximum_filter(hole,7),0.8)-hole,0,1)*(a>0.3); C=C*(1-rim_[...,None])+ink*rim_[...,None]; a=a*(1-hole)
a=np.clip(a,0,1); o_=np.clip(G(maximum_filter(a,7),0.8)*1.15,0,1); af=np.maximum(a,o_); outl=o_.copy()
if LAY: # for the game: the picture, and which joint moves what (everything outside a shape borrows from the nearest bit of it)
    if headon: gl_=np.array(IR[1])*np.array((1.0,0.8,0.5)); C=1-(1-C)*(1-np.clip((G(gl,px*0.7)*0.35+G(gl,px*2.0)*0.5)[...,None]*gl_*0.30*(1-np.clip(gl,0,1)[...,None]*0.9),0,0.85))
    os.makedirs(W_+'nim/anime/rig',exist_ok=True); OP=W_+'nim/anime/rig/'+OUT; Image.fromarray((np.dstack([C*a[...,None]+ink*(1-a[...,None]),af]).clip(0,1)*255).astype(np.uint8)).save(OP+'.png'); info={'w':W,'h':H,'px':float(px),'head':[float(v) for v in pr(hc)],'neck':[float(v) for v in pr(hc-np.array((1.5,0,7.5)))],'nose':[float(v) for v in pr(ns)],'foot':[float(pr(feet[0])[0]),float(max(pr(f)[1] for f in feet)+1.6*px)],'root':[float(v) for v in pr(tl[3])],'tip':[float(v) for v in pr(tl[-4])],'eyes':[[float(z) for z in(*e,(-0.10 if j==0 else 0.10))] for j,e in enumerate(E)]}
    if 'spikes' in MT: cs_=np.array([q for q,_ in MT['spikes']]); info['crown']=[float(v) for v in pr(hc+HU*7.6-fw*0.4)]
    if LAY not in('crw','CRW'):
        idx=distance_transform_edt(~solid,return_distances=False,return_indices=True); nr=lambda q:q[idx[0],idx[1]]; ti=np.isin(O,objs.get('tl',[])); sub_=X[::2,::2]; u=cv2.resize((np.linalg.norm(sub_[:,:,None]-tl[None,None],axis=-1).argmin(-1)/(len(tl)-1)).astype(np.float32),(W,H)); er=np.isin(O,objs.get('ear',[])); hh=np.maximum(np.where(ti,u,0),er*np.clip((np.linalg.norm(X-hc,axis=-1)-9)/16,0,1)*0.10); hd=np.isin(O,objs.get('hed',[])+objs.get('ear',[])).astype(np.float32); fc=pr(hc+fw*6); face_=np.clip(1-((XX-fc[0])/(px*17))**2-((Y-fc[1])/(px*15))**2,0,1)*hd; lb=np.where(ti,sm(0.0,0.30,u),0); far=np.clip((26-X[...,2])/22,0,1) if POSE=='sit' else np.clip((11-X[...,0])/28,0,1); cw=cape*far**1.2*0.55
        f=lambda q,b,near=True:Image.fromarray((np.clip(G((nr(q.astype(np.float32)) if near else q).astype(np.float32),b),0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR); z=np.zeros((H,W),np.float32); Image.merge('RGB',[f(hh,5),f(cw,px*0.5,False),f(face_,4)]).save(OP+'-map.png'); Image.merge('RGB',[f(hd,px*0.8),f(lb,3),f(z,1)]).save(OP+'-bone.png')
    json.dump(info,open(OP+'.json','w')); print(OUT,(W,H),{k:np.round(v,1).tolist() for k,v in info.items()}); sys.exit()
if V=='c': # from the shoulders back there is less and less of Smudge
    xw=np.where(solid,X[...,0],np.nan); idx=np.where(np.isnan(xw)); from scipy.ndimage import distance_transform_edt; ii=distance_transform_edt(~solid,return_distances=False,return_indices=True); xw=X[...,0][ii[0],ii[1]]; zw=X[...,2][ii[0],ii[1]]; nz=G(rs.normal(size=(H,W)).astype(np.float32),px*1.3); nz/=nz.std(); body=~np.isin(O[ii[0],ii[1]],objs['hed']+objs['ear']); f=np.where(body,sm(-13.5,3.0,xw+nz*1.3+0.10*(zw-12)),1.0); f=G(f.astype(np.float32),px*0.25); ghost=1-f; rimc=np.clip(outl-G(np.clip(a*1.0,0,1),px*0.45)*0.98,0,1); C=C*f[...,None]+(C*0.62+np.array((0.36,0.54,0.96))*0.38)*ghost[...,None]; lum_=C.max(-1); af=af*(f+(0.10+0.34*np.clip(lum_-0.10,0,1))*ghost); ed=np.clip((maximum_filter(outl,3)-G(outl,px*0.42))*2.6,0,1)*ghost*(outl>0.2); C=C*(1-ed[...,None])+np.array((0.66,0.84,1.0))*ed[...,None]; a=np.maximum(a,ed); af=np.maximum(af,ed*0.62)
    cand=np.argwhere((ghost>0.35)&solid)
    for i in range(70): y,x=cand[rs.integers(len(cand))]; g=ghost[y,x]; q=np.array((x,y),float)+np.array((-abs(rs.normal())*7,-abs(rs.normal())*6))*px*g; s=px*rs.uniform(0.18,0.62); v=np.array((-1.0,-0.55+rs.normal()*0.4))*s*rs.uniform(0.8,2.4); m=np.array((-v[1],v[0]))/np.hypot(*v)*s*0.6; b=poly(np.r_[qd(q-v,q+m*1.7,q+v),qd(q+v,q-m*1.7,q-v)])*rs.uniform(0.35,0.9); C=C*(1-b[...,None])+np.array((0.60,0.80,1.0))*b[...,None]; a=np.maximum(a,b); af=np.maximum(af,b)
    edge_=np.clip(G((outl>0.4).astype(np.float32),px*1.3)-G((outl>0.4).astype(np.float32),px*0.2)*0.92,0,1); halo+=(edge_*ghost)[...,None]*np.array((0.22,0.42,0.98))*0.55
ey=np.array(IR[1])*np.array((1.0,0.8,0.5)) if V!='c' else np.array((0.35,0.6,1.0)); halo+=(G(gl,px*0.7)*0.35+G(gl,px*2.0)*0.5)[...,None]*ey; keep=1-np.clip(gl,0,1)[...,None]*0.9; C=1-(1-C)*(1-np.clip(halo*0.30*keep,0,0.85)); body=C*np.clip(a,0,1)[...,None]+ink*(1-np.clip(a,0,1)[...,None]); Image.fromarray((np.dstack([body,af]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/%s.png'%n); hm=np.clip(halo.max(-1),0,1); Image.fromarray((np.dstack([halo/np.maximum(hm,1e-3)[...,None],hm*0.8]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/%s-glow.png'%n); json.dump({'px':float(px),'w':W,'h':H,'foot':float(max(pr(f)[1] for f in feet)+1.6*px)},open(W_+'nim/anime/%s.json'%n,'w'))
