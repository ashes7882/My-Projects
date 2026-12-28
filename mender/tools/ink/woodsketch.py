# A quick ink sketch of the Whispering Wood, to stand new characters in. woodsketch.py out.png width height seed
import sys, math, numpy as np, cv2
from scipy.ndimage import gaussian_filter as G
out,W,H,seed=sys.argv[1],*map(int,sys.argv[2:5]); K=2; W*=K; H*=K; rs=np.random.default_rng(seed); Y=np.linspace(0,1,H)[:,None]; X=np.linspace(0,1,W)[None]
mix=lambda a,b,t:np.array(a)*(1-t[...,None])+np.array(b)*t[...,None]; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); GY=0.74 # where the ground starts
glow=np.exp(-((X-0.5)/0.42)**2-((Y-0.52)/0.30)**2); im=mix((13,14,34),(58,66,128),np.broadcast_to(sm(0,0.7,Y),(H,W)).astype(float)*0.55+glow*0.55).astype(np.float32); INK=(10,8,18)
fp=lambda P,c:cv2.fillPoly(im,[np.round(np.array(P)*8).astype(np.int32)],tuple(map(float,c)),cv2.LINE_AA,3)
def limb(p,a,l,w,col,ink,dep): # a branch and its children
    n=9; P=[np.array(p,float)]; A=[a]; 
    for i in range(n): a+=rs.normal()*0.20+(-math.pi/2-a)*0.035; P.append(P[-1]+np.array((math.cos(a),math.sin(a)))*l/n); A.append(a)
    P=np.array(P); m=np.c_[-np.sin(A),np.cos(A)]; ww=(w*(1-np.linspace(0,1,n+1)*0.82))[:,None]*(1+0.14*rs.normal(size=(n+1,1))); q=np.r_[P+m*ww,(P-m*ww)[::-1]]
    if ink: qi=np.r_[P+m*(ww+ink),(P-m*(ww+ink))[::-1]]; fp(qi,INK)
    kids=[]
    if dep: kids=[(P[i],A[i]+rs.choice((-1,1))*rs.uniform(0.5,1.1),l*rs.uniform(0.45,0.68),float(ww[i,0])*0.62) for i in rs.choice(np.arange(2,n),min(4,n-3),replace=False)]
    for k in kids: limb(*k,col,ink,dep-1)
    fp(q,col)
def tree(x,w,col,lit,ink,face=False):
    top=-0.05*H; n=26; ys=np.linspace(H*(GY+0.02+0.10*w/(0.09*W)),top,n); lean=rs.normal()*0.05*W; cx=x+lean*np.linspace(0,1,n)**1.5+np.cumsum(rs.normal(size=n))*w*0.045; t=np.linspace(0,1,n); wd=w*(0.62+0.75*np.exp(-t*13)+0.10*rs.normal(size=n)*0.5-0.10*t)
    for _ in range(5): i=rs.integers(6,n-1); s=rs.choice((-1,1)); limb((cx[i],ys[i]),(-0.25 if s>0 else -math.pi+0.25)+rs.normal()*0.35,w*rs.uniform(2.2,4.6),w*rs.uniform(0.13,0.24),col,ink,2)
    L,R=np.c_[cx-wd,ys],np.c_[cx+wd,ys]; root=lambda s:[(cx[0]+s*(wd[0]+w*k),ys[0]+w*(0.10+0.10*k)) for k in(0.9,0.5,0.1)]
    if ink: fp(np.r_[L-(ink,0),(R+(ink,0))[::-1]],INK)
    fp(np.r_[L,R[::-1]],col)
    for _ in range(int(9+w/14)): # bark: long ink strokes, and light along the left edge
        i0=rs.integers(0,n-7); u=rs.uniform(-0.75,0.85); k=np.arange(i0,i0+rs.integers(4,7)); q=np.c_[cx[k]+wd[k]*u,ys[k]]; th=np.sin(np.linspace(0.1,math.pi-0.1,len(k)))[:,None]*w*0.035; fp(np.r_[q+(1,0)*th,(q-(1,0)*th)[::-1]],np.array(col)*0.55)
    fp(np.r_[L,(np.c_[cx-wd*(0.80+0.10*rs.normal(size=n)),ys])[::-1]],lit)
    if face: # knots that look back, and a hollow that whispers
        i=int(n*0.34); c=np.array((cx[i]+wd[i]*0.05,ys[i])); 
        for sx in(-1,1): e=c+np.array((sx*w*0.27,-w*0.34)); a=np.linspace(0,2*math.pi,24); fp(np.c_[e[0]+np.cos(a)*w*0.13,e[1]+np.sin(a)*w*0.20+np.cos(a)*sx*w*0.05],INK); fp(np.c_[e[0]+np.cos(a)*w*0.035,e[1]+np.sin(a)*w*0.045],(126,168,226))
        a=np.linspace(0,2*math.pi,40); r=1+0.10*np.sin(a*5+1); fp(np.c_[c[0]+np.cos(a)*w*0.20*r,c[1]+w*0.22+np.sin(a)*w*0.34*r],INK)
def mist(y,s,c,k): global im; m=np.exp(-((Y-y)/s)**2)*k*(0.75+0.5*G(rs.normal(size=(H//8+1,W//8+1)),(3,16)).repeat(8,0).repeat(8,1)[:H,:W]*16).clip(0.2,1.4); im=np.ascontiguousarray((im*(1-m[...,None])+np.array(c)*m[...,None]).astype(np.float32))
for w,num,col,lit,ink in((0.022,9,(50,56,108),(78,90,156),0),(0.038,6,(34,37,78),(60,70,132),0),(0.060,4,(24,25,56),(56,64,124),3*K)):
    xs=np.linspace(-0.04,1.04,num)+rs.normal(size=num)*0.25/num
    for x in xs:
        if w>0.05 and abs(x-0.5)<0.30: continue
        tree(x*W,w*W,col,lit,ink,w>0.05)
    mist(GY-0.03,0.13 if w<0.05 else 0.06,(96,108,182),0.42 if w<0.05 else 0.22)
g=sm(GY-0.012,GY+0.02,Y+0.012*np.sin(X*9+seed)+0.006*np.sin(X*31))[...,None]; gc=mix((52,56,104),(16,16,36),np.broadcast_to(sm(GY,1.0,Y),(H,W)).astype(float)); im=np.ascontiguousarray((im*(1-g)+gc*g).astype(np.float32))
for _ in range(210): # grass, stones, leaves
    x,y=rs.uniform(0,W),H*rs.uniform(GY+0.01,1.0); s=(y/H-GY+0.05)/(1-GY); l=W*0.022*s*rs.uniform(0.6,1.5); c=np.array(((22,22,48),(66,72,132),(36,38,80))[rs.integers(3)]); a=-math.pi/2+rs.normal()*0.5; e=np.array((math.cos(a),math.sin(a)))*l; m=np.array((-e[1],e[0]))*0.10; q=np.array((x,y)); fp([q-m,q+e,q+m],c)
for _ in range(26): # small cold lights
    x,y=rs.uniform(0,W),H*rs.uniform(0.25,GY+0.1); r=K*rs.uniform(1.2,2.6); cv2.circle(im,(int(x),int(y)),int(r),(170.,200.,255.),-1,cv2.LINE_AA)
v=1-0.55*np.clip(np.hypot((X-0.5)/0.72,(Y-0.5)/0.72)-0.45,0,1)[...,None]; im=(im*v+G(im,(14*K,14*K,0))*0.10).clip(0,255); im=cv2.resize(im,(W//K,H//K),interpolation=cv2.INTER_AREA); cv2.imwrite(out,cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_RGB2BGR))
