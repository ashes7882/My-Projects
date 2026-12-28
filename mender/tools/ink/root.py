import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# The Mutterling in ink: wood grain along every root, a bush of dead leaves, hollow eyes. Its mouths move, so js/living.js draws them. root.py body|wa|wb
import sys, json, math, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, distance_transform_edt
from scipy.spatial import cKDTree
LAY=sys.argv[1]; SRC={'body':'mutt-b','wa':'mutt-wa','wb':'mutt-wb'}[LAY]; OUT='m-'+LAY; rs=np.random.default_rng(5); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def load(n):
    P={}
    for p in OpenEXR.File(W_+'b3d/lines/%s.exr'%n).parts:
        for k,c in p.channels.items(): P[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
    return P
al0=load('mutt')['Combined'][...,3]; ys,xs=np.nonzero(al0>0.1); pad=int(al0.shape[0]*0.10); box=(slice(max(0,ys.min()-pad),min(al0.shape[0],ys.max()+int(pad*0.4))),slice(max(0,xs.min()-pad),min(al0.shape[1],xs.max()+pad))); P={k:v[box] for k,v in load(SRC).items()} # every part shares one frame
J=json.load(open(W_+'b3d/lines/%s.exr.json'%SRC)); MT=json.load(open(W_+'b3d/lines/%s.exr.cub.json'%SRC)); N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; O=np.round(P['Object Index.X']).astype(int); al=P['Combined'][...,3]; H,W=Z.shape; solid=al>0.5; oname={int(k):v.split('.')[0] for k,v in J['objs'].items()}
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_); full=load('mutt'); Xf=np.stack([full['Position.'+c][box] for c in 'XYZ'],-1)*100; yy,xx=np.nonzero(full['Combined'][box][...,3]>0.5); pick=rs.choice(len(yy),4000); A_=[]; b_=[]
for i in pick: q=Xf[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+=[[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+=[u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
px=np.linalg.norm(pr(np.array((0,0,25))+R*5)-pr((0,0,25)))/5; key=-0.55*R+0.72*U_+0.45*d; key/=np.linalg.norm(key); INK=np.array((10,7,17))/255; PAL=[np.array(c)/255 for c in((44,30,52),(90,64,88),(150,118,138),(204,174,176))]; GOLD,BLUE=np.array((236,150,64))/255,np.array((128,158,250))/255
gs=np.maximum(G(solid.astype(np.float32),2),1e-3); Ns=np.stack([G(N[...,i]*solid,2)/gs for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3); k=Ns@key+0.05*G(rs.normal(size=(H,W)).astype(np.float32),px*0.5)*px; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R)
def tone(k,*st):
    k=G(np.where(solid,k,0).astype(np.float32),1.2); o=np.ones((H,W,3))*st[0]
    for t,c in zip(st[1::2],st[2::2]): m=np.clip((k-t)/0.045+0.5,0,1)[...,None]; o=o*(1-m)+c*m
    return o
C=tone(k,PAL[0],0.20,PAL[1],0.66,PAL[2]); rim=lambda m,c:(np.clip((m-0.5)/0.05,0,1)*solid)[...,None]; e1=np.where((edge>0.56)&(left>0.42),1.0,0); e2=np.where((edge>0.62)&(left<-0.46),1.0,0); m1=G(e1.astype(np.float32),1.4)[...,None]; m2=G(e2.astype(np.float32),1.4)[...,None]; C=C*(1-m1)+GOLD*m1; C=C*(1-m2)+BLUE*m2; a=solid.astype(np.float32); Y,XX=np.mgrid[0:H,0:W].astype(np.float32)
fx=lambda p:np.round(np.asarray(p)*16).astype(np.int32)
def poly(P2): b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(P2)],255,cv2.LINE_AA,4); return b.astype(np.float32)/255
def over(col,m): # only the part of the picture that changes
    global C,a
    ys_,xs_=np.nonzero(m>0.003)
    if not len(ys_): return
    s=(slice(ys_.min(),ys_.max()+1),slice(xs_.min(),xs_.max()+1)); q=np.clip(m[s],0,1)[...,None]; col=np.asarray(col); C[s]=C[s]*(1-q)+(col[s] if col.ndim==3 else col)*q; a[s]=np.maximum(a[s],q[...,0])
def line(P2,w,taper=0.7): P2=np.asarray(P2,float); g=np.gradient(P2,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]*(np.sin(np.linspace(0.08,0.95,len(P2))*math.pi)**taper)[:,None]*w/2; return poly(np.r_[P2+m,(P2-m)[::-1]])
bez=lambda p,q,r,n=12:(lambda t:(1-t)**2*np.array(p,float)+2*t*(1-t)*np.array(q,float)+t*t*np.array(r,float))(np.linspace(0,1,n)[:,None])
# grain: strokes that run along the roots, and round the body like the rings of a stump
T=np.array([v for t in MT['tubes'] for v in t]); Tg=np.concatenate([np.gradient(np.array(t)[:,:3],axis=0) for t in MT['tubes']]); Tg/=np.maximum(np.linalg.norm(Tg,axis=1,keepdims=True),1e-6); tree=cKDTree(T[:,:3]); pts=np.argwhere(solid); marks=np.zeros((H,W),np.float32); lights=marks.copy()
face=[np.array(m[0]) for m in MT['mouths']+MT['eyes']]; fr=[m[2]*0.62 for m in MT['mouths']]+[e[2]*1.25 for e in MT['eyes']]
for i in rs.choice(len(pts),min(len(pts),int(len(pts)/(px*px)*0.80))):
    y,x=pts[i]; p=X[y,x]; nn=Ns[y,x]; nm=oname.get(O[y,x],'bod')
    if nm=='bod':
        if any(np.linalg.norm(p-f)<r_ for f,r_ in zip(face,fr)): continue
        t=np.cross(nn,np.array((0.15,0,1.0)))*0.55+np.array((0,0,-1.0))*0.9; L=rs.uniform(2.0,5.0)
    else: t=Tg[tree.query(p)[1]]; L=rs.uniform(1.6,4.6)
    t=t-nn*(t@nn); t/=max(np.linalg.norm(t),1e-6); v=np.array((t@R,-(t@U_)))*L*px
    if np.hypot(*v)<px*0.6: continue
    m=np.array((-v[1],v[0]))*rs.uniform(-0.10,0.10); q=np.array((x,y),float); P2=bez(q-v/2,q+m,q+v/2); ii=np.clip(P2.astype(int),0,(W-1,H-1)); 
    if (O[ii[:,1],ii[:,0]]!=O[y,x]).any(): continue
    b=marks if k[y,x]<0.62 or rs.random()<0.60 else lights; w=px*rs.uniform(0.10,0.30)*(0.7 if nm in('tw',) else 1); g=np.gradient(P2,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); mm=np.c_[-g[:,1],g[:,0]]*(np.sin(np.linspace(0.08,0.95,len(P2))*math.pi)**0.7)[:,None]*w/2; z=np.zeros(1); cv2.fillPoly(b,[fx(np.r_[P2+mm,(P2-mm)[::-1]])],1.0,cv2.LINE_AA,4)
over(PAL[3],lights*0.8*solid); over(INK,marks*0.78*solid)
# ink where one root passes in front of another
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(np.roll(zz,1,0)-np.roll(zz,-1,0)),np.abs(np.roll(zz,1,1)-np.roll(zz,-1,1))); own=np.zeros((H,W),bool); own[:,1:]|=O[:,1:]!=O[:,:-1]; own[1:]|=O[1:]!=O[:-1]; ln=((jump>0.022)|own)&maximum_filter(solid,3); over(INK,np.clip(G(maximum_filter(ln.astype(np.float32),max(3,int(px*0.16)|1)),0.9)*1.1,0,1))
if LAY=='body': # the face
    info_=[]
    for c0,n0,r_ in MT['eyes']: # deep hollows with a cold spark a long way in; the lids and the sparks are drawn live
        c=pr(c0); vis=max(0.35,float(np.array(n0)@d)); th=np.linspace(0,2*math.pi,40); wd,hg=r_*px*0.86*math.sqrt(vis),r_*px*0.98; q=1+0.07*np.sin(th*3+r_)+0.04*np.sin(th*7); E=np.c_[np.cos(th)*wd*q,np.sin(th)*hg*q]; over(PAL[2],poly(c+E*1.30)); over(PAL[1],poly(c+E*1.30+(wd*0.12,hg*0.14))*poly(c+E*1.30)); over(INK,poly(c+E)); over(np.array((44,30,66))/255,poly(c+E*0.78+(0,hg*0.16))*poly(c+E)); info_.append([float(c[0]),float(c[1]),float(wd),float(hg)])
    mo=[]
    for c0,n0,w_,h_ in MT['mouths']: c=pr(c0); vis=max(0.4,float(np.array(n0)@d)); side=np.cross((0,0,1),n0); side/=np.linalg.norm(side); up=np.cross(n0,side); ax=pr(np.array(c0)+side*2)-c; ay=pr(np.array(c0)+up*2)-c; mo.append([float(c[0]),float(c[1]),float(w_*px*0.5*vis**0.6),float(h_*px*0.5),float(math.atan2(ax[1],ax[0]) if ax[0]>0 else math.atan2(-ax[1],-ax[0]))])
    for i,(cx,cy,w2,h2,an) in enumerate(mo): # lips of bark round every mouth; closed here, open in the game
        th=np.linspace(0,2*math.pi,44); q=1+0.06*np.sin(th*5+i); ca,sa=math.cos(an),math.sin(an); E=lambda f,g:np.array((cx,cy))+(np.c_[np.cos(th)*w2*f*q,np.sin(th)*h2*g*q])@np.array(((ca,sa),(-sa,ca))); over(INK,poly(E(1.42,1.72))); over(PAL[2],poly(E(1.36,1.62))); over(PAL[1],poly(E(1.36,1.62)+(w2*0.06,h2*0.26))*poly(E(1.36,1.62))); over(INK,poly(E(1.05,0.95)))
    # a bush of dead leaves on its head
    RUST=[np.array(c)/255 for c in((206,98,44),(170,66,42),(232,146,62),(120,52,66),(92,70,132))]; tips=[(np.array(p),np.array(g)) for p,g in MT['tips']]; L_=[]
    for p,g in tips:
        for j in range(rs.integers(6,10)): b=p-g*rs.uniform(0,9.5)+rs.normal(size=3)*0.9; v=g*rs.uniform(0.2,1)+rs.normal(size=3)*0.75; v/=np.linalg.norm(v); L_.append((float(b@d),pr(b),np.array((v@R,-(v@U_))),rs.uniform(3.4,6.2)*px))
    for _,q,v,l in sorted(L_,key=lambda z:z[0]):
        nv=np.hypot(*v); v=v/max(nv,1e-3)*l*(0.55+0.45*min(1,nv)); m=np.array((-v[1],v[0])); f=lambda s:np.r_[bez(q,q+v*0.42+m*0.40*s,q+v*1.0),bez(q+v,q+v*0.42-m*0.40*s,q)]; c0=RUST[rs.choice(5,p=(0.36,0.22,0.16,0.16,0.10))]; o1=f(1.0); o1=(o1-o1.mean(0))*(1+1.0*px*0.32/l*2.4)+o1.mean(0); over(INK,poly(o1)); over(c0,poly(f(1))); half=np.r_[bez(q,q+v*0.42+m*0.40*(1 if m[1]<0 else -1),q+v),bez(q+v,q+v*0.5,q)]; over(np.minimum(c0*1.28+0.04,1),poly(half)); over(INK,line(bez(q,q+v*0.45+m*0.03,q+v*0.88),px*0.22))
a=np.clip(a,0,1); o_=np.clip(G(maximum_filter(a,max(5,int(px*0.42)|1)),0.8)*1.15,0,1); af=np.maximum(a,o_); body=C*a[...,None]+INK*(1-a[...,None]); os.makedirs(W_+'nim/anime/rig',exist_ok=True); Image.fromarray((np.dstack([body,af]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/rig/%s.png'%OUT)
info={'w':W,'h':H,'px':float(px),'foot':[float(v) for v in pr((8,0,0.5))],'mid':[float(v) for v in pr((0,0,25))],'wa':[float(v) for v in pr(MT['arms']['wa'][0])],'wb':[float(v) for v in pr(MT['arms']['wb'][0])]}
if LAY=='body': info.update(eyes=info_,mouths=mo)
if LAY=='body': # joints: the leaves sway, the rest leans
    idx=distance_transform_edt(af<0.5,return_distances=False,return_indices=True); top=pr((0,0,42))[1]; hh=np.clip((top-Y)/(px*17),0,1)**1.2*0.30; f=lambda q,b:Image.fromarray((np.clip(G(q[idx[0],idx[1]].astype(np.float32),b),0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR); z=np.zeros((H,W),np.float32); fc=pr((14,-4,26)); fa=np.clip(1-((XX-fc[0])/(px*19))**2-((Y-fc[1])/(px*17))**2,0,1); Image.merge('RGB',[f(hh.astype(np.float32),4),f(z,1),f(fa,4)]).save(W_+'nim/anime/rig/%s-map.png'%OUT); Image.merge('RGB',[f(z,1)]*3).save(W_+'nim/anime/rig/%s-bone.png'%OUT)
json.dump(info,open(W_+'nim/anime/rig/%s.json'%OUT,'w')); print(OUT,(W,H),{k:np.round(v,1).tolist() for k,v in info.items()})
