# Inks and paints what tools/3d/tavern3d.py has built, the way the heroes are drawn. tavern_paint.py <dir> <name> <out.png> <scale the render was made at>
# Lines: thick round every thing, thinner where one thing has an edge in it, and never quite even. Colour: flat patches with soft steps between light and dark, and brush strokes in the shadows.
import sys, numpy as np, cv2
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as DT
D,N,OUT,K=sys.argv[1].rstrip('/')+'/',sys.argv[2],sys.argv[3],float(sys.argv[4]); rd=lambda n: cv2.cvtColor(cv2.imread(D+n+'.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)/65535
I=rd(N); H,W=I.shape[:2]; a=I[...,3]; C=I[...,:3]; sm=lambda p,q,v:(lambda t:t*t*(3-2*t))(np.clip((v-p)/(q-p),0,1)); rs=np.random.RandomState(4)
def fbm(sx,sy,amp=1): n=G(rs.rand(H,W).astype(np.float32),(sy*K,sx*K)); return (n-n.mean())/(n.std()+1e-6)*amp
# ---- colour: the brush keeps the edges and evens out what is between them
def kuwahara(X,r):
    k=np.float32; best=None; bv=np.full(X.shape[:2],9e9,k); lum=X.mean(-1); s=r+1; ker=np.ones((s,s),k)/s**2; out=np.zeros_like(X); w=np.zeros(X.shape[:2],k)
    for ax,ay in((0,0),(s-1,0),(0,s-1),(s-1,s-1)): f=lambda Z: cv2.filter2D(Z,-1,ker,anchor=(ax,ay),borderType=cv2.BORDER_REPLICATE); m=f(X); v=np.maximum(f(lum*lum)-f(lum)**2,0); q=1/(1+(v*2600))**4; out+=m*q[...,None]; w+=q
    return out/w[...,None]
P=kuwahara(kuwahara(C,max(2,round(4.5*K))),max(1,round(3*K))); P=P*0.80+C*0.20
L=P.max(-1); lum=P@np.float32((0.35,0.5,0.15)); steps=np.float32((0,0.055,0.13,0.25,0.42,0.63,0.86)); wob=fbm(9,5,0.010)+fbm(3,2,0.004); v=np.clip(lum+wob*np.sqrt(np.clip(lum,0.02,1))*2.2,0,1.2); q=np.zeros_like(v)
for i in range(len(steps)-1): c0,c1=steps[i],steps[i+1]; e=(c1-c0)*0.17; q+=(c1-c0)*sm(c1-(c1-c0)*0.5-e,c1-(c1-c0)*0.5+e,v)
q=np.where(lum>0.86,lum,q); mix=0.62; k=(q*mix+lum*(1-mix)+0.004)/(lum+0.004); P=P*np.clip(k,0.45,1.7)[...,None]
m=P.mean(-1,keepdims=True); P=m+(P-m)*1.22 # stronger colours
d=1-sm(0.02,0.30,lum); P=P*(1-0.30*d[...,None])+np.float32((0.050,0.022,0.095))*0.30*d[...,None]; P=np.where(P>0,P,0); P=P/(1+np.maximum(P-0.80,0)*0.9)
P*=(1+0.05*fbm(26,3)[...,None]*0.5)
# ---- ink
i2=rd(N+'-id'); n2=rd(N+'-nor'); s2=i2.shape[0]//H; al=i2[...,3]>0.5; ids=np.dstack([i2[...,0],i2[...,1]]); z=np.where(al,i2[...,2]*20,60); nr=np.where(al[...,None],n2[...,:3]*2-1,0)
def edge(f): e=np.zeros(al.shape,np.float32); h=f(slice(None),slice(1,None),slice(None),slice(None,-1)); v_=f(slice(1,None),slice(None),slice(None,-1),slice(None)); e[:,1:]=np.maximum(e[:,1:],h); e[:,:-1]=np.maximum(e[:,:-1],h); e[1:]=np.maximum(e[1:],v_); e[:-1]=np.maximum(e[:-1],v_); return e
step=edge(lambda a1,b1,a2,b2:(np.abs(z[a1,b1]-z[a2,b2])>0.055*np.minimum(z[a1,b1],z[a2,b2])/10).astype(np.float32)); other=edge(lambda a1,b1,a2,b2:(np.abs(ids[a1,b1]-ids[a2,b2]).max(-1)>0.0004).astype(np.float32)); fold=edge(lambda a1,b1,a2,b2:((nr[a1,b1]*nr[a2,b2]).sum(-1)<0.80).astype(np.float32)); rim=edge(lambda a1,b1,a2,b2:(al[a1,b1]!=al[a2,b2]).astype(np.float32))
zn=cv2.erode(np.where(al,z,60).astype(np.float32),np.ones((5,5))); near=np.clip(11.5/np.maximum(zn,6),0.7,1.5); up=lambda n_:cv2.resize(n_,(al.shape[1],al.shape[0]),interpolation=cv2.INTER_LINEAR); wv=up(1+0.34*np.clip(fbm(22,22),-1.6,1.6)); gap=up(fbm(16,16)); S2=s2*K
def brush(e,w): dist=DT(e<0.5); r=w*S2*near*np.clip(wv,0.35,1.7); return np.clip(r-dist+0.5,0,1)
far=(step>0)|(rim>0); ink=np.maximum.reduce([brush(far,1.55),brush((other>0),0.80)*0.94,brush((fold>0)&~(other>0),0.62)*sm(-0.9,0.2,gap)*0.85]); ink=cv2.resize(ink,(W,H),interpolation=cv2.INTER_AREA)
# strokes of the brush in the deep shade beside things
yy,xx=np.mgrid[:H,:W].astype(np.float32); th=0.5+0.5*np.sin((xx*0.82+yy*0.57)/(4.1*K)*1.0+fbm(30,30)*0.8); lum2=G(P@np.float32((0.35,0.5,0.15)),2*K); sh=sm(0.115,0.02,lum2)*sm(0.35,0.75,th)*sm(-0.3,0.9,fbm(24,24)); ink=np.maximum(ink,sh*0.55)
bright=sm(0.55,1.0,G(L,3*K)); ink*=1-0.55*bright; tone=np.float32((0.040,0.016,0.030)); P=P*(1-ink[...,None])+tone*ink[...,None]
b=np.maximum(C-0.62,0); glow=sum(G(b,(s*K,s*K,0))*w for s,w in((5,0.45),(16,0.55),(46,0.60))); P=P+glow*np.float32((1.0,0.72,0.42))
A=np.maximum(a,cv2.resize(brush(rim>0,1.75),(W,H),interpolation=cv2.INTER_AREA)); np.save(OUT[:-4]+'-a.npy',A.astype(np.float16)); Image=__import__('PIL.Image',fromlist=['x']); Image.fromarray((np.dstack([P,A]).clip(0,1)*255+0.5).astype(np.uint8)).save(OUT); print(N,(W,H),'mean',round(float(P.mean()),3))
