import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# Mother Dusk in ink: fur as layered brush tufts over the 3D shapes, then what only the pen can do: eyes, ribs full of light, a crown, a coat of stars. wolf.py a|b|c
# For the game: wolf.py a sun|hot (guarding, and with the sun breaking out of her), wolf.py d sun|out (calm, and when the sun is gone). These are trimmed, and their joints are baked beside them.
import sys, json, math, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, minimum_filter
V=sys.argv[1]; n='wolf'+V; HOW=(sys.argv[2:]+[''])[0]; CALM=V=='d'; HOT=HOW=='hot'; OUT=HOW=='out'; rs=np.random.default_rng(11); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); L_=W_+'b3d/lines/%s.exr'%n; P={}
for p in OpenEXR.File(L_).parts:
    for k,c in p.channels.items(): P[k.replace('ViewLayer.','')]=np.asarray(c.pixels,np.float32)
V='a' if CALM else V; EV='b' if CALM else V; J=json.load(open(L_+'.json')); MT=json.load(open(L_+'.cub.json')); al=P['Combined'][...,3]; ys,xs=np.nonzero(al>0.1); full=al.shape[0]; pad=int(full*0.16)
P={k:np.pad(v[ys.min():ys.max()+1,xs.min():xs.max()+1],((pad,pad),(pad,pad))+((0,0),)*(v.ndim-2)) for k,v in P.items() if k.split('.')[0] in('Normal','Position','Depth','Material Index','Object Index','Combined')}
N=np.stack([P['Normal.'+c] for c in 'XYZ'],-1); X=np.stack([P['Position.'+c] for c in 'XYZ'],-1)*100; Z=P['Depth.Z']; M=np.round(P['Material Index.X']).astype(int); O=np.round(P['Object Index.X']).astype(int); al=P['Combined'][...,3]; H,W=Z.shape; solid=al>0.5
mats={v[0]:int(k) for k,v in J['mats'].items() if v[1]}; objs={}; [objs.setdefault(v.split('.')[0],[]).append(int(k)) for k,v in J['objs'].items()]; is_=lambda m:(M==mats[m])&solid if m in mats else np.zeros((H,W),bool); skb,nose,maw,fang,bark=map(is_,('skb','nose','maw','fang2','bark'))
d=np.array(J['d']); R=np.array((-d[1],d[0],0)); R/=np.linalg.norm(R); U_=np.cross(d,R); U_*=np.sign(U_[2])/np.linalg.norm(U_)
yy,xx=np.nonzero(solid); pick=rs.choice(len(yy),4000); A_=[]; b_=[] # the camera, from the picture itself
for i in pick: q=X[yy[i],xx[i]]; u,v=xx[i],yy[i]; A_+=[[*q,1,0,0,0,0,*(-u*q)],[0,0,0,0,*q,1,*(-v*q)]]; b_+=[u,v]
c_=np.linalg.lstsq(np.array(A_),np.array(b_),rcond=None)[0]
def pr(p): p=np.asarray(p,float); w=p@c_[8:11]+1; return np.stack([(p@c_[0:3]+c_[3])/w,(p@c_[4:7]+c_[7])/w],-1)
hc=np.array(MT['head']); ns=np.array(MT['nose']); px=np.linalg.norm(pr(hc+R*5)-pr(hc))/5; print(n,(W,H),'pixels per cm',round(px,1))
key=-0.55*R+0.72*U_+0.45*d; key/=np.linalg.norm(key); w_=np.maximum(G(skb.astype(np.float32),3),1e-3); Ns=np.stack([G(N[...,i]*skb,3)/w_ for i in range(3)],-1); Ns/=np.maximum(np.linalg.norm(Ns,axis=-1,keepdims=True),1e-3)
kl=Ns@key; edge=1-np.clip(Ns@d,0,1); left=-(Ns@R); sh=N@key
INK=(9,6,16); GOLD,GOLD2,BLUE=(255,170,50),(204,100,30),(130,160,255); EMB=((150,40,22),(232,108,28),(255,204,92))
BODY,PALE={'a':(((14,10,29),(36,27,69),(74,56,134)),((92,76,150),(146,128,200),(206,192,240))),'b':(((17,19,45),(42,50,102),(88,104,172)),((112,124,184),(176,188,230),(236,240,255))),'c':(((7,8,26),(16,20,58),(36,42,108)),((40,46,112),(78,88,170),(150,164,236)))}[V]
RIM={'a':(GOLD,GOLD2,BLUE),'b':(GOLD,GOLD2,(170,200,255)),'c':((206,216,255),(128,146,226),(120,150,255))}[V]
tl=np.array(MT['tails']['tl']); td=np.gradient(tl,axis=0); td/=np.linalg.norm(td,axis=1,keepdims=True); oname={i:k for k,v in objs.items() for i in v}; fw,HU=np.array(MT['face']),np.array(MT['up']); SD=np.cross(HU,fw); feet=np.array(MT['feet']); nk=np.array(MT['neck']); rb=MT['ribs']; REACH=2.35 if HOT else 1.42
if HOT: rb={**rb,'rx':rb['rx']*1.22,'rz':rb['rz']*1.16}; RIM=(EMB[2],GOLD,GOLD2)
if OUT: BODY=((13,9,27),(33,25,66),(78,60,140)); RIM=((255,214,130),(196,132,86),(150,150,230))
def seg(p,A): # distance to a line through points, and how far along it
    best=(1e9,0)
    for i in range(len(A)-1): a,b=A[i],A[i+1]; t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1); q=np.linalg.norm(p-a-(b-a)*t); best=min(best,(q,(i+t)/(len(A)-1)))
    return best
rib_e=lambda p:math.hypot((p[0]-rb['c'][0])/rb['rx'],(p[2]-rb['c'][2])/rb['rz'])
def region(p,o,nn): # palette, direction, length, order (what lies on top)
    k=oname.get(o,'bod')
    if k=='tl':
        i=int(np.argmin(np.linalg.norm(tl-p,axis=1))); u=i/(len(tl)-1); pal=BODY
        if u>(0.62 if HOT else 0.80)+rs.normal()*0.04 and not OUT: pal={'a':EMB,'b':PALE,'c':PALE}[V]
        return pal,td[i]+np.array((0,0,-0.12)),7.4,1000+u*100
    e=p-hc; b,h,y=float(e@fw),float(e@HU),float(e@SD)
    if k=='ear': inner=(nn@fw)>0.55; e=e/np.linalg.norm(e); return (PALE if inner and V!='c' else BODY),e+HU*0.4,(2.4 if inner else 2.0)+1.6*(h>11),500+(p@e)
    if k in('hed','jaw'):
        t=p-ns; r=np.linalg.norm(t); sd=abs(y); cheek=math.exp(-((h+3.4)/3.6)**2)*math.exp(-((b-0.5)/4.4)**2)*(sd>4.5); crown=math.exp(-((h-7)/3)**2-(b/5)**2-(y/3.6)**2); lip=h<-3.0+0.12*max(0,b-8) and b>2; brow=1.6<h<5.4 and 3.4<b<9.4 and 1.4<sd<6.4; old=lip or (b>12.5 and rs.random()<0.8) or k=='jaw' or (cheek>0.35 and h<-1.0) # an old wolf is grey round the mouth
        t=t/max(r,1e-3)+SD*np.sign(y)*1.0*cheek-HU*0.5*cheek+HU*1.0*crown; return (PALE if old and V!='c' or (V=='b' and brow) else BODY),t,1.1+0.10*min(r,15)+5.2*cheek+2.6*crown,300+r
    q,u=seg(p,nk); mane=np.clip(1.25-abs(u-0.55)*1.1,0,1)*(q<11.5)*(p[0]>nk[0][0]-7); top=nn[2]>0.62 and p[2]>feet[0][2]+26; near=np.linalg.norm(feet-p,axis=1).min()<5.2; low=p[2]<20; chest=nn[0]>0.55 and p[0]>13 and p[2]>16
    if mane>0.25: back=nk[1]-nk[2]; back/=np.linalg.norm(back); return (PALE if V=='b' and chest else BODY),back+np.array((0,0.35*np.sign(p[1]),-0.75+1.1*(nn[2]>0.5))),5.2+5.0*mane,150+u*60
    if top: return BODY,np.array((-1.0,0.1*np.sign(p[1]),0.42)),4.6+3.4*math.exp(-((p[0]-6)/9)**2),120+p[0]
    if near or low: return (PALE if V=='b' and near else BODY),np.array((-0.28,0.1*np.sign(p[1]),-1.0)),1.5 if near else 2.6+0.05*p[2],60-p[2]
    return BODY,np.array((-0.85,0.15*np.sign(p[1]),-0.62)),4.4+(1.6 if nn[2]<-0.2 else 0),100-p[2]*0.5
near=np.where(solid,Z,1e6); T=[]; step=max(7,int(px*0.46))
for gy in range(0,H,step):
    for gx in range(0,W,step):
        x,y=int(gx+rs.uniform(0,step)),int(gy+rs.uniform(0,step))
        if x>=W or y>=H or not skb[y,x]: continue
        p,nn,o=X[y,x],Ns[y,x],O[y,x]; pal,t,L,order=region(p,o,nn); t=t/np.linalg.norm(t); t=t-nn*(t@nn)+nn*0.40; L*=px*rs.uniform(0.72,1.25); v=np.array((t@R,-(t@U_)))*L; l=float(np.hypot(*v))
        if l<4: continue
        if any(0<=b<H and 0<=a<W and (near[b,a]<near[y,x]-0.03 or nose[b,a] or fang[b,a]) for a,b in((int(x+v[0]*s),int(y+v[1]*s)) for s in(0.35,0.7,1.0))): v*=0.35; l*=0.35
        k=kl[y,x]+rs.normal()*(0.07 if pal is BODY else 0.17); e,lf=edge[y,x]+rs.normal()*0.05,left[y,x]; col=pal[2] if k>0.88 else pal[1] if k>0.46 else pal[0]; kind=0
        if pal is BODY: 
            if e>0.71 and lf>0.42: col=RIM[0] if e>0.84 else RIM[1]
            elif e>0.74 and lf<-0.42: col=RIM[2]
            if V=='a' and not OUT and oname.get(o)=='bod' and p[1]<2: # the fur round the ribs catches the light from inside
                q=rib_e(p); kind=1 if q<1.45 else 0
                if q<REACH and rs.random()<(REACH-q)*(0.95 if HOT else 1.5): col=EMB[2] if HOT and q<1.25 and rs.random()<0.45 else EMB[1] if q<(1.6 if HOT else 1.14) else EMB[0]
        j_=1+rs.normal()*0.07; T.append((order,-near[y,x],x,y,v,l,tuple(min(255,max(0,q_*j_)) for q_ in col),pal,kind))
zq=np.array([t[1] for t in T]); zb=np.round((zq-zq.min())/0.05); T=[T[i] for i in np.lexsort((-np.array([t[0] for t in T]),zb))]; print(len(T),'tufts')
lv=np.where((kl>0.88)[...,None],BODY[2],np.where((kl>0.46)[...,None],BODY[1],BODY[0])); base=np.zeros((H,W,4),np.uint8); base[...,:3]=lv; base[...,3]=skb*255; base[~skb]=0; base=np.ascontiguousarray(base); Q=np.linspace(0,1,9)[:,None]; qd=lambda a,b,c:(1-Q)**2*a+2*Q*(1-Q)*b+Q*Q*c; fx=lambda p:np.round(np.asarray(p)*16).astype(np.int32)
def tuft(im,x,y,v,l,col,ink):
    a=np.array((x,y),float); u=v/l; m=np.array((-u[1],u[0])); b=rs.uniform(-0.25,0.25); w=l*0.17; e=a+v+m*b*l*0.6; h=a+v*0.45-m*b*l*0.1; s=a-u*l*0.30; cv2.fillPoly(im,[fx(np.r_[qd(s,h+m*w*1.7,e),qd(e,h-m*w*1.6,s)])],(*map(int,col),255),cv2.LINE_AA,4)
    if ink: k_=max(0.9,min(2.6,l*0.026)); A2=qd(s+(e-s)*0.15-m*w*0.9,h-m*w*1.15,e); t_=np.sin(np.linspace(0.15,1,9)*math.pi)[:,None]*k_; cv2.fillPoly(im,[fx(np.r_[A2+m*t_,(A2-m*t_)[::-1]])],(*INK,255),cv2.LINE_AA,4)
for _,_,x,y,v,l,col,pal,kind in T: tuft(base,x,y,v,l,col,rs.random()<(0.17 if pal is BODY and l<px*7 else 0.30))
A=base.astype(np.float32)/255; C,a=A[...,:3].copy(),A[...,3].copy(); ink=np.array(INK)/255; Y,XX=np.mgrid[0:H,0:W].astype(np.float32); halo=np.zeros((H,W,3),np.float32); lite=np.zeros((H,W,3),np.float32)
zz=np.where(solid,Z,Z[solid].max()+1); jump=np.maximum(np.abs(2*zz-np.roll(zz,-1,1)-np.roll(zz,1,1)),np.abs(2*zz-np.roll(zz,-1,0)-np.roll(zz,1,0))); ln=(jump>(0.085 if V=='a' else 0.13))&solid&(maximum_filter((~solid).astype(np.uint8),9)==0)&skb; ln=G(maximum_filter(ln.astype(np.float32),5),0.9)
def over(col,m): global C,a; m=np.clip(m,0,1)[...,None]; C=C*(1-m)+np.asarray(col)*m; a=np.maximum(a,m[...,0])
def put(m,col,r=7): over(ink,G(maximum_filter(m.astype(np.float32),r),0.8)); over(col,G(m.astype(np.float32),0.7))
tone=lambda k,*st:(lambda C_:C_)(sum_tone(k,st))
def sum_tone(k,st): # flat tones with clean edges: (colour, threshold, colour, threshold, colour)
    k=G(np.where(np.isfinite(k),k,0).astype(np.float32),1.6); o=np.ones((H,W,3))*np.array(st[0])
    for t,c in zip(st[1::2],st[2::2]): m=np.clip((k-t)/0.05+0.5,0,1)[...,None]; o=o*(1-m)+np.array(c)*m
    return o
def poly(pts): b=np.zeros((H,W),np.uint8); cv2.fillPoly(b,[fx(pts)],255,cv2.LINE_AA,4); return b.astype(np.float32)/255
def stroke(P2,w,col,taper=True):
    P2=np.asarray(P2,float); t=np.linspace(0,1,len(P2)); u=np.linspace(0,1,40); Pq=np.c_[np.interp(u,t,P2[:,0]),np.interp(u,t,P2[:,1])]; g=np.gradient(Pq,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; ww=(w/2*(np.sin(np.clip(u*0.9+0.1,0,1)*math.pi)**0.6 if taper else np.ones(40)))[:,None]; over(np.array(col)/255,poly(np.r_[Pq+m*ww,(Pq-m*ww)[::-1]]))
spot=lambda q,r,s=1.0:np.exp(-((XX-q[0])**2+((Y-q[1])*s)**2)/(r*px)**2)
if V=='c': # a coat of night sky: the dark of the fur becomes deep space, the light stays as silver edges
    nz=sum(G(rs.normal(size=(H,W)).astype(np.float32),px*s)*px*s*w for s,w in((7,1.0),(3.2,0.7),(1.3,0.35))); nz=(nz-nz.min())/np.ptp(nz); band=np.exp(-(((XX-W*0.5)*0.42+(Y-H*0.52))/(H*0.15)+ (nz-0.5)*3.4)**2); lum=C.max(-1); body=(a>0.5)&(lum<0.62)&(maximum_filter(is_('nose').astype(np.uint8),5)==0)
    sky=np.array((0.035,0.045,0.150))*(1-band[...,None])+np.array((0.30,0.12,0.46))*band[...,None]*(0.55+0.9*nz[...,None])+np.array((0.05,0.26,0.44))*np.clip(nz-0.52,0,1)[...,None]*1.7*(1-band[...,None]); mm=G(body.astype(np.float32),0.8)[...,None]; C=C*(1-mm*0.86)+(sky*(0.62+1.35*lum[...,None]))*mm*0.86
    bi=np.nonzero(body&(minimum_filter(a,int(px*1.2))>0.5)); stars=[]
    for i in rs.choice(len(bi[0]),420): r=px*(0.045+0.11*rs.random()**5); x,y=bi[1][i],bi[0][i]; g_=rs.uniform(0.45,1.0); y0_,y1_,x0_,x1_=max(0,y-9),y+10,max(0,x-9),x+10; s_=np.clip((r-np.hypot(XX[y0_:y1_,x0_:x1_]-x,Y[y0_:y1_,x0_:x1_]-y))/1.1+0.5,0,1)[...,None]*g_; C[y0_:y1_,x0_:x1_]=C[y0_:y1_,x0_:x1_]*(1-s_)+np.array((0.86,0.92,1.0))*s_
    con=[(0.30,0.40),(0.37,0.33),(0.45,0.36),(0.52,0.30),(0.60,0.37),(0.57,0.47)]; big=[]
    for i in rs.choice(len(bi[0]),26):
        x,y=bi[1][i],bi[0][i]; 
        if any(math.hypot(x-p_[0],y-p_[1])<px*6.5 for p_ in big): continue
        big.append((x,y)); r=px*rs.uniform(0.7,1.5); st=np.clip(1-(np.abs(XX-x)**0.55+np.abs(Y-y)**0.55)/r**0.55,0,1); over((0.95,0.97,1.0),np.clip(st*3.2,0,1)*0.95); halo+=(spot((x,y),1.0)*0.5)[...,None]*np.array((0.5,0.65,1.0))
C=C*(1-0.85*ln[...,None])+ink*0.85*ln[...,None]; a=np.maximum(a,ln*(a>0.3))
if V=='a' and not OUT: # the ribs: a cage with the sun inside
    p=X; e=np.hypot((p[...,0]-rb['c'][0])/rb['rx'],(p[...,2]-rb['c'][2])/rb['rz']); bod=np.isin(O,objs['bod'])&solid&(p[...,1]<1.5); nz=G(rs.normal(size=(H,W)).astype(np.float32),px*0.8); nz/=nz.std(); e=np.where(bod,e,9)+nz*0.05; ins=np.clip((1.0-e)*rb['rz']*px/2,0,1); hx,hz=p[...,0]-rb['c'][0],p[...,2]-rb['c'][2]
    hot=np.clip(1.08-np.hypot(hx/rb['rx']*0.95,(hz+1.5)/rb['rz']*0.9)+nz*0.05,0,1)[...,None]; ramp=lambda h:np.where(h>0.74,(1.0,0.97,0.78),np.where(h>0.50,(1.0,0.82,0.32),np.where(h>0.27,(0.98,0.52,0.10),(0.66,0.17,0.05)))); over(ramp(hot),ins)
    t=(hx+0.030*(hz-7.0)**2-2.0)/5.0; fr=np.abs((t%1)-0.5); thick=0.17+0.07*np.clip(np.abs(hz)/rb['rz'],0,1); aa=0.045; bone=np.clip((thick-fr)/aa,0,1)*ins; rim=np.clip((thick+0.055-fr)/aa,0,1)*ins; over(ink,rim); lit=np.clip((fr-thick*0.45)/0.06,0,1)*np.clip(((t%1)-0.5)*np.sign(-hx)*-20,0,1); over(np.where((np.abs(hz)<6)[...,None],(0.23,0.12,0.24),(0.14,0.10,0.27)),bone); over((0.86,0.36,0.10),bone*lit*0.9)
    b2=np.dstack([(C*255).astype(np.uint8),(a*255).astype(np.uint8)]).copy(); b2=np.ascontiguousarray(b2) # tufts again, over the edge of the opening
    for _,_,x,y,v,l,col,pal,kind in T:
        if kind and 0.99<rib_e(X[y,x])+rs.normal()*0.02<1.40: q=np.array((x,y),float); c0=pr((rb['c'][0],X[y,x][1],rb['c'][2])); g=(c0-q); g/=np.linalg.norm(g); v2=v*0.66+g*l*0.06; tuft(b2,x,y,v2,float(np.hypot(*v2)),col if rs.random()<0.8 else BODY[1],rs.random()<0.35)
    C=b2[...,:3].astype(np.float32)/255; c0=pr((rb['c'][0],-9.5,rb['c'][2])); halo+=spot(c0,15,1.15)[...,None]*np.array((1.0,0.56,0.14))*0.75; lite+=spot(c0,12,1.2)[...,None]*np.array((0.40,0.17,0.03)); under=(Ns@np.array((0.25,0,-0.97)))*skb; lite+=np.clip(under,0,1)[...,None]*spot(c0+np.array((0,px*13)),17)[...,None]*np.array((0.42,0.17,0.04))
if maw.any(): put(maw,tone(sh,(0.52,0.10,0.08),0.35,(0.98,0.50,0.12)) if V=='a' else tone(sh,(0.16,0.04,0.16),0.35,(0.44,0.10,0.30)),5)
if fang.any(): put(fang,tone(sh,(0.74,0.66,0.72),0.25,(1.0,0.98,0.90)),5)
nh=(key*0.6+d*0.6); put(nose,tone(np.where(nose,N@(nh/np.linalg.norm(nh)),0),(0.05,0.035,0.09),0.80,(0.16,0.13,0.24),0.955,(0.80,0.83,1.0)))
CLW={'a':(235,222,205),'b':(214,220,244),'c':(196,206,255)}[V]
for q0,q1 in MT['claws']:
    a0,a1=pr(q0),pr(q1); yq,xq=int(np.clip(a0[1],0,H-1)),int(np.clip(a0[0],0,W-1))
    if near[yq,xq]<1e5 and np.linalg.norm(X[yq,xq]-np.array(q0))>4.5: continue
    g=a1-a0; m=np.array((-g[1],g[0]))/np.linalg.norm(g); w=px*0.62; g2=g+np.array((0,px*0.5)); a1=a0+g2; m=m if m[1]<0 else -m; b=poly(np.r_[qd(a0+m*w,a0+g2*0.62+m*w*1.25,a1),qd(a1,a0+g2*0.45-m*w*0.35,a0-m*w*0.8)]); over(ink,np.clip(G(maximum_filter(b,max(3,int(px*0.36)|1)),0.8),0,1)); over(np.array(CLW)/255,b)
for i,m in enumerate(MT['mouth']):
    if (V!='b' and not CALM) or (np.array(MT['eyes'][i]['n'])@d)<-0.1: continue
    stroke(pr(m),px*0.55,INK)
for m in MT['scar'][:{'a':2,'b':0,'c':0}[V]]: stroke(pr(m),px*1.0,INK); stroke(pr(m),px*0.55,(214,170,196) if V=='a' else (170,184,240))
EYES9=[]; gl=np.zeros((H,W),np.float32); IR={'a':((0.92,0.34,0.03),(1.0,0.93,0.45)),'b':((0.78,0.44,0.06),(1.0,0.92,0.52)),'c':((1.0,0.62,0.10),(1.0,1.0,0.86))}[V]
for E in MT['eyes']:
    if np.array(E['n'])@d<0.02: continue
    i_,t_,o_,l_=(pr(E[k]) for k in('in','top','out','low')); c=(i_+o_)/2; ax=o_-i_; ln_=float(np.linalg.norm(ax)); ax/=ln_; upv=np.array((ax[1],-ax[0])); upv*=-np.sign(upv[1]) if upv[1]>0 else 1; hT={'a':0.20,'b':0.32,'c':0.40}[EV]*ln_; hB={'a':0.36,'b':0.34,'c':0.38}[EV]*ln_; EYES9.append([*map(float,c),float(ln_/2),float(hT+hB)*0.62,float(math.atan2(ax[1],ax[0]))]); shut=V=='c' and E['s']>0
    almond=lambda g:np.r_[qd(i_-ax*g*1.5,c+upv*(hT*1.9+g)+ax*ln_*0.10,o_+ax*g*1.3),qd(o_+ax*g*1.3,c-upv*(hB*1.75+g)+ax*ln_*0.02,i_-ax*g*1.5)]
    if shut and np.array(E['n'])@d<0.45: continue
    if shut: stroke([i_+upv*ln_*0.05,c-upv*hB*0.55,o_+upv*ln_*0.04],px*0.85,INK); stroke([i_+upv*ln_*0.16,c-upv*hB*0.34,o_+upv*ln_*0.15],px*0.4,(110,126,214)); continue
    over(ink,poly(almond(px*0.62))); b=poly(almond(0)); v_=((XX-c[0])*upv[0]+(Y-c[1])*upv[1])/(hT+hB); u_=((XX-c[0])*ax[0]+(Y-c[1])*ax[1])/ln_; t=np.clip(0.55-v_*1.5,0,1)[...,None]; over(np.array(IR[0])*(1-t)+np.array(IR[1])*t,b)
    pu=-0.02; big=float(np.linalg.norm(pr(hc+HU*3)-pr(hc)))/3; hu=pr(hc+HU*3)-pr(hc); hu/=np.linalg.norm(hu); hs=np.array((-hu[1],hu[0])); thin=float(np.clip(ln_/(big*7.2),0.45,1.0)); pc=c+ax*ln_*0.01; qx,qy=(XX-pc[0])*hs[0]+(Y-pc[1])*hs[1],(XX-pc[0])*hu[0]+(Y-pc[1])*hu[1]; rr=np.hypot(qx/({'a':0.62,'b':1.25,'c':0.7}[EV]*big*thin),qy/({'a':2.0,'b':1.55,'c':1.8}[EV]*big)); aa=5.0/ln_*2
    if V!='c': over((0.07,0.03,0.09),np.clip((1-rr)/aa,0,1)*b); over((1,1,1),np.clip((1-np.hypot(qx+0.95*big*thin*np.sign(hs[0]),qy-0.85*big)/(0.55*big*thin**0.5))*big*0.4,0,1)*b)
    else: # the piece of the sun, looking out
        th=np.arctan2(v_*(hT+hB),(u_-pu)*ln_); rad=np.hypot((u_-pu)*ln_,(v_+0.05)*(hT+hB))/ln_; fl_=(np.abs(XX-c[0])/(ln_*0.44))**0.5+(np.abs(Y-c[1])/(ln_*0.34))**0.5; dg=((np.abs(XX-c[0]+Y-c[1]))/(ln_*0.30))**0.5+((np.abs(XX-c[0]-Y+c[1]))/(ln_*0.30))**0.5; over((1.0,1.0,0.96),np.clip((1-np.minimum(fl_,dg))*6,0,1)*b); over((1.0,1.0,0.96),np.clip((0.125-rad)*ln_/2,0,1)*b); halo+=spot(c,9)[...,None]*np.array((1.0,0.66,0.22))*1.1; halo+=(np.exp(-np.abs(Y-c[1])/(px*0.32))*np.exp(-np.abs(XX-c[0])/(px*5.2)))[...,None]*np.array((1.0,0.82,0.45))*1.4; lite+=spot(c,7.5)[...,None]*np.array((0.55,0.30,0.06))
    over((0.02,0.01,0.05),b*np.clip((v_-0.20)/0.16,0,1)*0.55); gl+=b; br=[i_+upv*(hT*0.9+px*0.2)-ax*px*0.6,c+upv*(hT+px*(0.95 if EV!='b' else 1.3)),o_+upv*(px*(0.9 if EV!='b' else 0.6))+ax*px*1.4]; stroke(br,px*(1.15 if EV!='b' else 0.7),INK)
if bark.any(): # the crown: old wood, lit from between
    sc=pr(MT['sun']); toS=np.array(MT['sun'])-X; toS/=np.maximum(np.linalg.norm(toS,axis=-1,keepdims=True),1e-3); wl=(N*toS).sum(-1); gr=G(rs.normal(size=(H,W)).astype(np.float32),(px*0.35,1.2)); gr/=gr.std(); k=wl+0.16*gr; dist=np.linalg.norm(X-np.array(MT['sun']),axis=-1); warm=np.clip(1.5-dist/16,0,1)
    put(bark,np.where(((k>0.50)&(warm>0.25))[...,None],(1.0,0.74,0.30),np.where((k>0.05)[...,None],(0.44,0.27,0.22),(0.17,0.11,0.17))),7); bl=((jump>0.03)&bark)|((edge*0+left)<-9); over(ink,G(maximum_filter(bl.astype(np.float32),3),0.8)*0.9)
    for q0,q1 in MT.get('leaves',[]): # the last few leaves
        if rs.random()<0.35: continue
        a0,a1=pr(q0),pr(q1); g=a1-a0; g=g/np.linalg.norm(g)*px*rs.uniform(2.2,3.2); m=np.array((-g[1],g[0]))*0.30; b=poly(np.r_[qd(a0,a0+g*0.45+m*1.7,a0+g),qd(a0+g,a0+g*0.45-m*1.7,a0)]); ne=np.linalg.norm(a0-sc)<px*17; over(ink,np.clip(G(maximum_filter(b,6),0.8),0,1)); over((1.0,0.66,0.22) if ne and rs.random()<0.6 else (0.72,0.30,0.16) if rs.random()<0.5 else (0.36,0.42,0.66),b); stroke([a0,a0+g*0.85],px*0.16,INK)
    dx,dy=(XX-sc[0])/px,(Y-sc[1])/px; r=np.hypot(dx,dy); th=np.arctan2(dy,dx); tongue=0
    for i in range(17): t0=i/17*2*math.pi+rs.normal()*0.10; ln2=rs.uniform(1.5,3.9)*(1.25 if math.sin(t0)<0 else 0.8); w0=rs.uniform(0.15,0.24); da=(th-t0+math.pi)%(2*math.pi)-math.pi-0.055*(r-4.0)*(1 if i%2 else -1); tongue=np.maximum(tongue,(1-np.abs(da)/w0)*ln2)
    edge_=4.15+np.maximum(tongue,0); over((0.95,0.45,0.08),np.clip((edge_-r)*px/1.3,0,1)); over((1.0,0.76,0.24),np.clip((4.1+np.maximum(tongue-0.9,0)*0.72-r)*px/1.3,0,1)); over((1.0,0.93,0.58),np.clip((3.55+np.maximum(tongue-2.0,0)*0.4-r)*px/1.3,0,1)); over((1.0,1.0,0.90),np.clip((2.7-r)*px/1.3,0,1)); SUNR=np.clip((8.5-r)/1.0,0,1)
    halo+=np.exp(-(r/9)**2)[...,None]*np.array((1.0,0.68,0.24))*1.1+np.exp(-(r/22)**2)[...,None]*np.array((1.0,0.50,0.14))*0.42; lite+=np.exp(-(r/17)**2)[...,None]*np.array((0.34,0.17,0.04)); lite+=(np.clip((Ns*toS).sum(-1),0,1)*skb*np.exp(-(r/36)**2))[...,None]*np.array((0.42,0.22,0.06))
if V=='a' and not OUT:
    lite+=sum(spot(pr(q),5)[...,None]*np.array((0.30,0.12,0.02)) for q in(tl[-6],)); halo+=spot(pr(tl[-5]),9,0.8)[...,None]*np.array((1.0,0.45,0.10))*0.55; mo=pr(ns-fw*8-HU*6); halo+=spot(mo,8)[...,None]*np.array((1.0,0.45,0.10))*(0.0 if CALM else 0.5); bi=np.nonzero(skb&(Ns[...,2]>0.6))
    for i in range(0 if HOW else 46): # sparks off her back; in the game they fly by themselves
        j=rs.integers(len(bi[0])); q=np.array((bi[1][j],bi[0][j]),float)+np.array((-abs(rs.normal())*5,-abs(rs.normal())*9-1.5))*px; s=px*rs.uniform(0.16,0.46); g=np.array((-0.5+rs.normal()*0.3,-1.0)); g*=s*rs.uniform(1.0,2.6); m=np.array((-g[1],g[0]))/np.linalg.norm(g)*s*0.62; over((1.0,rs.uniform(0.5,0.9),rs.uniform(0.15,0.45)),poly(np.r_[qd(q-g,q+m*1.6,q+g),qd(q+g,q-m*1.6,q-g)]))
if V=='c': # her feet and her tail come apart into smoke and stars
    fl=max(pr(f)[1] for f in MT['feet']); fade=np.zeros((H,W),np.float32); lz=np.where(solid,X[...,2],0); lz=G(lz,px*0.3)
    te=pr(tl[-1])
    for i in range(34): f_=i/33; q=te+np.array((-0.75*f_-0.05+0.22*math.sin(f_*5),-1.25*f_**0.85+0.10))*px*18+rs.normal(size=2)*px*(0.9+1.6*f_); l=px*(5.6-4.2*f_)*rs.uniform(0.75,1.2); an=-1.95-0.5*math.cos(f_*5)+rs.normal()*0.22; g=np.array((math.cos(an),math.sin(an)))*l; m=np.array((-g[1],g[0]))/l*px*(0.75-0.42*f_)*rs.uniform(0.7,1.2); bd=np.array((g[1],-g[0]))*0.12*(1 if i%2 else -1); b=poly(np.r_[qd(q-g*0.5,q+m*1.8+bd,q+g*0.6),qd(q+g*0.6,q-m*1.4+bd,q-g*0.5)]); put(b>0.5,np.array(((0.13,0.13,0.40),(0.25,0.22,0.62),(0.46,0.54,0.94),(0.80,0.87,1.0))[rs.choice(4,p=(0.3,0.33,0.25,0.12))]),5)
    for f in MT['feet']:
        c=pr((f[0]+2,f[1],1.0)); halo+=(np.exp(-(((XX-c[0])/(px*10))**2+((Y-c[1])/(px*2.6))**2)))[...,None]*np.array((0.40,0.50,1.0))*0.55
        for i in range(34): q=c+np.array((-abs(rs.normal())*9+4,-abs(rs.normal())*2.6+1.2))*px; r_=px*(0.09+0.22*rs.random()**3); halo+=(np.clip((r_-np.hypot(XX-q[0],Y-q[1]))/1.1+0.3,0,1)*rs.uniform(0.7,1.2))[...,None]*np.array((0.80,0.88,1.0))
halo+=(G(gl,px*0.8)*0.6+G(gl,px*2.4)*0.9)[...,None]*np.array((1.0,0.58,0.15)); keep=1-np.clip(gl,0,1)[...,None]*0.9; C=1-(1-C)*(1-np.clip((halo*0.34+lite)*keep,0,0.85)); a=np.clip(a,0,1); o_=np.clip(G(maximum_filter(a,7),0.8)*1.15,0,1); o_=o_*(1-SUNR)+a*SUNR if V=='b' else o_; af=np.maximum(a,o_); body=C*a[...,None]+ink*(1-a[...,None]); os.makedirs(W_+'nim/anime',exist_ok=True)
if HOW: # trimmed, with joints: r of -map: the tail and the mane, which swing; -bone: r the head, g the tail, b the lower jaw
    yb,xb=np.nonzero(solid); q_=int(px*8.5); BX=tuple(int(v) for v in (max(0,xb.min()-q_),max(0,yb.min()-q_),min(W,xb.max()+q_),min(H,yb.max()+q_))); near_=lambda ks:G(maximum_filter(np.isin(O,sum((objs.get(k,[]) for k in ks),[])).astype(np.float32),int(px*1.6)|1),px*0.5); hd_=near_(('hed','jaw','ear')); tl_=near_(('tl',)); jw_=near_(('jaw',)) if 'jaw' in objs else hd_*0
    nk_=pr(nk[1]); ax_=pr(nk[2])-nk_; ax_/=np.linalg.norm(ax_); al_=((XX-nk_[0])*ax_[0]+(Y-nk_[1])*ax_[1])/px; hd_=np.maximum(hd_*sm(-1,7,al_),sm(-3,9,al_)*(np.hypot(XX-nk_[0],Y-nk_[1])<px*17)*(1-np.clip(tl_,0,1))*(Y<pr((12,0,22))[1])); hd_=G(hd_.astype(np.float32),px*1.1); root=pr(tl[2]); tip=pr(tl[-1]); far_=np.clip(np.hypot(XX-root[0],Y-root[1])/np.hypot(*(tip-root)),0,1); tl_=np.clip(tl_,0,1)*sm(0.02,0.34,far_); mane_=np.exp(-((al_+4)/6)**2)*(np.hypot(XX-nk_[0],Y-nk_[1])<px*14)*0.22*(1-hd_)
    gm=np.where(np.isin(O,objs['tl']),0,1); f8=lambda q:Image.fromarray((np.clip(G(q.astype(np.float32),2),0,1)*255).astype(np.uint8)).crop(BX).resize(((BX[2]-BX[0])//5,(BX[3]-BX[1])//5),Image.BILINEAR); fc=np.sqrt(np.clip(1-((XX-pr(hc+fw*7)[0])/(px*9))**2-((Y-pr(hc+fw*7)[1])/(px*9))**2,0,1)); R_=W_+'nim/anime/rig/w-%s'%{'sun':'calm' if CALM else 'sun','hot':'hot','out':'out'}[HOW]
    Image.fromarray((np.dstack([body,af]).clip(0,1)*255).astype(np.uint8)).crop(BX).save(R_+'.png'); Image.merge('RGB',[f8(np.maximum(tl_*far_**1.3,mane_)),f8(XX*0),f8(fc)]).save(R_+'-map.png'); Image.merge('RGB',[f8(hd_),f8(tl_),f8(jw_*sm(-2,6,((XX-pr(hc)[0])*ax_[0]+(Y-pr(hc)[1])*ax_[1])/px))]).save(R_+'-bone.png')
    o9=np.array(BX[:2],float); at=lambda p:[round(float(v),1) for v in np.asarray(p)-o9]; ribs_=pr((rb['c'][0],-9.5,rb['c'][2])); json.dump({'w':BX[2]-BX[0],'h':BX[3]-BX[1],'px':float(px),'foot':at((ribs_[0]+px*3,max(pr(f)[1] for f in feet)+px*1.5)),'neck':at(nk_),'root':at(root),'tip':at(tip),'ribs':at(ribs_),'mouth':at(pr(ns-fw*8-HU*6)),'nose':at(pr(ns)),'hip':at(pr((-18,0,24))),'eyes':[[*at(e[:2]),*[round(v,2) for v in e[2:]]] for e in EYES9]},open(R_+'.json','w')); print(HOW,open(R_+'.json').read()); sys.exit()
Image.fromarray((np.dstack([body,af]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/%s.png'%n)
hm=np.clip(halo.max(-1),0,1); Image.fromarray((np.dstack([halo/np.maximum(hm,1e-3)[...,None],hm*0.8]).clip(0,1)*255).astype(np.uint8)).save(W_+'nim/anime/%s-glow.png'%n); json.dump({'px':float(px),'w':W,'h':H,'foot':float(max(pr(f)[1] for f in feet)+1.5*px)},open(W_+'nim/anime/%s.json'%n,'w'))
