import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
# Ink creatures from 3D shapes: fur and feathers as layered brush tufts, eyes and props painted on top, joints baked for the game.
# brush.py <soota|sootd|soote|sootf|hush> <full|part,part|-part>  (a leading minus = everything but). Writes rig/<name>[-layer].png, maps and a json of useful points.
import sys, json, math, os, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, label, distance_transform_edt
from scipy.interpolate import CubicSpline
S=W; name,LAY,OUT=sys.argv[1],sys.argv[2],sys.argv[3]; PAD=int(sys.argv[4]) if len(sys.argv)>4 else 70; OWL=name=='hush'; V='h' if OWL else name[-1]; rs=np.random.default_rng(7); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def load(p):
    P={}
    for q in OpenEXR.File(p).parts:
        for k,c in q.channels.items(): P[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
    return P
base_=S+'b3d/lines/%s.exr'%name; F0=load(base_); J=json.load(open(base_+'.json')); MT=json.load(open(base_+'.cub.json')); ys,xs=np.nonzero(F0['Combined'][...,3]>0.1); hh,ww=F0['Depth.Z'].shape; y0,y1,x0,x1=max(0,ys.min()-PAD),min(hh,ys.max()+PAD),max(0,xs.min()-PAD),min(ww,xs.max()+PAD); cut=lambda P:{k:v[y0:y1,x0:x1] for k,v in P.items()}
F0=cut(F0); P=F0 if LAY=='full' else cut(load(S+'b3d/lines/%s%s.exr'%(name,LAY)))
un=lambda P:(np.stack([P['Normal.'+c] for c in 'XYZ'],-1),np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100,P['Depth.Z'],np.round(P['Material Index.X']).astype(int),np.round(P['Object Index.X']).astype(int),P['Combined'][...,3]>0.5)
N,X,Z,M,O,solid=un(P); X0,s0=un(F0)[1],un(F0)[5]; H,W=Z.shape
mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; objs={}; [objs.setdefault(v.split('.')[0],[]).append(int(k)) for k,v in J['objs'].items()]; oname={i:k for k,v in objs.items() for i in v}; is_=lambda m:(M==mats[m]) if m in mats else np.zeros((H,W),bool); skb,eye,nose,horn=is_('skb'),is_([k for k in mats if k.startswith('em')][0]),is_('nose'),is_('horn')
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_)
yy,xx=np.nonzero(s0); pk=rs.choice(len(yy),4000); A_=[]; b_=[]
for i in pk: q=X0[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+=[[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+=[u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
hc=np.array(MT['head'],float); px=np.linalg.norm(pr(hc+R*5)-pr(hc))/5
key=-0.55*R+0.72*U_+0.45*d; key/=np.linalg.norm(key); w_=np.maximum(G(skb.astype(np.float32),3),1e-3); Ns=np.stack([G(N[...,i]*skb,3)/w_ for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3); kl=Ns@key; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R)
INK=(9,6,16); BODY=((15,11,31),(37,28,72),(74,56,136)) if not OWL else ((11,10,32),(26,27,76),(56,62,146)); PALE=((104,86,164),(162,140,212),(218,204,246)) if not OWL else ((64,70,150),(122,132,206),(202,212,250)); EMB=((150,36,22),(232,104,28),(255,208,96)); GOLD,GOLD2,BLUE=(255,170,50),(204,100,30),(130,160,255)
if OWL: wing={k:np.array(MT[k],float) for k in('wa','wb')}; beak=np.array(MT['beak'],float); ec=np.array(MT['eyes'],float)
else:
    tl=np.array(MT['tails']['tl']); td=np.gradient(tl,axis=0); td/=np.maximum(np.linalg.norm(td,axis=1,keepdims=True),1e-6); ns=np.array(MT['nose']); fw=(ns-hc)/np.linalg.norm(ns-hc); HU=np.array((0,0,1.))-fw*fw[2]; HU/=np.linalg.norm(HU); HS=np.cross(HU,fw); feet=np.array(MT['feet'])
EM=0.64 if V=='e' else 0.80
def region(p,o,nn): # palette, which way it grows, how long, which row it belongs to, how wide
    k=oname.get(o,'bod')
    if OWL:
        if k in wing:
            s=-1 if k=='wa' else 1; a=wing[k]; t=np.clip((p[1]*s-8)/39,0,1); low=nn[2]<0.30+rs.normal()*0.15; fl=np.array((-0.35,s*(0.15+0.95*t),-1.0+0.55*t))
            return BODY,fl,((15.5-3.0*t+rs.uniform(-1.5,1.5)) if low else 5.2),(500+t*40 if low else 100-(p[2]-a[0][2])*0.5),(0.10 if low else 0.17)
        if k=='tuf': return (PALE if nn[0]>0.75 and rs.random()<0.4 else BODY),np.array((-0.2,0.45*np.sign(p[1]),1.0)),3.4,300+p[2],0.19
        e=ec[0 if p[1]<0 else 1]; r=np.linalg.norm((p-e)[1:]); 
        if p[0]>5 and p[2]>33 and r<9.5: ring=r>7.0; return (PALE if ring or (abs(p[1])<2.2 and p[2]>44) else BODY),(p-e)*np.array((0,1,1))/max(r,1e-3)+np.array((0,0,-0.1)),(2.6 if ring else 1.7),200+r,0.2
        chest=nn[0]>0.35 and 8<p[2]<33; bar=math.sin(p[2]*1.25+0.5*math.sin(p[1]*0.9))>0.15; tail=p[2]<12 and p[0]<-4; return (PALE if chest and bar else BODY),np.array((-0.25,0.1*np.sign(p[1]),-1.0)),(8.5 if tail else 4.0),100-p[2],(0.13 if tail else 0.21)
    if k=='tl':
        i=int(np.argmin(np.linalg.norm(tl-p,axis=1))); u=i/(len(tl)-1); return (EMB if u>EM+rs.normal()*0.035 else BODY),td[i],5.2,1000+u*100,0.19
    if k=='ear': inner=(nn@fw)>0.72; e=p-hc; e=e/np.linalg.norm(e); return (PALE if inner else BODY),e+np.array((0,0,0.5)),(2.0 if inner else 1.7)+1.2*(np.linalg.norm(p-hc)>20),500+(p@e),0.19
    if k=='hed':
        t=p-ns; r=np.linalg.norm(t); b=float((p-hc)@fw); h=float((p-hc)@HU); y_=float((p-hc)@HS); sd=abs(y_); mask=h<-2.6+0.10*max(0,b-6) and b>-3.5; bridge=b>7.5 and h<-0.9 and sd>1.0; ck=math.exp(-((h+3.6)/2.8)**2)*math.exp(-((b-0.5)/3.6)**2)*(sd>4); crown=math.exp(-((h-10)/3)**2-(b/4)**2-(y_/3)**2); t=t/max(r,1e-3)+HS*np.sign(y_)*0.9*ck-HU*0.5*ck+HU*1.4*crown
        return (PALE if mask or bridge else BODY),t,0.85+0.08*min(r,14)+3.6*ck+1.8*crown,300+r,0.19
    near=np.linalg.norm(feet-p,axis=1).min()<(3.4 if V=='d' else 3.6)
    if V=='d': chest=nn[2]<-0.35 and p[0]>0; f=np.array((-1.0,0.12*np.sign(p[1]),-0.30)); f=f if not near else np.array((0.5*np.sign(p[0]),0,-0.4)); return (PALE if chest else BODY),f,(1.3 if near else 2.9),200-p[0],0.19
    chest=nn@np.array((0.9,0,0.1))>0.55 and abs(p[1])<4.2 and p[2]>8.5; return (PALE if chest else BODY),np.array((-0.35+0.75*chest,0.25*np.sign(p[1]),-1.0)),(3.7 if chest else 1.2 if near else 2.5),100-p[2],0.19
near=np.where(solid,Z,1e6); T=[]; step=max(9,int(px*(0.42 if not OWL else 0.62)))
for gy in range(0,H,step):
    for gx in range(0,W,step):
        x,y=int(gx+rs.uniform(0,step)),int(gy+rs.uniform(0,step))
        if x>=W or y>=H or not skb[y,x]: continue
        p,nn,o=X[y,x],Ns[y,x],O[y,x]; pal,t,L,order,wd=region(p,o,nn); t=t/np.linalg.norm(t); t=t-nn*(t@nn)*(0.6 if OWL else 1)+nn*(0.15 if L>10 else 0.42); L*=px*rs.uniform(0.75,1.25); v=np.array((t@R,-(t@U_)))*L; l=float(np.hypot(*v))
        if l<4: continue
        if any(0<=b<H and 0<=a<W and (near[b,a]<near[y,x]-0.018 or eye[b,a] or nose[b,a] or horn[b,a]) for a,b in((int(x+v[0]*s),int(y+v[1]*s)) for s in(0.35,0.7,1.0))): v*=0.3; l*=0.3
        k=kl[y,x]+rs.normal()*0.07; e,lf=edge[y,x],left[y,x]; col=pal[2] if k>0.88 else pal[1] if k>0.46 else pal[0]
        if L>10*px*0.75 and OWL: col=pal[2] if rs.random()<0.10 else pal[1] if rs.random()<0.42 else pal[0]
        if pal is BODY: col=(GOLD if e>0.80 else GOLD2) if e>0.68 and lf>0.40 and not OWL else BLUE if e>0.70 and (lf<-0.40 or (OWL and lf>0.4)) else col
        T.append((order,-near[y,x],x,y,v,l,col,pal,wd))
zq=np.array([t[1] for t in T]); zb=np.round((zq-zq.min())/(0.045 if not OWL else 0.09)); wingish=np.array([500<=t[0]<=540 and OWL for t in T]); zb=np.where(wingish,-1,zb); T=[T[i] for i in np.lexsort((-np.array([t[0] for t in T]),zb))]
base=np.zeros((H,W,4),np.uint8); lv=np.where((kl>0.88)[...,None],BODY[2],np.where((kl>0.46)[...,None],BODY[1],BODY[0])); base[...,:3]=lv; base[...,3]=skb*255; base[~skb]=0; base=np.ascontiguousarray(base); Q=np.linspace(0,1,9)[:,None]; qd=lambda a,b,c:(1-Q)**2*a+2*Q*(1-Q)*b+Q*Q*c; fx=lambda p:np.round(p*16).astype(np.int32)
def tuft(x,y,v,l,col,ink,wd):
    a=np.array((x,y),float); u=v/l; m=np.array((-u[1],u[0])); long=wd<0.12; b=rs.uniform(-0.25,0.25)*(0.4 if long else 1); w=l*wd; e=a+v+m*b*l*0.6; h=a+v*(0.62 if long else 0.45)-m*b*l*0.1; s=a-u*l*(0.05 if long else 0.30); cv2.fillPoly(base,[fx(np.r_[qd(s,h+m*w*1.7,e),qd(e,h-m*w*1.6,s)])],(*map(int,col),255),cv2.LINE_AA,4)
    if ink: k_=max(0.9,min(2.4,l*0.028)); A2=qd(s+(e-s)*0.15-m*w*0.8,h-m*w*1.3,e); t_=np.sin(np.linspace(0.15,1,9)*math.pi)[:,None]*k_; cv2.fillPoly(base,[fx(np.r_[A2+m*t_,(A2-m*t_)[::-1]])],(*INK,255),cv2.LINE_AA,4)
for _,_,x,y,v,l,col,pal,wd in T: tuft(x,y,v,l,col,wd<0.12 or rs.random()<(0.20 if pal is BODY else 0.13),wd)
A=base.astype(np.float32)/255; C,a=A[...,:3].copy(),A[...,3].copy(); ink=np.array(INK)/255
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(2*zz-np.roll(zz,-1,1)-np.roll(zz,1,1)),np.abs(2*zz-np.roll(zz,-1,0)-np.roll(zz,1,0))); ln=(jump>0.016)&solid&(maximum_filter((~solid).astype(np.uint8),9)==0); grp=np.zeros((H,W),np.int32); [grp.__setitem__(np.isin(O,ids),{'hed':1,'ear':1,'bod':2,'tl':3,'tuf':2}.get(k_,6)) for k_,ids in objs.items()]; ln&=(maximum_filter(grp,7)!=-maximum_filter(-grp,7))|(jump>0.06); ln=G(maximum_filter(ln.astype(np.float32),5),0.9); C=C*(1-0.9*ln[...,None])+ink*0.9*ln[...,None]; a=np.maximum(a,ln)
Y,XX=np.mgrid[0:H,0:W].astype(np.float32); sh=N@key
def over(col,m): global C,a; m=np.clip(m,0,1)[...,None]; C=C*(1-m)+np.asarray(col)*m; a=np.maximum(a,m[...,0])
def put(m,col,r=7): over(ink,G(maximum_filter(m.astype(np.float32),r),0.8)); over(col,G(m.astype(np.float32),0.7))
def poly2(P2): b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(np.asarray(P2,float))],255,cv2.LINE_AA,4); return b.astype(np.float32)/255
def stroke(P2,w,col,taper=True):
    P2=np.asarray(P2,float); t=np.linspace(0,1,len(P2)); u=np.linspace(0,1,40); Pq=np.c_[np.interp(u,t,P2[:,0]),np.interp(u,t,P2[:,1])]; g=np.gradient(Pq,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; ww=(w/2*(np.sin(np.clip(u*0.9+0.1,0,1)*math.pi)**0.6 if taper else np.ones(40)))[:,None]; over(np.array(col)/255,poly2(np.r_[Pq+m*ww,(Pq-m*ww)[::-1]]))
info={'w':W,'h':H,'px':float(px),'eyes':[]}; headon=eye.any()
if horn.any(): put(horn,np.where((sh>0.62)[...,None],(0.86,0.82,0.90),np.where((sh>0.1)[...,None],(0.50,0.45,0.62),(0.22,0.18,0.34))),6)
if OWL and not headon: # the night sky on its wings
    er=np.nonzero(G(a,2)>0.95); 
    for i in rs.choice(len(er[0]),70): over((0.80,0.88,1.0),np.clip((rs.uniform(0.10,0.24)*px-np.hypot(XX-er[1][i],Y-er[0][i]))/1.2,0,1)*0.95)
    for i in rs.choice(len(er[0]),9):
        cx,cy=er[1][i],er[0][i]; r=rs.uniform(0.9,1.6)*px; u=np.abs(XX-cx)/r; v=np.abs(Y-cy)/r; over((0.95,0.97,1.0),np.clip((1-(np.sqrt(u)+np.sqrt(v)))*r*0.5,0,1))
if headon:
    if nose.any(): put(nose,np.where((N@(key*0.6+d*0.6)>0.93)[...,None],(0.78,0.80,1.0),(0.06,0.04,0.10)))
    [stroke(pr(s),px*1.05,(168,148,222)) for s in MT.get('spots',[])]
    lab,k=label(eye); E=[]
    for i in range(1,k+1):
        m=lab==i
        if m.sum()<200: continue
        ye,xe=np.nonzero(m); q0,q1=np.percentile(xe,(1,99)),np.percentile(ye,(1,99)); E.append((q0.mean(),q1.mean(),np.ptp(q0)/2*1.06,np.ptp(q1)/2*1.06))
    E.sort(); E=E[:2]; IR=((0.80,0.32,0.04),(1.0,0.86,0.30)) if not OWL else ((0.86,0.30,0.03),(1.0,0.80,0.20)); lidc=np.array(BODY[1])/255
    for j,(cx,cy,rx,ry) in enumerate(E):
        til=(-0.10 if j==0 else 0.10)*(not OWL); ca,sa=math.cos(til),math.sin(til); u=((XX-cx)*ca+(Y-cy)*sa)/rx; v=(-(XX-cx)*sa+(Y-cy)*ca)/ry; r=np.hypot(u,v); aa=1.2/min(rx,ry); ins=np.clip((1-r)/aa,0,1); lid,sl={'d':(-0.66,0.34),'f':(-0.74,0.30),'e':(-0.86,0.16),'h':(-0.42,0.42)}.get(V,(-9,0)); lv_=lid+sl*u*(1 if j==0 else -1); cutl=np.clip((v-lv_)/aa*0.8,0,1); vis=ins*cutl
        over(ink,np.clip((1.16-np.hypot(u,(v+0.07)))/aa,0,1)); t=np.clip((v+0.9)/1.8,0,1)[...,None]; iris=np.array(IR[0])*(1-t)+np.array(IR[1])*t; iris=np.where((r>0.86)[...,None],iris*0.62,iris); iris=np.where(((v>0.42)&(r<0.80)&(r>0.55))[...,None],np.minimum(iris*1.12+0.06,1),iris); over(iris,vis)
        gx,gy=0.10,(-0.08 if V=='a' else 0.02); pw,ph={'a':(0.60,0.70),'h':(0.24,0.26),'d':(0.44,0.60)}.get(V,(0.52,0.66)); over((0.06,0.03,0.10),np.clip((1-np.hypot((u-gx)/pw,(v-gy)/ph))/aa*0.45,0,1)*vis)
        if not OWL: over((0.30,0.14,0.32),np.clip((1-np.hypot((u-gx)/(pw*0.62),(v-gy-ph*0.42)/(ph*0.36)))/aa*0.3,0,1)*vis*0.75)
        over((1,1,1),np.clip((1-np.hypot((u-gx+0.26)/0.24,(v-gy+0.34)/0.27))/aa*0.25,0,1)*vis*(0.85 if OWL else 1)); over((1,1,1),np.clip((1-np.hypot((u-gx-0.26)/0.10,(v-gy-0.36)/0.11))/aa*0.12,0,1)*vis*(not OWL))
        if lid>-5: over(lidc,ins*np.clip(-(v-lv_-0.02)/aa*0.8,0,1)); over(ink,np.clip(1-np.abs(v-lv_)/0.10,0,1)*ins)
        else: over((0.02,0.01,0.05),vis*np.clip((0.30-(v+1.02))/0.30,0,1)*0.45)
        info['eyes'].append([round(float(z),1) for z in(cx,cy,rx,ry,til)])
    if MT.get('open'): # a small brave snarl
        a1,a2=pr(MT['mouth'][0]),pr(MT['mouth'][1]); lo=pr(np.array(MT['mouth'][0])+np.array((-1.2,0,-2.9))*np.sin(np.linspace(0.1,1,len(a1))*math.pi)[:,None]); put(poly2(np.r_[a1,lo[::-1]])>0.5,(0.42,0.05,0.10),6); q=np.array(MT['fang']); [over((1,0.97,0.90),poly2(pr(q+np.array(o_)))) for o_ in((0,0,0.2),(-1.9,-0.9,0.1))]
    for m in MT.get('mouth',[]): stroke(pr(m),px*0.42,INK)
    for c0,c1 in MT.get('claws',[]): q,e=pr(c0),pr(c1); g=(e-q)/np.linalg.norm(e-q); m=np.array((-g[1],g[0]))*px*0.55; put(poly2([q-m,q+m,e])>0.5,(1,0.97,0.90),4)
if not OWL and LAY!='tl' and 'cord' in MT:
    cd=pr(MT['cord']); cs=CubicSpline(np.linspace(0,1,len(cd)),cd)(np.linspace(0,1,40)); stroke(cs,px*1.05,INK,False); stroke(cs,px*0.55,(150,92,44),False); jx,jy=pr(MT['jar']); info['jar']=[float(jx),float(jy)]; info['jarh']=float(MT['jarh']*px)
    if V in 'def':
        im=Image.open(S+'nim/anime/soot-jar.png').convert('RGBA'); h_=int(MT['jarh']*px); w2=int(h_*im.width/im.height); im=im.resize((w2,h_),Image.LANCZOS); cv=Image.new('RGBA',(W,H)); big=Image.new('RGBA',(h_*2+4,h_*2+4)); big.paste(im,(h_+2-w2//2,h_+2)); big=big.rotate(-math.degrees(MT.get('jarr',0)),resample=Image.BICUBIC); cv.paste(big,(int(jx-h_-2),int(jy-h_-2))); q=np.asarray(cv,np.float32)/255; over(q[...,:3],q[...,3])
        jr=MT.get('jarr',0); jc=(jx-math.sin(jr)*h_*0.62,jy+math.cos(jr)*h_*0.62); info['jarc']=[float(jc[0]),float(jc[1])]
    else: jc=(jx,jy+MT['jarh']*px*0.62)
    r=np.hypot(XX-jc[0],Y-jc[1])/px; C=1-(1-C)*(1-np.exp(-(r/6.5)**2)[...,None]*np.array((0.50,0.27,0.06)))
if not OWL:
    tp=pr(tl[-5]); info['tip']=[float(v) for v in tp]
    if LAY!='-tl': r=np.hypot(XX-tp[0],(Y-tp[1])*0.8)/px; C=1-(1-C)*(1-np.exp(-(r/6.0)**2)[...,None]*np.array((0.50,0.20,0.03))*(oname and 1))
a=np.clip(a,0,1); o_=np.clip(G(maximum_filter(a,7),0.8)*1.15,0,1); af=np.maximum(a,o_); body=C*a[...,None]+ink*(1-a[...,None]); Image.fromarray((np.dstack([body,af]).clip(0,1)*255).astype(np.uint8)).save(S+'nim/anime/rig/%s.png'%OUT)
# joints: everything outside a shape borrows from the nearest bit of it
idx=distance_transform_edt(~solid,return_distances=False,return_indices=True); near_=lambda q:q[idx[0],idx[1]]; h=np.zeros((H,W),np.float32); hd=h.copy(); face=h.copy()
if not OWL:
    ti=np.isin(O,objs.get('tl',[])); sub=X[::2,::2]; D=np.linalg.norm(sub[:,:,None]-tl[None,None],axis=-1); u=cv2.resize((D.argmin(-1)/(len(tl)-1)).astype(np.float32),(W,H)); h=np.where(ti,u,0); er=np.isin(O,objs.get('ear',[])); h=np.maximum(h,er*np.clip((np.linalg.norm(X-hc,axis=-1)-9)/16,0,1)*0.10); hd=(np.isin(O,objs.get('hed',[])+objs.get('ear',[]))).astype(np.float32); fc=pr(hc+fw*6); face=np.clip(1-((XX-fc[0])/(px*17))**2-((Y-fc[1])/(px*15))**2,0,1)*hd; lb=np.where(ti,sm(0.0,0.30,u),0); info['root']=[float(v) for v in pr(tl[3])]
elif headon: hd=(solid&(X[...,2]>32)).astype(np.float32)*sm(31,37,X[...,2]); hd=np.maximum(hd,np.isin(O,objs['tuf'])); h=sm(12,0,X[...,2])*0.35*(X[...,0]<-3)
f=lambda q,b:Image.fromarray((np.clip(G(near_(q.astype(np.float32)).astype(np.float32),b),0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR); z=np.zeros((H,W),np.float32)
Image.merge('RGB',[f(h,5),f(z,1),f(face,4)]).save(S+'nim/anime/rig/%s-map.png'%OUT); Image.merge('RGB',[f(hd,px*0.8),f(lb if not OWL else z,3),f(z,1)]).save(S+'nim/anime/rig/%s-bone.png'%OUT)
if not OWL: info.update(neck=[float(v) for v in pr(hc-np.array((1.5,0,8.5)))],nose=[float(v) for v in pr(ns)],foot=float(pr(feet[0])[1]+1.8*px),head=[float(v) for v in pr(hc)])
else: info.update(neck=[float(v) for v in pr((1,0,33))],wa=[float(v) for v in pr(MT['wa'][0])],wb=[float(v) for v in pr(MT['wb'][0])],foot=float(pr((8,0,1))[1]))
json.dump(info,open(S+'nim/anime/rig/%s.json'%OUT,'w')); print(OUT,(W,H),{k:(np.round(v).astype(int).tolist() if not isinstance(v,(int,float)) else round(v,1)) for k,v in info.items()})
