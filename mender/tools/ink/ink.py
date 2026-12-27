import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
# Ink drawing of a place: true outlines from the 3D shapes, flat tones from the finished picture. ink.py <place>
import sys, numpy as np, cv2, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter, minimum_filter
S=W; n=sys.argv[1]; GEO={'gallery2':'gallery','hockday':'hock'}.get(n,n); PIC={'gallery2':'gallery'}.get(n,n); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
f=OpenEXR.File(S+'b3d/lines/%s.exr'%GEO); P={}
for part in f.parts:
    for k,c in part.channels.items(): P[k]=np.asarray(c.pixels,np.float32)
if len(sys.argv)>2: print({k:v.shape for k,v in P.items()}); sys.exit()
g=lambda s:next(v for k,v in P.items() if s in k)
N=np.stack([g('Normal.'+c) for c in 'XYZ'],-1); Z=g('Depth.Z'); I=g('Object Index'); A=g('Diffuse Color')
Z=Z[...,0] if Z.ndim==3 else Z; I=I[...,0] if I.ndim==3 else I; N=N[...,:3]; A=A[...,:3]; H,W=Z.shape; Z=np.minimum(Z,400)
if n=='vault': N=np.stack([cv2.medianBlur(cv2.medianBlur(np.ascontiguousarray(N[...,i]),5),5) for i in range(3)],-1); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-3) # smooth blankets
def step(a,r=1): return np.maximum(np.abs(a-np.roll(a,-r,1)),np.abs(a-np.roll(a,-r,0)))
far=sm(60,14,Z) # lines get lighter with distance
zi=1/np.maximum(Z,0.3); lap=np.abs(4*zi-np.roll(zi,1,0)-np.roll(zi,-1,0)-np.roll(zi,1,1)-np.roll(zi,-1,1))/zi
dz=step(np.log(np.maximum(Z,0.3))); sil=sm(0.05,0.12,dz)*sm(0.02,0.06,lap); idl=(step(I)>0.5)*sm(0.004,0.02,np.maximum(lap,step(N[...,0])*0.1+step(N[...,2])*0.1)); nd=1-np.minimum((N*np.roll(N,-1,1)).sum(-1),(N*np.roll(N,-1,0)).sum(-1)); crease=sm(0.25,0.6,nd)
def clean(m,least): # drop specks that come from rough surfaces, keep real lines
    c,l,st,_=cv2.connectedComponentsWithStats((m>0.3).astype(np.uint8),connectivity=8); w=np.maximum(st[:,2],st[:,3]); ok=(w>=least); ok[0]=False; return m*ok[l]
crease=clean(np.maximum(crease,0),22)
A8=(np.clip(A,0,1)**0.45*255).astype(np.uint8); A8=cv2.medianBlur(cv2.medianBlur(A8,9),9); al=np.log(A8.astype(np.float32)/255+0.12); tex=sm(0.22,0.5,step(al,2).max(-1))*(1-(idl>0.3)); tex=clean(tex,40) # painted stripes
def fat(m,r): return G(maximum_filter(m.astype(np.float32),2*r+1),0.7) if r else G(m.astype(np.float32),0.6)
ink=np.maximum.reduce([fat(sil,2)*(0.5+0.5*far),fat(idl,1)*(0.35+0.65*far),fat(crease,1)*(0.25+0.75*far)*0.95,fat(tex,1)*0.8*far])
# tones
B=np.asarray(Image.open(REPO+'art3d/room/%s.webp'%n).convert('RGB') if '-src' not in sys.argv and n not in('loft','gallery','vault','gallery2','hockday') else Image.open(S+'b3d/rmf/%s.png'%PIC).convert('RGB')); B=cv2.resize(cv2.cvtColor(B,cv2.COLOR_RGB2BGR),(W,H),interpolation=cv2.INTER_CUBIC)
if n=='hockday': y_,x_=np.mgrid[0:H,0:W].astype(np.float32); d_=np.hypot((x_/W-0.5)*1.15,(y_/H-0.52)*0.95); B=np.clip(B/(1-0.75*np.clip((d_-0.3)/0.45,0,1)**1.6)[...,None].clip(0.3,1),0,255).astype(np.uint8) # daylight reaches the corners too
for _ in range(4): B=cv2.bilateralFilter(B,9,34,9)
B=cv2.pyrMeanShiftFiltering(B,12,16); L=cv2.cvtColor(B,cv2.COLOR_BGR2LAB).astype(np.float32); l=L[...,0]/255
k=6.5; q=np.floor(l*k); fr=l*k-q; t=(q+sm(0.42,0.58,fr))/k; t=0.75*t+0.25*l; t=np.clip((t-0.10)*1.28,0,1); L[...,0]=t*255; sat=0.95 if n=='hock' else 1.3; L[...,1:]=128+(L[...,1:]-128)*sat; C=cv2.cvtColor(np.clip(L,0,255).astype(np.uint8),cv2.COLOR_LAB2RGB).astype(np.float32)/255
sky=(n not in('loft','gallery','vault','gallery2','hockday'))&(I==np.bincount(I[:60].astype(int).ravel()).argmax())|((Z>100)&(n=='hock')); y,x=np.mgrid[0:H,0:W].astype(np.float32)
lit=sm(0.80,0.95,l) # lights stay clean
if n=='hockday': sky=(I==np.bincount(I[:60].astype(int).ravel()).argmax())|(Z>100); em=(A.sum(-1)<0.03)&(l>0.70)&~sky; lit=em.astype(np.float32)*0
ink*=1-0.9*lit; ink*=1-minimum_filter(sky.astype(np.float32),9)
if sky.any() and n not in('x','hockday'): # a clean night sky with stars, a few flat clouds and a pale moonlit horizon
    base=y[sky].max(); t_=np.clip(y/min(base,H*0.5),0,1); u=t_[...,None]; grad=np.array((0.045,0.06,0.17))*(1-u)+np.array((0.25,0.20,0.43))*u; rs=np.random.default_rng(5)
    cl=G(rs.normal(size=(H,W)).astype(np.float32),(26,95)); cl/=cl.std(); cl=sm(0.55,0.62,cl)*0.5+sm(1.15,1.22,cl)*0.5; grad=grad*(1+0.42*cl[...,None])+np.array((0.02,0.01,0.03))*cl[...,None]
    st=np.zeros((H,W),np.float32)
    for _ in range(70): a,b=int(rs.integers(W)),int(rs.integers(int(H*0.42))); cv2.circle(st,(a,b),int(rs.integers(1,4)),float(rs.uniform(0.4,1)),-1,cv2.LINE_AA)
    grad=grad+(G(st,0.7)*(1-cl))[...,None]*np.array((1,0.95,0.8)); C=np.where(G(sky.astype(np.float32),0.8)[...,None]>0.5,grad,C); lit=lit*(1-sky)
if n=='alley': # the arch at the end opens on more night, not on daylight
    m=(x>655)&(x<850)&(y>560)&(y<825)&(l>0.70); m=G(maximum_filter(m.astype(np.float32),7),1.2); v=np.clip((y-575)/240,0,1)[...,None]; far_=np.array((0.10,0.09,0.27))*(1-v)+np.array((0.86,0.47,0.17))*v
    for a,b,c in((640,700,690),(700,665,745),(742,715,790),(785,680,860)): # rooftops beyond
        h_=b-26*np.maximum(0,1-np.abs(x-(a+c)/2)/((c-a)/2)); far_=np.where(((x>=a)&(x<=c)&(y>h_))[...,None],np.array((0.085,0.05,0.12))*(1-0.55*v)+np.array((0.42,0.19,0.10))*0.55*v,far_)
    for a,b in((662,722),(716,694),(732,728),(764,742),(806,706),(826,742),(716,762),(806,772)): far_=np.where(((np.abs(x-a)<5)&(np.abs(y-b)<8))[...,None],np.array((1.0,0.78,0.36)),far_)
    C=C*(1-m[...,None])+far_*m[...,None]; lit=lit*(1-m)
 
if n in('gallery','gallery2'): # four hundred lights, and one far too bright: warm bottles, cool marble, a glow at the end of the carpet
    A_=A.sum(-1); jars=sm(0.42,0.62,l)*(A_<0.03)*(Z<15.6); big=(A_<0.03)&(Z>15.6)&(np.abs(x-750)<190)&(y>560)&(y<1030); lum=C.mean(-1,keepdims=True); C=(C**1.12)*np.array((0.80,0.70,0.74))+np.array((0.010,0.012,0.05))*(1-lum); gray=((A.max(-1)-A.min(-1))<0.05)&(A_>0.03); gm_=G(gray.astype(np.float32),1.0)[...,None]; lu=C.mean(-1,keepdims=True); cool=lu*0.62+C*0.38; C=C*(1-gm_)+(cool*np.array((0.86,0.86,1.10))*1.02)*gm_; g_=np.clip(np.hypot((x-750)/120,(y-830)/150),0,1)[...,None]; core=np.array((1.0,0.97,0.80))*(1-g_)+np.array((1.0,0.74,0.26))*g_; m=G(big.astype(np.float32),0.7)[...,None]; C=C*(1-m)+core*m; ink=ink*(1-big*0.85); jr=G(jars.astype(np.float32),0.8)[...,None]; t_=np.clip((l-0.42)/0.4,0,1)[...,None]; C=C*(1-jr)+(np.array((0.98,0.62,0.20))*(1-t_)+np.array((1.0,0.93,0.66))*t_)*jr; hal=np.exp(-(np.hypot((x-750)/300,(y-830)/330))**2)[...,None]; C=1-(1-C)*(1-hal*np.array((0.40,0.22,0.06))*(Z>9)[...,None]); lit=np.maximum(jars*0.55,big*1.0).astype(np.float32)
if n=='gallery2': # the same hall with every bottle empty: one lamp, and long blue dark
    d_=np.hypot((x-750)/520,(y-830)/560); hl=np.exp(-d_**2*1.5)[...,None]; lum=C.mean(-1,keepdims=True); cold=lum*np.array((0.20,0.25,0.46))+np.array((0.010,0.014,0.045)); warm_=(lum*0.35+C*0.65)*np.array((1.0,0.82,0.66)); keep=C.copy(); C=cold*(1-hl*0.9)+warm_*hl*0.95
    glass=np.array((0.075,0.10,0.20))*(1-hl)+np.array((0.42,0.27,0.16))*hl; hi=sm(0.70,0.88,l)[...,None]*np.array((0.20,0.26,0.42)); jr=G((sm(0.42,0.62,l)*(A.sum(-1)<0.03)*(Z<15.6)).astype(np.float32),0.8)[...,None]; C=C*(1-jr)+(glass+hi*0.8)*jr; C=C*(1-m)+keep*m; fl_=((A.sum(-1)<0.03)&(Z<15.6)&(l>0.42)); lit=(big*1.0).astype(np.float32)
if n=='hockday': # the first morning in twenty years. The roofs were green and red all along
    lum=C.mean(-1,keepdims=True); C=np.clip((C-lum)*1.42+lum,0,1)**0.86*np.array((1.06,1.0,0.94)); far_=np.clip((Z-22)/60,0,1)[...,None]*0.34; C=C*(1-far_)+np.array((1.0,0.84,0.70))*far_
    e_=G(em.astype(np.float32),0.7)[...,None]; clock=(np.hypot(x-750,y-878)<112)&(Z>30); gl=0.5+0.5*np.sign(np.sin((x+y)*0.045)); win=(np.array((0.33,0.47,0.62))*(1-0.22*gl[...,None])+np.array((0.70,0.80,0.86))*0.22*gl[...,None]); C=C*(1-e_)+win*e_; ck=G((clock&em).astype(np.float32),0.7)[...,None]; C=C*(1-ck)+np.array((1.0,0.95,0.82))*ck
    fg=G(((Z<12)).astype(np.float32),1.5)[...,None]; C=C*(1-fg)+np.clip(C**0.80*np.array((1.26,1.02,0.86)),0,1)*fg; ink=ink*0.92
    t_=np.clip(y/(H*0.62),0,1)[...,None]; top,mid_,low=np.array((0.34,0.56,0.88)),np.array((0.86,0.80,0.84)),np.array((1.0,0.76,0.48)); grad=np.where(t_<0.55,top+(mid_-top)*(t_/0.55),mid_+(low-mid_)*((t_-0.55)/0.45)); rs=np.random.default_rng(8); cl=G(rs.normal(size=(H,W)).astype(np.float32),(34,120)); cl/=cl.std(); c1=sm(0.70,0.78,cl)[...,None]; up=sm(0.0,0.10,cl-np.roll(cl,-26,0))[...,None]; grad=grad*(1-c1)+(np.array((1.0,0.76,0.62))*up+np.array((1.0,0.96,0.90))*(1-up))*c1
    sx,sy=1262,1235; ds=np.hypot(x-sx,y-sy); grad=1-(1-np.clip(grad,0,1))*(1-np.exp(-(ds/420)**2)[...,None]*np.array((0.75,0.42,0.10))); grad=np.where((ds<96)[...,None],np.array((1.0,0.98,0.86)),grad); sk=G(sky.astype(np.float32),0.8)[...,None]; C=np.where(sk>0.5,grad,C); ink=ink*(1-minimum_filter(sky.astype(np.float32),9))
    lit=(sky&(ds<96)).astype(np.float32)
if n=='vault': # cold blue stone and sheets, and the only warm thing is what is in the glass
    A_=A.sum(-1); em=cv2.morphologyEx(((A_<0.03)&(l>0.46)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0; em&=A_<0.03; copper=G(((A[...,0]>A[...,2]*2.0)&(A_>0.03)).astype(np.float32),0.8)[...,None]; C0=C; still=em&(np.abs(x-750)<150)&(y>620)&(y<920)&(Z>13); pipe=em&~still; lum=C.mean(-1,keepdims=True); C=(lum*0.55+C*0.45)*np.array((0.64,0.80,1.12)); C=C**1.06+np.array((0.006,0.014,0.045))*(1-lum); C=C*(1-copper)+(lum*0.35+C0*0.65)**1.1*np.array((1.12,0.62,0.42))*copper
    e_=G(em.astype(np.float32),0.8)[...,None]; t_=np.clip((l-0.30)/0.5,0,1)[...,None]; gold=np.array((0.98,0.60,0.16))*(1-t_)+np.array((1.0,0.90,0.52))*t_; g_=np.clip(np.hypot((x-750)/135,(y-810)/150),0,1)[...,None]; core=np.array((1.0,0.96,0.76))*(1-g_)+np.array((1.0,0.68,0.20))*g_; m=G(still.astype(np.float32),0.7)[...,None]; C=C*(1-e_)+gold*e_; C=C*(1-m)+core*m; ink=ink*(1-still*0.85)
    hal=np.exp(-(np.hypot((x-750)/330,(y-820)/300))**2)[...,None]; C=1-(1-C)*(1-hal*np.array((0.46,0.24,0.05))*(Z>7)[...,None]); near=np.clip(G(pipe.astype(np.float32),16)*3.0,0,1)[...,None]; C=1-(1-C)*(1-near*np.array((0.34,0.17,0.03))*(1-e_)); lit=np.maximum(pipe*0.6,still*1.0).astype(np.float32)
if n=='loft': # the back of the big clock, lit by the city's lanterns: dark hands on amber glass, and night everywhere else
    cx,cy,cr=750,687,214; rr=np.hypot(x-cx,y-cy)/cr; disc=(rr<1.0)&(Z>16.0); jars=sm(0.55,0.75,l)*(Z<15.5)*(A.sum(-1)<0.03); jars=G(jars.astype(np.float32),0.7); lum=C.mean(-1,keepdims=True); C=(C**1.22)*np.array((0.70,0.56,0.58))+np.array((0.012,0.014,0.055))*(1-lum); pool=np.exp(-(((x-750)/430)**2+((y-1050)/520)**2)); C*=(0.62+0.62*pool[...,None])
    g_=np.clip(rr,0,1)[...,None]; glass=np.array((1.0,0.83,0.50))*(1-g_**1.6)+np.array((0.80,0.40,0.15))*g_**1.6; band=np.where((np.floor(rr*5)%2==0)[...,None],1.0,0.965); glass=glass*band; back=int(np.bincount(I[disc].astype(int)).argmax()); sil=disc&(I.astype(int)!=back); m=G(disc.astype(np.float32),0.8)[...,None]; C=C*(1-m)+glass*m; k_=G(maximum_filter(sil.astype(np.float32),3),0.8)[...,None]; C=C*(1-k_)+np.array((0.13,0.06,0.07))*k_; ink=ink*(1-disc*0.9); hal=np.exp(-np.maximum(rr-1,0)*2.1)*(rr>=1); C=1-(1-C)*(1-hal[...,None]*np.array((0.30,0.14,0.04))*(Z>9)[...,None]); lit=jars; C=np.where((jars>0.5)[...,None],np.array((1.0,0.90,0.62)),C)
dark=np.array((0.045,0.03,0.075)); C=C*(1-0.93*ink[...,None])+dark*0.93*ink[...,None]
glow=sum(np.stack([G(C[...,i]*lit,r) for i in range(3)],-1)*w for r,w in ((6,0.35),(28,0.45))); C=1-(1-C)*(1-np.clip(glow,0,1)); 
Image.fromarray((np.clip(1-G(sky.astype(np.float32),0.9),0,1)*255).astype(np.uint8)).save(S+'nim/anime/%s-solid.png'%n) if GEO=='hock' else None; O=Image.fromarray((C.clip(0,1)*255).astype(np.uint8)); O.save(S+'nim/anime/%s-ink.png'%n); Image.fromarray((255-ink.clip(0,1)*255).astype(np.uint8)).save(S+'nim/anime/%s-line.png'%n); print(O.size)
