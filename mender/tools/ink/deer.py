import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# The shadow deer in ink, three versions, each fading in its own way: deer.py a (clear as glass) | b (holes for spots) | c (coming apart in the wind). Writes the picture, its glow and a json with its size.
# For the game: deer.py a|d thin|full <name>: d bows; thin is the glass one, full the same animal as it used to be. Joints are baked beside them, and the lights are drawn live.
import sys, json, math, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, label, distance_transform_edt
V=sys.argv[1]; n='deer'+V; HOW,OUT=(sys.argv[2:]+['',''])[:2]; V='a' if V=='d' else V; rs=np.random.default_rng({'a':5,'b':8,'c':3}[V]); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); L_=W_+'b3d/lines/%s.exr'%n
def load(f):
    q={}
    for p in OpenEXR.File(f).parts:
        for k,c in p.channels.items(): q[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
    return q
P=load(L_); FAR=load(L_.replace('.exr','_far.exr')); J=json.load(open(L_+'.json')); MT=json.load(open(L_+'.cub.json')); al=P['Combined'][...,3]; ys,xs=np.nonzero(al>0.1); q_=al.shape[0]; pt,pb,pl,pr_=int(q_*0.10),int(q_*0.06),int(q_*(0.30 if V=='c' else 0.10)),int(q_*0.10)
cut=lambda P:{k:np.pad(v[ys.min():ys.max()+1,xs.min():xs.max()+1],((pt,pb),(pl,pr_))+((0,0),)*(v.ndim-2)) for k,v in P.items() if k.split('.')[0] in('Normal','Position','Depth','Material Index','Object Index','Combined')}
P,FAR=cut(P),cut(FAR); N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; M=np.round(P['Material Index.X']).astype(int); O=np.round(P['Object Index.X']).astype(int); H,W=Z.shape; solid=P['Combined'][...,3]>0.5; farm=FAR['Combined'][...,3]>0.5
mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; objs={}; [objs.setdefault(v.split('.')[0],[]).append(int(k)) for k,v in J['objs'].items()]; oname={i:k for k,v in objs.items() for i in v}; is_=lambda m:(M==mats[m])&solid if m in mats else np.zeros((H,W),bool); skb,nose,horn,bark=map(is_,('skb','nose','horn','bark')); eye=is_([k for k in mats if k.startswith('em')][0])
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_); yy,xx=np.nonzero(solid); pick=rs.choice(len(yy),4000); A_=[]; b_=[]
for i in pick: q=X[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+=[[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+=[u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
hc,ns=np.array(MT['head']),np.array(MT['nose']); hs=MT['hs']; px=np.linalg.norm(pr(hc+R*5)-pr(hc))/5; key=-0.55*R+0.72*U_+0.45*d; key/=np.linalg.norm(key); w_=np.maximum(G(skb.astype(np.float32),2.4),1e-3); Ns=np.stack([G(N[...,i]*skb,2.4)/w_ for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3); kl=Ns@key; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R); sh=N@key
INK=(9,8,18); GOLD,GOLD2,BLUE=(255,196,110),(190,120,70),(150,205,255); BODY,PALE={'a':(((9,20,40),(26,62,96),(96,164,190)),((84,142,168),(152,208,220),(236,252,252))),'b':(((18,16,50),(50,52,122),(124,136,212)),((112,120,192),(176,188,238),(242,246,255))),'c':(((16,22,34),(44,64,80),(122,154,156)),((104,126,126),(170,190,178),(240,242,224)))}[V]; HOOF=((8,8,18),(26,26,46),(92,100,136))
if HOW=='full': BODY,PALE=((10,16,36),(28,52,86),(84,134,172)),((118,150,172),(190,212,216),(252,250,238))
GHOST=np.array({'a':(0.62,0.92,1.0),'b':(0.76,0.84,1.0),'c':(0.72,0.92,0.92)}[V])
tl=np.array(MT['tail']); td=np.gradient(tl,axis=0); td/=np.linalg.norm(td,axis=1,keepdims=True); fw,HU=np.array(MT['face']),np.array(MT['up']); SD=np.cross(HU,fw); feet=np.array(MT['feet']); NK=np.array(MT['neck']); big=0.62 if V=='b' else 1.0; kn=min(q[2][2] for q in MT['legs'])
def region(p,o,nn): # which colours, which way the coat lies, how long it is, which goes on top
    k=oname.get(o,'bod')
    if k=='tl': i=int(np.argmin(np.linalg.norm(tl-p,axis=1))); return (PALE if nn[2]<0.25 else BODY),td[i]+np.array((-0.2,0,0)),4.4*big,1000+i
    e=(p-hc)/hs; b,h,y=float(e@fw),float(e@HU),float(e@SD)
    if k=='ear': inner=(nn@fw)>0.62; g=e/np.linalg.norm(e); return (PALE if inner else BODY),g+HU*0.15,(2.2 if inner else 1.7)*hs,500+(p@g)
    if k=='hed':
        t=p-ns; r=np.linalg.norm(t); ring=min(math.hypot((y-s*4.4)*1.05,h-0.6) for s in(-1,1))<4.5 and b>1.5 and abs(y)>1.9; chin=h<-4.0-0.16*max(0,b-6) and -2<b<11.5; muz=b>12.5 and h>-3.0; tuft=math.exp(-((h-7)/2.4)**2-((b+1)/3.4)**2-(y/2.6)**2); ck=math.exp(-((h+3.4)/2.6)**2)*math.exp(-((b+1.5)/3.2)**2)*(abs(y)>3.6)
        return (HOOF if muz and h<-1.0 and abs(y)<2.2 and b>15.5 else PALE if ring or chin else BODY),t/max(r,1e-3)+HU*1.5*tuft-HU*0.6*ck,(0.62+0.045*min(r/hs,15)+4.0*tuft+1.0*ck)*hs,300+r
    f=np.linalg.norm(feet-p,axis=1).min()
    if f<3.0*big+0.6 and p[2]-feet[np.linalg.norm(feet-p,axis=1).argmin()][2]<1.6: return HOOF,np.array((0.2,0,-1)),1.0*big,900
    leg=p[2]<(feet[np.linalg.norm(feet-p,axis=1).argmin()][2]+kn+4*big); a=NK[1]-NK[0]; ln=np.linalg.norm(a); a=a/ln; s=float((p-NK[0])@a)/ln; onneck=s>0.05 and np.linalg.norm((p-NK[0])-a*(p-NK[0])@a)<11*big; under=nn@np.array((0.75,0,-0.66))
    if onneck and not leg: mane=under>0.25 and V=='a'; return (PALE if under>0.62 else BODY),(np.array((0.25,0.1*np.sign(p[1]),-1.0)) if mane else -a+np.array((0,0,-0.25))),(6.4 if mane else 2.2)*big,220+p[2]*(-1 if not mane else 1)
    if leg: return BODY,np.array((-0.10,0,-1.0)),1.35*big,100-p[2]
    rump=np.linalg.norm(p-tl[0])<8.5*big and nn[0]<-0.1; belly=nn[2]<-0.42 and abs(p[1])<4.6*big and abs(p[0])<13*big; return (PALE if rump or belly else BODY),np.array((-1.0,0.08*np.sign(p[1]),-0.55)),(3.5 if rump else 2.3)*big,200-p[0]*0.5
kl=kl-np.maximum(kl-0.70,0)*np.isin(O,objs['hed'])*np.clip((-(X-hc)@HU/hs-1.9)/1.6,0,1)*np.clip(((X-hc)@fw/hs-6.0)/3.5,0,1) # the chin stays in shadow
near=np.where(solid,Z,1e6); T=[]; step=max(7,int(px*0.52*(0.8 if V=='b' else 1)))
for gy in range(0,H,step):
    for gx in range(0,W,step):
        x,y=int(gx+rs.uniform(0,step)),int(gy+rs.uniform(0,step))
        if x>=W or y>=H or not skb[y,x]: continue
        p,nn,o=X[y,x],Ns[y,x],O[y,x]; pal,t,L,order=region(p,o,nn); t=t/np.linalg.norm(t); t=t-nn*(t@nn)+nn*(0.26 if L>3.4*big else 0.09); L*=px*rs.uniform(0.75,1.25); v=np.array((t@R,-(t@U_)))*L; l=float(np.hypot(*v))
        if l<4: continue
        if any(0<=b<H and 0<=a<W and (near[b,a]<near[y,x]-0.02 or eye[b,a] or nose[b,a]) for a,b in((int(x+v[0]*s),int(y+v[1]*s)) for s in(0.35,0.7,1.0))): v*=0.3; l*=0.3
        hd_=300<=order<400; k=kl[y,x]+rs.normal()*(0.025 if hd_ else 0.07); e,lf=edge[y,x]+rs.normal()*0.04,left[y,x]; col=pal[2] if k>0.88 else pal[1] if k>0.42 else pal[0]
        if HOW=='full' and pal is BODY and not hd_ and e>0.70 and lf>0.40: col=GOLD if e>0.80 else GOLD2
        elif pal is BODY and not hd_: col=BLUE if e>0.70 and abs(lf)>0.40 else col
        j_=1+rs.normal()*0.05; T.append((order,-near[y,x],x,y,v,l,tuple(min(255,max(0,q_*j_)) for q_ in col),pal))
zq=np.array([t[1] for t in T]); zb=np.round((zq-zq.min())/0.06); T=[T[i] for i in np.lexsort((-np.array([t[0] for t in T]),zb))]; print(n,(W,H),'px',round(px,1),len(T),'tufts')
base=np.zeros((H,W,4),np.uint8); base[...,:3]=np.where((kl>0.88)[...,None],BODY[2],np.where((kl>0.42)[...,None],BODY[1],BODY[0])); base[...,3]=skb*255; base[~skb]=0; base=np.ascontiguousarray(base); Q=np.linspace(0,1,9)[:,None]; qd=lambda a,b,c:(1-Q)**2*a+2*Q*(1-Q)*b+Q*Q*c; fx=lambda p:np.round(np.asarray(p)*16).astype(np.int32)
def tuft(x,y,v,l,col,ink):
    a=np.array((x,y),float); u=v/l; m=np.array((-u[1],u[0])); b=rs.uniform(-0.2,0.2); w=l*0.18; e=a+v+m*b*l*0.6; h=a+v*0.45-m*b*l*0.1; s=a-u*l*0.30; cv2.fillPoly(base,[fx(np.r_[qd(s,h+m*w*1.7,e),qd(e,h-m*w*1.6,s)])],(*map(int,col),255),cv2.LINE_AA,4)
    if ink: k_=max(0.9,min(2.4,l*0.028)); A2=qd(s+(e-s)*0.15-m*w*0.9,h-m*w*1.15,e); t_=np.sin(np.linspace(0.15,1,9)*math.pi)[:,None]*k_; cv2.fillPoly(base,[fx(np.r_[A2+m*t_,(A2-m*t_)[::-1]])],(*INK,255),cv2.LINE_AA,4)
for _o,_,x,y,v,l,col,pal in T: tuft(x,y,v,l,col,rs.random()<(0.05 if 300<=_o<400 else 0.16 if pal is BODY else 0.12))
A=base.astype(np.float32)/255; C,a=A[...,:3].copy(),A[...,3].copy(); ink=np.array(INK)/255; Y,XX=np.mgrid[0:H,0:W].astype(np.float32); halo=np.zeros((H,W,3),np.float32)
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(2*zz-np.roll(zz,-1,1)-np.roll(zz,1,1)),np.abs(2*zz-np.roll(zz,-1,0)-np.roll(zz,1,0))); near_=lambda k:maximum_filter(np.isin(O,objs.get(k,[])).astype(np.uint8),9)>0; ln=(jump>0.035)&solid&(maximum_filter((~solid).astype(np.uint8),7)==0)&skb&~(near_('hed')&near_('ear')); lnf=G(maximum_filter(ln.astype(np.float32),5),0.9); C=C*(1-0.85*lnf[...,None])+ink*0.85*lnf[...,None]
def over(col,m): global C,a; m=np.clip(m,0,1)[...,None]; C=C*(1-m)+np.asarray(col)*m; a=np.maximum(a,m[...,0])
def put(m,col,r=7): over(ink,G(maximum_filter(m.astype(np.float32),r),0.8)); over(col,G(m.astype(np.float32),0.7))
def poly(pts): b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(pts)],255,cv2.LINE_AA,4); return b.astype(np.float32)/255
def shape(P2,w,taper=True): P2=np.asarray(P2,float); t=np.linspace(0,1,len(P2)); u=np.linspace(0,1,40); Pq=np.c_[np.interp(u,t,P2[:,0]),np.interp(u,t,P2[:,1])]; g=np.gradient(Pq,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; ww=(w/2*(np.sin(np.clip(u*0.9+0.1,0,1)*math.pi)**0.6 if taper else np.ones(40)))[:,None]; return np.r_[Pq+m*ww,(Pq-m*ww)[::-1]]
def stroke(P2,w,col,taper=True): over(np.array(col)/255,poly(shape(P2,w,taper)))
def tone(k,*st):
    k=G(np.where(np.isfinite(k),k,0).astype(np.float32),1.2); o=np.ones((H,W,3))*np.array(st[0])/255
    for t,c in zip(st[1::2],st[2::2]): m=np.clip((k-t)/0.05+0.5,0,1)[...,None]; o=o*(1-m)+np.array(c)/255*m
    return o
RUST=((206,98,44),(170,66,42),(232,146,62),(120,52,66),(92,70,132))
def leaf(q,v,c): m=np.array((-v[1],v[0])); f=lambda s:np.r_[qd(q,q+v*0.42+m*0.40*s,q+v),qd(q+v,q+v*0.42-m*0.40*s,q)]; o1=f(1.0); l=np.hypot(*v); o1=(o1-o1.mean(0))*(1+px*0.62/l)+o1.mean(0); over(ink,poly(o1)); c=np.array(c)/255; over(c,poly(f(1))); s=1 if m[1]<0 else -1; over(np.minimum(c*1.28+0.04,1),poly(np.r_[qd(q,q+v*0.42+m*0.40*s,q+v),qd(q+v,q+v*0.5,q)])); stroke([q,q+v*0.45+m*0.03,q+v*0.88],px*0.17,INK)
nh=key*0.6+d*0.6; put(nose,tone(np.where(nose,N@(nh/np.linalg.norm(nh)),0),(14,10,24),0.80,(44,38,66),0.955,(210,218,255)))
for m in MT['mouth']: stroke(pr(m),px*0.55*hs,INK)
if horn.any(): put(horn,tone(np.where(horn,sh,0),*({'a':((62,108,134),0.12,(134,188,204),0.60,(232,250,250)) if HOW!='full' else ((92,80,90),0.12,(178,160,150),0.60,(250,238,214))}.get(V,((70,66,110),0.12,(140,140,190),0.60,(220,224,250))))),5); bl=(jump>0.014)&horn; over(ink,G(maximum_filter(bl.astype(np.float32),3),0.7)*0.8)
if bark.any(): gr=G(rs.normal(size=(H,W)).astype(np.float32),(px*0.35,1.0)); gr/=gr.std(); put(bark,tone(np.where(bark,sh+0.13*gr,0),(44,34,50),0.10,(112,94,104),0.58,(202,186,178)),5); bl=(jump>0.012)&bark; over(ink,G(maximum_filter(bl.astype(np.float32),3),0.7)*0.8)
# ---- the eyes
lab,k=label(eye); E=[]; gl=np.zeros((H,W),np.float32)
for i in range(1,k+1):
    m=lab==i
    if m.sum()<120: continue
    ye,xe=np.nonzero(m); q0,q1=np.percentile(xe,(1,99)),np.percentile(ye,(1,99)); E.append((q0.mean(),q1.mean(),np.ptp(q0)/2*1.06,np.ptp(q1)/2*1.06))
E.sort(key=lambda e:-e[2]*e[3]); E=sorted(E[:2]); IR={'a':((0.20,0.46,0.62),(0.80,0.97,1.0)),'b':((0.13,0.16,0.50),(0.52,0.72,1.0)),'c':((0.62,0.34,0.08),(1.0,0.88,0.46))}[V]; LID={'a':(-0.30,0.06),'b':(-0.95,0.0),'c':(-0.50,-0.24)}[V]; pw,ph={'a':(0.54,0.64),'b':(0.66,0.76),'c':(0.56,0.66)}[V]; gx,gy={'a':(0.08,0.06),'b':(0.06,0.02),'c':(0.06,0.14)}[V]
for j,(cx,cy,rx,ry) in enumerate(E):
    til=(-0.14 if j==0 else 0.14); ca,sa=math.cos(til),math.sin(til); u=((XX-cx)*ca+(Y-cy)*sa)/rx; v=(-(XX-cx)*sa+(Y-cy)*ca)/ry; r=np.hypot(u,v); aa=1.2/min(rx,ry); ins=np.clip((1-r)/aa,0,1); lid,sl=LID; lv=lid+sl*u*(1 if j==0 else -1); cut_=np.clip((v-lv)/aa*0.8,0,1); vis=ins*cut_
    s=-1 if j==0 else 1; [stroke([(cx+s*rx*math.cos(q)*0.98,cy-ry*math.sin(q)*0.98),(cx+s*rx*(math.cos(q)*1.22+0.05),cy-ry*(math.sin(q)*1.20)),(cx+s*rx*(math.cos(q)*1.36+0.16),cy-ry*(math.sin(q)*1.36+0.16))],px*0.85*hs,INK) for q in((0.30,0.62,0.95) if V!='a' else (0.35,0.70))] # lashes
    over(ink,np.clip((1.15-np.hypot(u,(v+0.06)))/aa,0,1)); t=np.clip((v+0.9)/1.8,0,1)[...,None]; iris=np.array(IR[0])*(1-t)+np.array(IR[1])*t; iris=np.where((r>0.86)[...,None],iris*0.62,iris); iris=np.where(((v>0.46)&(r<0.82)&(r>0.56))[...,None],np.minimum(iris*1.12+0.08,1),iris); over(iris,vis); pk=np.clip((1-np.hypot((u-gx)/pw,(v-gy)/ph))/aa*0.45,0,1)*vis; over((0.03,0.03,0.09),pk); over(np.array(IR[0])*0.9+0.05,np.clip((1-np.hypot((u-gx)/(pw*0.66),(v-gy-ph*0.44)/(ph*0.36)))/aa*0.3,0,1)*vis*0.8)
    over((1,1,1),np.clip((1-np.hypot((u-gx+0.24)/0.25,(v-gy+0.26)/0.27))/aa*0.25,0,1)*vis); over((1,1,1),np.clip((1-np.hypot((u-gx-0.25)/0.12,(v-gy-0.30)/0.13))/aa*0.12,0,1)*vis); over((0.01,0.01,0.05),vis*np.clip((0.24-(v-lv))/0.24,0,1)*0.40*(lid>-0.9)); gl+=vis
    if lid>-0.9: over(np.array(BODY[1])/255,ins*np.clip(-(v-lv-0.02)/aa*0.8,0,1)); over(ink,np.clip(1-np.abs(v-lv)/0.11,0,1)*ins)
if V!='a': [stroke(pr(b),px*0.8*hs,PALE[1]) for b in MT['brow']]
if V=='c': # the last leaves
    for p_,g_ in [MT['tips'][i] for i in rs.permutation(len(MT['tips']))[:13]]: g=np.array(g_)+rs.normal(size=3)*0.6; v=np.array((g@R,-(g@U_))); v=v/max(np.hypot(*v),1e-3)*px*rs.uniform(4.2,6.4); leaf(pr(np.array(p_)),v,RUST[rs.integers(4)])
# ---- fading
a=np.clip(a,0,1); o_=np.clip(G(maximum_filter(a,7),0.8)*1.15,0,1); af=np.maximum(a,o_); outl=o_.copy(); C=C*np.clip(a,0,1)[...,None]+ink*(1-np.clip(a,0,1)[...,None]); ii=distance_transform_edt(~solid,return_distances=False,return_indices=True); xw,zw=X[...,0][ii[0],ii[1]],X[...,2][ii[0],ii[1]]; on=O[ii[0],ii[1]]; hd=np.isin(on,sum((objs.get(k,[]) for k in('hed','ear','hrn','Sphere')),[])); nz=G(rs.normal(size=(H,W)).astype(np.float32),px*2.0); nz/=nz.std(); hd=np.clip(G(hd.astype(np.float32),px*2.0),0,1)
if V=='a': f=0.05+0.75*sm(74,101,zw+nz*1.2+0.12*(xw-20)) if n!='deerd' else 0.05+0.75*sm(30,56,xw+nz*1.2); f=np.maximum(f,hd*0.86); f=np.where(np.isin(on,objs['hrn']),0.55,f); f=np.ones_like(f) if HOW=='full' else f
elif V=='b': low=np.minimum.reduce([sm(1.0,17.0,zw+nz*0.8)]); f=0.06+0.94*low
else: f=np.maximum(sm(-32,13,xw+nz*2.4+0.10*(zw-50)),hd)
f=G(f.astype(np.float32),px*0.3); ghost=1-f; lum=C.max(-1); C=C*f[...,None]+(C*0.60+GHOST*0.40)*ghost[...,None]; af=af*(f+(0.09+0.36*np.clip(lum-0.08,0,1))*ghost); ed=np.clip((maximum_filter(outl,3)-G(outl,px*0.42))*2.6,0,1)*np.clip(ghost*2.4-0.15,0,1)*(outl>0.2); C=C*(1-ed[...,None])+np.minimum(GHOST*1.12,1)*ed[...,None]; af=np.maximum(af,ed*0.72)
fe=farm&solid&(Z<FAR['Depth.Z']-0.004); fr=G((maximum_filter(farm.astype(np.float32),5)-farm.astype(np.float32)),0.9)*G(maximum_filter(fe.astype(np.float32),7),2)*ghost*(outl>0.4); fi=G(fe.astype(np.float32),1.2)*ghost; af=np.maximum(af,af+fi*0.09); C=C*(1-0.75*fr[...,None])+GHOST*0.75*fr[...,None]; af=np.maximum(af,fr*0.5) # the legs on the far side show through
def light(cx,cy,r,k,col=(1.0,0.86,0.55)): global C,af; q=np.hypot(XX-cx,Y-cy)/r; halo[:]+=(np.exp(-(q/2.6)**2)*0.55*k)[...,None]*np.array(col); m=np.clip((1-q)*r/1.5,0,1)[...,None]*k; C=C*(1-m)+np.array((1.0,0.98,0.90))*m; af=np.maximum(af,m[...,0])
def flake(q,v,w,col,al): global C,af; m=np.array((-v[1],v[0]))/max(np.hypot(*v),1e-3)*w; b=poly(np.r_[qd(q-v,q+m*1.7,q+v),qd(q+v,q-m*1.7,q-v)])*al; C=C*(1-b[...,None])+np.asarray(col)*b[...,None]; af=np.maximum(af,b)
if V=='a' and not HOW: # three lights left, out of twelve; the others have only a wisp of smoke
    tips=[pr(p) for p,_ in MT['tips']]; lit={1,4,9}
    for i,q in enumerate(tips):
        if i in lit: light(q[0],q[1]-px*0.6,px*1.5,1.0); [light(q[0]+rs.normal()*px*3,q[1]-px*rs.uniform(3,9),px*0.35,0.8) for _ in range(3)]
        else: z=np.linspace(0,1,14); P2=np.c_[q[0]+np.sin(z*5+i)*px*1.3*z,q[1]-z*px*rs.uniform(6,10)]; b=G(poly(shape(P2,px*0.9)),1.2)*0.42; C=C*(1-b[...,None])+GHOST*b[...,None]; af=np.maximum(af,b)
if V=='b': # its spots are holes, right through to the trees
    body=np.isin(O,objs['bod'])&solid&(X[...,2]>27); cand=np.argwhere(body); S_=[]
    for i in rs.permutation(len(cand))[:9000]:
        y,x=cand[i]; p=X[y,x]; nn=Ns[y,x]
        if nn[2]<-0.05 or edge[y,x]>0.60 or p[0]>13.5: continue
        r=(0.62+1.35*rs.random()**1.6)*(1.1 if nn[2]>0.3 else 0.9)
        if any(math.hypot(x-q[0],y-q[1])<px*(q[2]+r+0.95) for q in S_): continue
        S_.append((x,y,r,nn))
    hole=np.zeros((H,W),np.float32); rim=hole.copy()
    for x,y,r,nn in S_[:34]: k_=max(0.45,float(nn@d)); an=math.atan2(-(nn@U_),nn@R); u=(XX-x)*math.cos(an)+(Y-y)*math.sin(an); v=-(XX-x)*math.sin(an)+(Y-y)*math.cos(an); q=np.hypot(u/k_,v)/(px*r)+0.05*np.sin(np.arctan2(v,u)*3+x); hole=np.maximum(hole,np.clip((1-q)*px*r/1.4,0,1)); rim=np.maximum(rim,np.clip((1.0+0.30/r-q)*px*r/1.6,0,1))
    rm=np.clip(rim-hole,0,1); C=C*(1-rm[...,None]*0.9)+np.array((0.10,0.10,0.26))*rm[...,None]*0.9; hl=np.clip(G(hole,px*0.7)*1.5-hole,0,1); C=1-(1-C)*(1-(hl*0.75)[...,None]*np.array((0.62,0.76,1.0))); lip=np.clip(hole-np.roll(hole,-max(2,int(px*0.24)),0),0,1); C=C*(1-hole[...,None])+np.array((0.74,0.84,1.0))*hole[...,None]; af=af*(1-hole)+hole*(0.20+0.62*lip); halo+=(G(hole,px*1.4)*0.50)[...,None]*np.array((0.55,0.70,1.0)) # the night shines through, brightest on the lower lip
    for _ in range(34): x,y,r,_n=S_[rs.integers(min(34,len(S_)))]; q=np.array((x,y),float)+np.array((-abs(rs.normal())*3.5,-abs(rs.normal())*7-2))*px; flake(q,np.array((0.2,-1.0))*px*rs.uniform(0.25,0.7),px*rs.uniform(0.15,0.3),(0.88,0.94,1.0),rs.uniform(0.4,0.9))
if V=='c': # a loose thread, and the wind has found it
    cand=np.argwhere((ghost>0.12)&(ghost<0.97)&solid&(hd<0.1)); cols=[np.array(c)/255 for c in((64,112,124),(132,186,184),(206,232,220),(34,56,76))]
    for i in range(86):
        y,x=cand[rs.integers(len(cand))]; g=ghost[y,x]; ln_=px*rs.uniform(14,46)*(0.45+0.75*g); z=np.linspace(0,1,40); ph=0.9*math.sin(y/(px*9.0))+rs.normal()*0.35; rise=rs.uniform(0.05,0.34); P2=np.c_[x-z*ln_,y-z*ln_*rise+(np.sin(z*rs.uniform(5.4,7.4)+ph)-math.sin(ph))*px*rs.uniform(2.6,5.6)*z**0.8]; al_=rs.uniform(0.60,1.0); w0=px*rs.uniform(0.5,2.3); sh_=poly(shape(P2,w0)); fade=np.clip(1-(x-XX)/ln_,0,1)**0.7*al_; b=sh_*fade; ob=np.clip(G(poly(shape(P2,w0+px*0.45)),0.7),0,1)*fade*0.55; C=C*(1-ob[...,None])+ink*ob[...,None]; af=np.maximum(af,ob); col=cols[rs.choice(4,p=(0.34,0.30,0.22,0.14))]; C=C*(1-b[...,None])+col*b[...,None]; af=np.maximum(af,b)
    for i in range(120): y,x=cand[rs.integers(len(cand))]; g=ghost[y,x]; q=np.array((x,y),float)+np.array((-abs(rs.normal())*20,-abs(rs.normal())*8+rs.normal()*3))*px*g; s_=px*rs.uniform(0.3,1.1); flake(q,np.array((-1.0,-0.30+rs.normal()*0.5))*s_*rs.uniform(0.8,1.9),s_*0.55,cols[rs.integers(3)] if rs.random()<0.7 else GHOST,rs.uniform(0.35,0.9))
    keepA=a.copy(); a=np.zeros_like(a); C0=C.copy()
    for i in range(9): y,x=cand[rs.integers(len(cand))]; q=np.array((x-px*rs.uniform(6,40),y-px*rs.uniform(-4,16))); an=rs.uniform(2.4,4.2); leaf(q,np.array((math.cos(an),math.sin(an)))*px*rs.uniform(3.2,5.2),RUST[rs.integers(4)])
    af=np.maximum(af,a); a=np.maximum(a,keepA)
ey=np.array(IR[1])*np.array({'a':(0.6,0.9,1.0),'b':(0.6,0.8,1.0),'c':(1.0,0.75,0.4)}[V]); halo+=(G(gl,px*0.8)*0.30+G(gl,px*2.2)*0.40)[...,None]*ey; rimh=np.clip(G((outl>0.4).astype(np.float32),px*1.4)-G((outl>0.4).astype(np.float32),px*0.25)*0.92,0,1)*ghost; halo+=rimh[...,None]*np.array((0.24,0.44,0.95))*0.55; keep=1-np.clip(gl,0,1)[...,None]*0.9; C=1-(1-C)*(1-np.clip(halo*0.22*keep,0,0.8))
if HOW:
    os.makedirs(W_+'nim/anime/rig',exist_ok=True); OP=W_+'nim/anime/rig/'+OUT; Image.fromarray((np.dstack([C,af]).clip(0,1)*255).astype(np.uint8)).save(OP+'.png'); nr=lambda q:q[ii[0],ii[1]]; fc=pr(hc+fw*8); a0,b0=NK; ax=(b0-a0)/np.linalg.norm(b0-a0); s_=((X-a0)@ax)/np.linalg.norm(b0-a0); nk=np.clip((s_-0.42)/0.62,0,1)*(np.linalg.norm((X-a0)-((X-a0)@ax)[...,None]*ax,axis=-1)<13)*(np.isin(O,objs['bod'])); top=np.isin(O,sum((objs.get(k,[]) for k in('hed','ear','hrn','Sphere')),[])); hd2=np.maximum(top,nk*nk*(3-2*nk)); er=np.isin(O,objs.get('ear',[])); hh=er*np.clip((np.linalg.norm(X-hc,axis=-1)/hs-9)/12,0,1)*0.13+np.isin(O,objs['tl'])*0.30; face_=np.clip(1-((XX-fc[0])/(px*17*hs))**2-((Y-fc[1])/(px*14*hs))**2,0,1)*np.isin(O,objs['hed']+objs['ear'])
    q8=lambda q,b:Image.fromarray((np.clip(G(nr(q.astype(np.float32)).astype(np.float32),b),0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR); z=np.zeros((H,W),np.float32); Image.merge('RGB',[q8(hh,5),q8(z,1),q8(face_,4)]).save(OP+'-map.png'); Image.merge('RGB',[q8(hd2,px*0.6),q8(z,1),q8(z,1)]).save(OP+'-bone.png')
    info={'w':W,'h':H,'px':float(px),'head':[float(v) for v in pr(NK[0]+(NK[1]-NK[0])*0.72)],'nose':[float(v) for v in pr(ns)],'foot':[float(pr((-2,0,0))[0]),float(max(pr(f_)[1] for f_ in feet)+1.5*px)],'torso':[float(v) for v in pr((-2,0,30))],'tips':[[float(v) for v in pr(p)] for p,_ in MT['tips']],'eyes':[[float(z_) for z_ in(*e,(-0.14 if j==0 else 0.14))] for j,e in enumerate(E)],'withers':[float(v) for v in pr((0,0,76))]}; json.dump(info,open(OP+'.json','w')); print(OUT,(W,H),{k:np.round(v,1).tolist() for k,v in info.items()}); sys.exit()
Image.fromarray((np.dstack([C,af]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/%s.png'%n); hm=np.clip(halo.max(-1),0,1); Image.fromarray((np.dstack([halo/np.maximum(hm,1e-3)[...,None],hm*0.8]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/%s-glow.png'%n); json.dump({'px':float(px),'w':W,'h':H,'foot':float(max(pr(f_)[1] for f_ in feet)+1.5*px)},open(W_+'nim/anime/%s.json'%n,'w'))
