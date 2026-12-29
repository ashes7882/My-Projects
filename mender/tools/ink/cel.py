# The brush for clean cel drawings (the winter coats, the draughts, the snowman, the sledge): smooth shapes with an ink line, one shadow and one edge of light. Works only inside the box of each shape, so it is quick.
import math, numpy as np, cv2
from PIL import Image
INK=np.array((0.05,0.035,0.09),np.float32); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); rgb=lambda *c:[np.array(q,np.float32)/255 for q in c]; TH=np.linspace(0,2*math.pi,40,endpoint=False)
SNOW=rgb((206,224,252),(136,164,222),(250,253,255)); FUR=rgb((222,232,250),(150,170,218),(255,255,255)); GOLD=rgb((240,196,96),(170,112,48),(255,240,180)); HIDE=rgb((142,92,62),(92,54,46),(198,144,98)); WOOD=rgb((150,98,70),(94,58,52),(210,152,106)); IRON=rgb((86,88,112),(48,48,70),(160,166,190))
def curve(P,n=10,closed=True):
    P=np.array(P,float); N=len(P); g=lambda i:P[i%N] if closed else P[min(max(i,0),N-1)]; o=[]
    for i in range(N if closed else N-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,n,endpoint=False): o.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.array(o if closed else o+[P[-1]])
def oval(cx,cy,rx,ry,r=0): c,s=math.cos(r),math.sin(r); return np.c_[cx+np.cos(TH)*rx*c-np.sin(TH)*ry*s,cy+np.cos(TH)*rx*s+np.sin(TH)*ry*c]
def band(P,w0,w1=None,n=10,power=1.0): # a ribbon along a line: w0 wide at the start, w1 at the end
    Q=curve(P,n,False); w1=w0 if w1 is None else w1; g=np.gradient(Q,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; w=(w0+(w1-w0)*np.linspace(0,1,len(Q))**power)[:,None]/2; return np.r_[Q+m*w,(Q-m*w)[::-1]]
def fluffy(cx,cy,rx,ry,n,l,seed=1,a0=0,a1=2*math.pi):
    r=np.random.default_rng(seed); o=[]
    for i in range(n): a=a0+(a1-a0)*i/n; b=a0+(a1-a0)*(i+0.5)/n; o+=[(cx+math.cos(a)*rx,cy+math.sin(a)*ry),(cx+math.cos(b)*(rx+l*r.uniform(0.7,1.25)),cy+math.sin(b)*(ry+l*r.uniform(0.7,1.25)))]
    return o
class Cel:
    def __init__(s,w,h,k=3): s.w,s.h,s.k=w,h,k; s.W,s.H=w*k,h*k; s.c=np.zeros((s.H,s.W,3),np.float32); s.a=np.zeros((s.H,s.W),np.float32)
    def box(s,P,pad): P=np.asarray(P); x0,y0=np.floor((P.min(0)-pad)*s.k).astype(int); x1,y1=np.ceil((P.max(0)+pad)*s.k).astype(int); return max(0,x0),max(0,y0),min(s.W,x1),min(s.H,y1)
    def mask(s,P,b): m=np.zeros((max(0,b[3]-b[1]),max(0,b[2]-b[0])),np.uint8); m.size and cv2.fillPoly(m,[np.round((np.asarray(P)*s.k-(b[0],b[1]))*8).astype(np.int32)],255,cv2.LINE_AA,3); return m.astype(np.float32)/255
    def put(s,m,c,b,al=1.0):
        if not m.size: return
        y=slice(b[1],b[3]); x=slice(b[0],b[2]); m=m*al; A=s.a[y,x]; a=m+A*(1-m); m3=m[...,None]; s.c[y,x]=np.where(a[...,None]>1e-4,(np.asarray(c,np.float32)*m3+s.c[y,x]*(A*(1-m))[...,None])/np.maximum(a,1e-4)[...,None],s.c[y,x]); s.a[y,x]=a
    def ink(s,P,w,b):
        if b[2]<=b[0] or b[3]<=b[1]: return
        for d,k_ in(((0,0),1),((0.6,1.3),0.9)): m=np.zeros((b[3]-b[1],b[2]-b[0]),np.uint8); cv2.polylines(m,[np.round(((np.asarray(P)+d)*s.k-(b[0],b[1]))*8).astype(np.int32)],True,255,max(1,int(w*k_*s.k)),cv2.LINE_AA,3); s.put(m.astype(np.float32)/255,INK,b)
    def shape(s,P,pal,w=4.6,light=(-0.55,-0.83),rim=9,dark=26,al=1.0,inside=None): # inside: only where this other shape is
        P=np.asarray(P,float); b=s.box(P,w+4); m=s.mask(P,b); (al==1.0 and w) and s.ink(P,w,b)
        if inside is not None: m=m*s.mask(inside,b)
        sh=lambda k:np.roll(np.roll(m,int(round(light[1]*k*s.k)),0),int(round(light[0]*k*s.k)),1); s.put(m,pal[0],b,al); dark and s.put(np.clip(m-sh(dark),0,1)*m,pal[1],b,al); rim and s.put(np.clip(m-sh(-rim),0,1)*m,pal[2],b,0.92*al); return P
    def fill(s,P,c,al=1.0,inside=None): b=s.box(P,3); m=s.mask(P,b); m=m*s.mask(inside,b) if inside is not None else m; s.put(m,c,b,al)
    def line(s,P,w,c=INK,inside=None): # a brush line, thick in the middle
        Q=np.asarray(P,float); g=np.gradient(Q,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); n=np.c_[-g[:,1],g[:,0]]*(np.sin(np.linspace(0.08,0.94,len(Q))*math.pi)**0.7)[:,None]*w/2; s.fill(np.r_[Q+n,(Q-n)[::-1]],c,1.0,inside)
    def image(s,k=1.0): A=np.dstack([s.c*s.a[...,None],s.a]); A=cv2.resize(A,(round(s.w*k),round(s.h*k)),interpolation=cv2.INTER_AREA); A=np.dstack([A[...,:3]/np.maximum(A[...,3:],1e-3),A[...,3]]).clip(0,1); return Image.fromarray((A*255).astype(np.uint8))
def maps(w,h,hair,cloth,face,head,out): # the joints: four soft pictures, a quarter of the size
    f8=lambda q:Image.fromarray((np.clip(cv2.GaussianBlur(np.ascontiguousarray(np.broadcast_to(q,(h,w))).astype(np.float32),(0,0),4),0,1)*255).astype(np.uint8)).resize((w//4,h//4),Image.BILINEAR); z=np.zeros((h,w),np.float32); Image.merge('RGB',[f8(hair),f8(cloth),f8(face)]).save(out+'-map.png'); Image.merge('RGB',[f8(head),f8(z),f8(z)]).save(out+'-bone.png')
