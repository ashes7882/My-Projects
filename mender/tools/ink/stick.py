import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# The stick fox in ink, in three layers: stick.py body|head|tail. Bark grain along every stick, straw-coloured string, a whittled head with an acorn for one eye and a button for the other, leaves for ears.
import sys, json, math, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, distance_transform_edt
from scipy.spatial import cKDTree
LAY=sys.argv[1]; SRC='twig_'+LAY; OUT='t-'+LAY; rs=np.random.default_rng({'body':5,'head':3,'tail':9}[LAY])
def load(n):
    P={}
    for p in OpenEXR.File(W_+'b3d/lines/%s.exr'%n).parts:
        for k,c in p.channels.items(): P[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
    return P
full=load('twig'); al0=full['Combined'][...,3]; ys,xs=np.nonzero(al0>0.1); pt,ps=int(al0.shape[0]*0.17),int(al0.shape[0]*0.07); cut=lambda P:{k:np.pad(v[ys.min():ys.max()+1,xs.min():xs.max()+1],((pt,ps),(ps,ps))+((0,0),)*(v.ndim-2)) for k,v in P.items() if k.split('.')[0] in('Normal','Position','Depth','Material Index','Object Index','Combined')}
full=cut(full); P=cut(load(SRC)); J=json.load(open(W_+'b3d/lines/%s.exr.json'%SRC)); MT=json.load(open(W_+'b3d/lines/twig.exr.cub.json'))
N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; O=np.round(P['Object Index.X']).astype(int); M=np.round(P['Material Index.X']).astype(int); H,W=Z.shape; solid=P['Combined'][...,3]>0.5; mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; is_=lambda m:(M==mats[m])&solid if m in mats else np.zeros((H,W),bool); bark,wood,string,nose=map(is_,('bark','whit','string','nose')); eye=solid&~(bark|wood|string|nose)
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_); Xf=np.stack([full['Position.'+c] for c in 'XYZ'],-1)*100; yy,xx=np.nonzero(full['Combined'][...,3]>0.5); pick=rs.choice(len(yy),4000); A_=[]; b_=[]
for i in pick: q=Xf[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+=[[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+=[u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
px=np.linalg.norm(pr(np.array((0,0,25))+R*5)-pr((0,0,25)))/5; key=-0.55*R+0.72*U_+0.45*d; key/=np.linalg.norm(key); INK=np.array((10,7,17))/255; c3=lambda *v:[np.array(c)/255 for c in v]; BARK=c3((52,33,46),(104,68,72),(168,122,104),(222,184,150)); WOOD=c3((112,74,72),(178,128,98),(226,184,136),(250,226,184)); STR=c3((116,92,88),(196,166,124),(246,228,178),(255,246,214)); GOLD,BLUE=np.array((255,170,70))/255,np.array((128,158,250))/255
gs=np.maximum(G(solid.astype(np.float32),1.2),1e-3); Ns=np.stack([G(N[...,i]*solid,1.2)/gs for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3); k=Ns@key; kf=N@key; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R)
def tone(k,m0,t1,t2,pal):
    k=np.where(m0,k,0).astype(np.float32); o=np.ones((H,W,3))*pal[0]
    for t,c in zip((t1,t2),pal[1:3]): m=np.clip((k-t)/0.05+0.5,0,1)[...,None]; o=o*(1-m)+c*m
    return o
C=tone(k,bark,0.16,0.70,BARK); sel=lambda m,c:np.where(m[...,None],c,C); C=sel(wood,tone(G(kf.astype(np.float32),0.8),wood,0.18,0.66,WOOD)); C=sel(string,tone(k,string,0.10,0.62,STR)); C=sel(nose,np.where((N@((key*0.6+d*0.6)/np.linalg.norm(key*0.6+d*0.6))>0.94)[...,None],(0.80,0.83,1.0),(0.07,0.04,0.10))); a=solid.astype(np.float32); Y,XX=np.mgrid[0:H,0:W].astype(np.float32)
for m,c in(((edge>0.60)&(left>0.42)&bark,GOLD),((edge>0.64)&(left<-0.46)&bark,BLUE)): q=G(m.astype(np.float32),1.2)[...,None]*0.9; C=C*(1-q)+c*q
fx=lambda p:np.round(np.asarray(p)*16).astype(np.int32)
def poly(P2): b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(P2)],255,cv2.LINE_AA,4); return b.astype(np.float32)/255
def over(col,m,keep=False):
    global C,a; ys_,xs_=np.nonzero(m>0.003)
    if not len(ys_): return
    s=(slice(ys_.min(),ys_.max()+1),slice(xs_.min(),xs_.max()+1)); q=np.clip(m[s],0,1)[...,None]; col=np.asarray(col); C[s]=C[s]*(1-q)+(col[s] if col.ndim==3 else col)*q; a[s]=a[s] if keep else np.maximum(a[s],q[...,0])
def shape(P2,w,taper): P2=np.asarray(P2,float); g=np.gradient(P2,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]*(np.sin(np.linspace(0.08,0.95,len(P2))*math.pi)**taper)[:,None]*w/2; return np.r_[P2+m,(P2-m)[::-1]]
line=lambda P2,w,taper=0.7:poly(shape(P2,w,taper)); bez=lambda p,q,r,n=12:(lambda t:(1-t)**2*np.array(p,float)+2*t*(1-t)*np.array(q,float)+t*t*np.array(r,float))(np.linspace(0,1,n)[:,None])
# grain: short strokes that run along each stick, and along the whittled head
T=np.array([v for t in MT['tubes'] for v in t]); Tg=np.concatenate([np.gradient(np.array(t)[:,:3],axis=0) for t in MT['tubes']]); Tg/=np.maximum(np.linalg.norm(Tg,axis=1,keepdims=True),1e-6); tree=cKDTree(T[:,:3]); pts=np.argwhere(bark|wood); marks=np.zeros((H,W),np.float32); lights=marks.copy(); face=np.array(MT['face']); ec=[np.array(e) for e in MT['eyes']]
for i in rs.choice(len(pts),min(len(pts),int(len(pts)/(px*px)*(1.5 if LAY!='head' else 0.55)))):
    y,x=pts[i]; p=X[y,x]; nn=Ns[y,x]; w0=wood[y,x]
    if w0 and min(np.linalg.norm(p-e) for e in ec)<4.0: continue
    t=face+rs.normal(size=3)*0.08 if w0 else Tg[tree.query(p)[1]]; L=rs.uniform(1.2,3.4)*(1.3 if w0 else 1); t=t-nn*(t@nn); t/=max(np.linalg.norm(t),1e-6); v=np.array((t@R,-(t@U_)))*L*px
    if np.hypot(*v)<px*0.4: continue
    m=np.array((-v[1],v[0]))*rs.uniform(-0.08,0.08); q=np.array((x,y),float); P2=bez(q-v/2,q+m,q+v/2,9); ii=np.clip(P2.astype(int),0,(W-1,H-1))
    if (O[ii[:,1],ii[:,0]]!=O[y,x]).any() or string[ii[:,1],ii[:,0]].any(): continue
    cv2.fillPoly(marks if rs.random()<0.62 else lights,[fx(shape(P2,px*rs.uniform(0.10,0.24),0.7))],1.0,cv2.LINE_AA,4)
over(BARK[3],lights*0.55*bark,True); over(WOOD[3],lights*0.8*wood,True); over(INK,marks*0.72*bark,True); over(WOOD[0],marks*0.75*wood,True)
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(np.roll(zz,1,0)-np.roll(zz,-1,0)),np.abs(np.roll(zz,1,1)-np.roll(zz,-1,1))); own=np.zeros((H,W),bool); own[:,1:]|=O[:,1:]!=O[:,:-1]; own[1:]|=O[1:]!=O[:-1]; mt=np.zeros((H,W),bool); mt[:,1:]|=M[:,1:]!=M[:,:-1]; mt[1:]|=M[1:]!=M[:-1]
crease=np.zeros((H,W),bool); nd=lambda A,B:(A*B).sum(-1)<0.90; crease[:,2:]|=nd(N[:,2:],N[:,:-2]); crease[2:]|=nd(N[2:],N[:-2]); ln=((jump>0.012)|own|mt)&maximum_filter(solid,3)&~(maximum_filter(string,3)&~mt&(jump<0.02)); over(INK,np.clip(G(maximum_filter(ln.astype(np.float32),max(3,int(px*0.13)|1)),0.8)*1.1,0,1)); cr=G(maximum_filter((crease&wood&~maximum_filter(eye,9)).astype(np.float32),3),0.8); over(WOOD[0],np.clip(cr*0.9,0,1)*wood,True)
sw=G(maximum_filter(((jump>0.006)&string).astype(np.float32),3),0.7); over(STR[0]*0.6,np.clip(sw,0,1)*string,True)
RUST=c3((206,98,44),(170,66,42),(232,146,62),(120,52,66),(92,70,132)); info={}
def leaf(q,v,c0,thick=0.55,wide=0.40,veins=0):
    l=np.hypot(*v); m=np.array((-v[1],v[0])); f=lambda s:np.r_[bez(q,q+v*0.42+m*wide*s,q+v),bez(q+v,q+v*0.42-m*wide*s,q)]; o1=f(1.0); o1=(o1-o1.mean(0))*(1+px*thick*2/l)+o1.mean(0); over(INK,poly(o1)); over(c0,poly(f(1))); s=1 if m[1]<0 else -1; over(np.minimum(c0*1.28+0.04,1),poly(np.r_[bez(q,q+v*0.42+m*wide*s,q+v),bez(q+v,q+v*0.5,q)])); over(INK,line(bez(q,q+v*0.45+m*0.03,q+v*0.90),px*(0.2+0.12*bool(veins))))
    for j in range(veins): t=0.22+0.62*j/veins; b=q+v*t; w=wide*1.5*t*(1-t)*2; [over(INK,line(bez(b,b+v*0.06+m*w*0.35*s_,b+v*0.15+m*w*0.62*s_),px*0.16)*poly(f(0.94))) for s_ in(-1,1)]
if LAY=='head':
    for e in range(2): # an acorn, and a button that used to be on somebody's coat
        m=eye&(np.linalg.norm(X-ec[e],axis=-1)<5); ye,xe=np.nonzero(m); q0,q1=np.percentile(xe,(1,99)),np.percentile(ye,(1,99)); cx,cy,rx,ry=q0.mean(),q1.mean(),np.ptp(q0)/2*1.08,np.ptp(q1)/2*1.08; u,v=(XX-cx)/rx,(Y-cy)/ry; r=np.hypot(u,v); aa=1.3/min(rx,ry); disc=lambda q:np.clip((q-r)/aa,0,1); info.setdefault('eyes',[]).append([float(cx),float(cy),float(rx),float(ry)]); over(INK,disc(1.18))
        if e==0:
            over(c3((126,66,34))[0],disc(1.0)); over(c3((206,126,50))[0],np.clip((0.92-np.hypot(u+0.08,v+0.10))/aa,0,1)); over(c3((244,186,92))[0],np.clip((0.55-np.hypot(u+0.20,v+0.26))/aa*0.5,0,1)); over(INK,np.clip((0.27-np.hypot(u-0.10,v-0.06))/aa,0,1)); over((1,1,0.95),np.clip((0.15-np.hypot(u+0.30,v+0.36))/aa,0,1))
            cap=np.clip((-0.34-0.18*u-v)/aa,0,1)*disc(1.10); over(c3((96,62,54))[0],cap); hx=(np.sin(u*13+v*9)*np.sin(u*13-v*9)>0.25); over(c3((156,110,82))[0],cap*G(hx.astype(np.float32),0.8)); over(INK,np.clip(1-np.abs(-0.34-0.18*u-v)/0.085,0,1)*disc(1.12))
        else:
            over(c3((150,160,190))[0],disc(1.0)); over(c3((236,238,246))[0],np.clip((0.90-np.hypot(u+0.07,v+0.09))/aa,0,1)); over(c3((150,160,190))[0],np.clip(1-np.abs(r-0.66)/0.07,0,1)); [over(INK,np.clip((0.15-np.hypot(u-a_,v-b_))/aa,0,1)) for a_,b_ in((-0.24,-0.22),(0.24,-0.22),(-0.24,0.26),(0.24,0.26))]; [over(c3((190,60,50))[0],line([(cx-0.24*rx*s,cy-0.22*ry),(cx,cy+0.02*ry),(cx+0.24*rx*s,cy+0.26*ry)],px*0.34)) for s in(-1,1)]
    q=pr(MT['nose']); g_=bez(q+np.array((-2.0,0.95))*px,q+np.array((-7.4,0.75))*px,q+np.array((-12.0,-2.5))*px,n=24); wd=G(wood.astype(np.float32),1); over(INK,line(g_,px*0.60)*wd); [over(INK,line(np.array([g_[i]+np.array((0.25,-1.0))*px*l_,g_[i],g_[i]+np.array((-0.25,1.0))*px*l_]),px*0.40)*wd) for i,l_ in((4,0.7),(8,0.95),(12,1.05),(16,1.0),(20,0.8))] # a grin, scratched in with something sharp
    for (b,t),c in zip(MT['ears'],(0,1)): q,e=pr(b),pr(t); leaf(q,e-q,RUST[c],0.45,0.30,4)
if LAY=='tail': # a few leaves nobody bothered to pick off
    for nm,p,g in [t for t in MT['tips'] if t[0]=='tl'][::2]: g=np.array(g)+rs.normal(size=3)*0.35; v=np.array((g@R,-(g@U_))); v=v/max(np.hypot(*v),1e-3)*px*rs.uniform(3.2,5.0); leaf(pr(np.array(p)-np.array(g)*rs.uniform(0,3)),v,RUST[rs.choice(5,p=(0.36,0.22,0.16,0.16,0.10))],0.32)
if LAY=='body': # a dock leaf for a sash: this is the royal guard, after all
    q=pr((9.6,-4.4,25.2)); [leaf(q,np.array((math.cos(t),math.sin(t)))*px*6.2,RUST[c],0.4) for t,c in((2.05,3),(1.15,2),(1.60,0))]
a=np.clip(a,0,1); o_=np.clip(G(maximum_filter(a,max(5,int(px*0.40)|1)),0.8)*1.15,0,1); af=np.maximum(a,o_); body=C*a[...,None]+INK*(1-a[...,None]); os.makedirs(W_+'nim/anime/rig',exist_ok=True); Image.fromarray((np.dstack([body,af]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/rig/%s.png'%OUT)
info.update(w=W,h=H,px=float(px),neck=[float(v) for v in pr(MT['neck'])],root=[float(v) for v in pr(MT['root'])],head=[float(v) for v in pr(MT['head'])],foot=[float(pr((0,0,0.5))[0]),float(max(pr(f)[1] for f in MT['feet'])+px)],near=[float(v) for v in pr((8,-5,19))])
if LAY=='body': z=Image.new('L',(W//4,H//4)); [Image.merge('RGB',[z]*3).save(W_+'nim/anime/rig/%s-%s.png'%(OUT,q)) for q in('map','bone')]
json.dump(info,open(W_+'nim/anime/rig/%s.json'%OUT,'w')); print(OUT,(W,H),{k:np.round(v,1).tolist() for k,v in info.items()})
