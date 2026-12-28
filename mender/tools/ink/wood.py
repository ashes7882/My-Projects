# The Whispering Wood in ink, drawn from scratch: a path between old trees with faces. wood.py wood|woodmap|woodnear out.png [seed]
# Also writes out.png.json: where the eyes, the mouths and the pale mushrooms are, as shares of the width and height, so that js/scene.js can move them.
import sys, math, json, numpy as np, cv2
from scipy.ndimage import gaussian_filter as G
MODE,out=sys.argv[1:3]; seed=int(sys.argv[3]) if len(sys.argv)>3 else 4; K=2; W0,H0={'wood':(1200,1440),'woodmap':(1200,2280),'woodnear':(1500,1440),'den':(1200,1440),'pond':(1200,1440),'scratch':(1200,1200)}[MODE]; W,H=W0*K,H0*K; rs=np.random.default_rng(seed); Y=np.linspace(0,1,H,dtype=np.float32)[:,None]; X=np.linspace(0,1,W,dtype=np.float32)[None]
INK=(9,7,17); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); GY={'wood':0.445,'woodmap':0.66,'woodnear':0.80,'den':0.455,'pond':0.36,'scratch':0.5}[MODE]; R=H0/1440; U=W/1200 # U: one unit of the finished picture's width
info={'eyes':[],'mouths':[],'caps':[]}; A=None
def mix(a,b,t): return np.asarray(a,np.float32)*(1-t[...,None])+np.asarray(b,np.float32)*t[...,None]
if MODE=='woodnear': im=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.uint8)
else: glow=np.exp(-((X-0.5)/0.36)**2-((Y-GY*0.98)/(0.26/R))**2); im=np.ascontiguousarray(mix((11,12,31),(64,74,142),np.clip(np.broadcast_to(sm(0,GY,Y),(H,W))*0.42+glow*0.62,0,1)).astype(np.float32))
def fp(P,c):
    q=[np.round(np.asarray(P)*8).astype(np.int32)]; cv2.fillPoly(im,q,tuple(map(float,c)),cv2.LINE_AA,3)
    if A is not None: cv2.fillPoly(A,q,255,cv2.LINE_AA,3)
def stroke(P,w,c): # a brush line, thick in the middle
    P=np.asarray(P,float); g=np.gradient(P,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]*(np.sin(np.linspace(0.06,0.96,len(P))*math.pi)**0.7)[:,None]*w/2; fp(np.r_[P+m,(P-m)[::-1]],c)
def bez(*p,n=14): t=np.linspace(0,1,n)[:,None]; p=[np.array(q,float) for q in p]; return (1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2] if len(p)==3 else (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
leafq=[]
def leaf(p,a,l,c,ink): e=np.array((math.cos(a),math.sin(a)))*l; m=np.array((-e[1],e[0])); p=np.array(p); L=np.r_[bez(p,p+e*0.45+m*0.42,p+e),bez(p+e,p+e*0.45-m*0.42,p)]; (ink and fp((L-L.mean(0))*(1+2*ink/l*1.2)+L.mean(0),INK)); fp(L,c); (l>9*U and stroke([p,p+e*0.45,p+e*0.86],l*0.07,INK))
RUST=((112,54,58),(146,78,56),(70,60,120),(54,52,104))
def limb(p,a,l,w,pal,ink,dep,lv=0.0,up=0.03):
    n=10; P=[np.array(p,float)]; Q=[a]
    for i in range(n): a+=rs.normal()*0.22+((-math.pi/2-a+math.pi)%(2*math.pi)-math.pi)*up; P.append(P[-1]+np.array((math.cos(a),math.sin(a)))*l/n); Q.append(a)
    P=np.array(P); m=np.c_[-np.sin(Q),np.cos(Q)]; ww=(w*(1-np.linspace(0,1,n+1)**1.2*0.86))[:,None]*(1+0.13*rs.normal(size=(n+1,1)))
    kids=[(P[i],Q[i]+rs.choice((-1,1))*rs.uniform(0.45,1.05),l*rs.uniform(0.42,0.66),float(ww[i,0])*0.66) for i in rs.choice(np.arange(2,n),min(4,n-3),replace=False)] if dep else []
    if ink: fp(np.r_[P+m*(ww+ink),(P-m*(ww+ink))[::-1]],INK)
    for k in kids: limb(*k,pal,ink*0.8,dep-1,lv)
    fp(np.r_[P+m*ww,(P-m*ww)[::-1]],pal[1]); s=np.where(m[:,1]<0,1,-1)[:,None]; fp(np.r_[P+m*ww*s,(P+m*ww*s*0.45)[::-1]],pal[2])
    if lv and not dep and rs.random()<lv: [leaf(P[-1-j],Q[-1]+rs.normal()*0.8+0.5,U*rs.uniform(11,20),RUST[rs.integers(4)],1.6*U*(ink>0)) for j in range(rs.integers(1,4))]
def tree(x,by,w,pal,ink,face=0,lv=0.0,arms=5,lean=None,top=-0.06,mood=0.0):
    n=70; t=np.linspace(0,1,n); ys=by*H+(top*H-by*H)*t; lean=rs.normal()*0.05 if lean is None else lean; w*=W; hgt=by-top; cx=x*W+lean*W*t**1.4+w*0.10*np.interp(t,np.linspace(0,1,9),rs.normal(size=9)); wd=w*(0.60+0.62*np.exp(-t*hgt*H/w*0.55)-0.12*t+0.055*np.interp(t,np.linspace(0,1,16),rs.normal(size=16))); at=lambda i,u:np.array((np.interp(i,t,cx)+np.interp(i,t,wd)*u,np.interp(i,t,ys)))
    for _ in range(arms): i=rs.uniform(0.34,0.95); s=rs.choice((-1,1)); limb(at(i,s*0.5),(-0.35 if s>0 else -math.pi+0.35)+rs.normal()*0.4,w*rs.uniform(1.6,3.4),w*rs.uniform(0.11,0.21),pal,ink,2 if w>30*U else 1,lv)
    for s in (-1,1): # roots, gripping the ground
        for k in range(3): a=at(0.02+0.02*k,s*(0.95-0.25*k)); limb(a-(0,w*0.12),(0.42 if s>0 else math.pi-0.42)+s*0.32*k,w*rs.uniform(0.9,1.5),w*(0.20-0.03*k),pal,ink,1 if w>60*U else 0,0,0.0)
    L,Rr=np.c_[cx-wd,ys],np.c_[cx+wd,ys]
    if ink: fp(np.r_[L-(ink*1.2,0),(Rr+(ink*1.2,0))[::-1]],INK)
    fp(np.r_[L,Rr[::-1]],pal[1]); e=0.30+0.16*np.interp(t,np.linspace(0,1,18),rs.normal(size=18)); fp(np.r_[np.c_[cx+wd*e,ys],Rr[::-1]],pal[0]); e=-0.70+0.13*np.interp(t,np.linspace(0,1,26),rs.normal(size=26)); fp(np.r_[L,np.c_[cx+wd*e,ys][::-1]],pal[2])
    for _ in range(int(26+w/(5*U))): # bark: long ink strokes, some of them catching the light
        i0=rs.uniform(0,0.92); ln=rs.uniform(0.04,0.16); u=rs.uniform(-0.92,0.92); k=np.linspace(i0,min(1,i0+ln),9); du=0.10*np.sin(k*40+u*9); P=np.array([at(a,np.clip(u+b,-0.97,0.97)) for a,b in zip(k,du)]); lit=u<0.1 and rs.random()<0.34; stroke(P,w*rs.uniform(0.018,0.05),pal[2] if lit else tuple(c*0.52 for c in pal[0]))
    for _ in range(int(w>45*U)*3): c=at(rs.uniform(0.25,0.9),rs.uniform(-0.5,0.6)); [stroke(c+np.c_[np.cos(a_:=np.linspace(0,5.6,16)+rs.uniform(0,6))*w*r_*0.7,np.sin(a_)*w*r_*1.2],w*0.022,INK) for r_ in (0.05,0.10)]
    if w>30*U:
        us=np.linspace(-1,1,25); foot=np.c_[cx[0]+wd[0]*us,ys[0]+w*0.13*np.sqrt(1-us**2)+w*0.03*np.interp(us,np.linspace(-1,1,9),rs.normal(size=9))]; up=np.c_[cx[1]+wd[1]*us,ys[1]-w*0.02+0*us]
        if ink: fp(np.r_[foot+(0,ink*1.2),up[::-1]],INK)
        fp(np.r_[foot,up[::-1]],pal[1]); q=us>0.30; fp(np.r_[foot[q],up[q][::-1]],pal[0]); q=us<-0.70; fp(np.r_[foot[q],up[q][::-1]],pal[2])
        for u in sorted((-0.96,-0.50,0.02,0.52,0.97),key=lambda v:-abs(v)): # each root is a long tapering toe
            u=u+rs.normal()*0.05; a0=at(0.035+0.02*(1-abs(u)),np.clip(u,-0.92,0.92)); ang=math.pi/2-u*1.12+rs.normal()*0.08; ln=w*rs.uniform(0.62,1.0)*(0.62+0.55*abs(u)); d_=np.array((math.cos(ang),math.sin(ang)*0.62)); e=a0+d_*ln+(0,w*0.10); mid=a0+d_*ln*0.45+(0,w*0.02); C=bez(a0,mid,e,n=16); g=np.gradient(C,axis=0); g/=np.linalg.norm(g,axis=1,keepdims=True); m=np.c_[-g[:,1],g[:,0]]*(w*(0.17*(1-np.linspace(0,1,16))**0.8+0.012))[:,None]*(1+0.10*np.sin(np.linspace(0,9,16)+u*7))[:,None]
            if ink: fp(np.r_[C+m*1.0+np.sign(m)*ink*0.0+m/np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-6)*ink,(C-m-m/np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-6)*ink)[::-1]],INK)
            fp(np.r_[C+m,(C-m)[::-1]],pal[1] if u<0.35 else tuple((a_+b_)/2 for a_,b_ in zip(pal[0],pal[1]))); sd=np.where(m[:,1]<0,1,-1)[:,None] if abs(u)>0.3 else np.where(m[:,0]<0,1,-1)[:,None]; fp(np.r_[C+m*sd,(C+m*sd*0.35)[::-1]],pal[2]); fp(np.r_[C-m*sd,(C-m*sd*0.45)[::-1]],pal[0])
        for _ in range(16): q=np.array((x*W+rs.uniform(-1.35,1.35)*wd[0],by*H+w*rs.uniform(0.10,0.34))); [stroke(bez(q+(j_*5*U,0),q+(j_*7*U,-w*0.09),q+(j_*13*U+rs.normal()*4*U,-w*rs.uniform(0.12,0.26))),3.4*U,(pal[0],pal[1],pal[2])[rs.integers(3)]) for j_ in (-1,0,1)]
    if not face: return
    f=face; c=at(f,0.02); ew=w*0.21; info['mouths'].append([float((c[0]+w*0.03)/W),float((c[1]+w*0.42)/H),float(w*0.30/W),float(rs.uniform(0,9))])
    th=np.linspace(0,2*math.pi,40)
    for s in (-1,1): # deep hollow eyes under heavy brows
        q=c+np.array((s*w*0.29,-w*0.24)); r=1+0.09*np.sin(th*3+s)+0.05*np.sin(th*7); P=np.c_[np.cos(th)*ew*r,np.sin(th)*ew*1.12*r+np.cos(th)*s*ew*0.22]; fp(q+P*1.34,pal[2]); fp(q+P*1.34+(ew*0.08,ew*0.12),tuple(x_*0.75 for x_ in pal[1])); fp(q+P,INK); info['eyes'].append([float(q[0]/W),float(q[1]/H),float(ew*0.42/W),s]); b0,b1=-ew*(0.42+1.25*mood),-ew*(1.75-1.15*mood); stroke(bez(q+(-s*ew*1.35,b0),q+(0,-ew*1.5-ew*0.35*mood),q+(s*ew*1.7,b1)),w*0.10,INK); stroke(bez(q+(-s*ew*1.2,b0-ew*0.26),q+(0,-ew*1.74-ew*0.35*mood),q+(s*ew*1.5,b1-ew*0.16)),w*0.055,pal[2])
    stroke(bez(c+(-w*0.05,-w*0.22),c+(-w*0.10,w*0.02),c+(w*0.00,w*0.12)),w*0.05,INK); stroke(bez(c+(-w*0.08,-w*0.20),c+(-w*0.14,w*0.02),c+(-w*0.05,w*0.12)),w*0.035,pal[2])
    m=c+(w*0.03,w*0.42); r=1+0.10*np.sin(th*5+x*9); P=np.c_[np.cos(th)*w*(0.34-0.13*mood)*r,np.sin(th)*w*(0.17+0.05*mood)*r+np.cos(th*2)*w*0.03*(1-2*mood)]; fp(m+P*(1.30,1.55),pal[2]); fp(m+P*(1.30,1.55)+(w*0.03,w*0.035),tuple(x_*0.75 for x_ in pal[1])); fp(m+P,INK)
    for s in (-1,1): stroke(bez(m+(s*w*0.46,-w*0.30),m+(s*w*0.60,-w*0.02),m+(s*w*0.42,w*0.30)),w*0.035,INK)
def mist(y,s,c,k,seed2=0): global im; nz=cv2.resize(G(rs.normal(size=(H//32+2,W//32+2)),(1.2,5)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz=(nz-nz.min())/np.ptp(nz); m=np.exp(-((Y-y)/s)**2)*k*(0.45+0.9*nz); im=np.ascontiguousarray((im*(1-m[...,None])+np.array(c,np.float32)*m[...,None]).astype(np.float32))
FAR,MID,NEAR,CLOSE=((52,58,112),(60,68,128),(84,98,170)),((30,33,74),(42,47,98),(76,90,162)),((18,18,46),(32,34,77),(74,89,164)),((12,12,33),(23,23,56),(62,76,148))
if MODE=='woodnear': # two dark trunks to walk behind
    for x,w,ln in((0.10,0.050,0.02),(0.47,0.062,-0.02),(0.88,0.045,0.03)): tree(x,0.96,w,CLOSE,3.2*U,0,0.2,4,ln)
else:
    for x in np.linspace(-0.02,1.02,17)+rs.normal(size=17)*0.012: tree(x,GY+0.004,rs.uniform(0.010,0.017),FAR,0,0,0,4)
    mist(GY-0.03/R,0.11/R,(98,112,188),0.60)
    for x in np.r_[np.linspace(-0.02,0.40,5),np.linspace(0.60,1.02,5)]+rs.normal(size=10)*0.012: tree(x,GY+rs.uniform(0.012,0.030)/R,rs.uniform(0.019,0.029),MID,0,0,0,5)
    mist(GY,0.055/R,(98,112,188),0.50)
    # the ground: moss, and a pale path that wanders off between the trees
    g=sm(GY-0.006,GY+0.012/R,Y+0.004*np.sin(X*23+1)+0.003*np.sin(X*61))[...,None]; im=np.ascontiguousarray((im*(1-g)+mix((64,72,130),(17,17,42),np.broadcast_to(sm(GY,GY+0.50/R,Y),(H,W)))*g).astype(np.float32)); v=np.clip((Y-GY)/(1-GY),0,1); px_=0.5+0.055*np.sin(v**0.6*7.5+0.6)*(1-v*0.6); hw=(0.012+0.27*v**1.15); d=(np.abs(X-px_)-hw+0.012*np.sin(v*60+X*20)*v)/np.maximum(0.03*v+0.004,1e-3); m=(np.clip(0.5-d,0,1)*(Y>GY))[...,None]; im=np.ascontiguousarray((im*(1-m*0.85)+mix((112,124,196),(44,44,88),np.broadcast_to(sm(0,0.75,v),(H,W)))*m*0.85).astype(np.float32))
    for _ in range(420): # stones, ruts and leaves lying about, bigger towards us
        v_=rs.uniform(0.02,1)**0.8; y=(GY+(1-GY)*v_)*H; s=(0.12+v_)*U; cx=0.5+0.055*math.sin(v_**0.6*7.5+0.6)*(1-v_*0.6); on=rs.random()<0.45; x=(cx+rs.uniform(-1,1)*(0.012+0.27*v_**1.15))*W if on else rs.uniform(0,1)*W; k=rs.random()
        if on and k<0.55: a=rs.uniform(7,20)*s; th=np.linspace(0,2*math.pi,14); P=np.c_[np.cos(th)*a,np.sin(th)*a*0.42]*(1+0.12*rs.normal(size=(14,1))); fp((x,y)+P*1.16,INK); fp((x,y)+P,(66,70,124)); fp((x,y)+P*(0.8,0.55)+(-a*0.08,-a*0.13),(98,108,172))
        elif k<0.80: leaf((x,y),rs.uniform(0,6.3),rs.uniform(9,19)*s,RUST[rs.integers(4)],1.3*s)
        else:
            for _ in range(5): a=-math.pi/2+rs.normal()*0.45; l=rs.uniform(16,40)*s; b=np.array((x+rs.normal()*8*s,y)); stroke(bez(b,b+(math.cos(a)*l*0.4,math.sin(a)*l*0.6),b+(math.cos(a)*l+rs.normal()*5*s,math.sin(a)*l*0.9)),4.2*s,((26,28,62),(62,74,136),(40,44,90))[rs.integers(3)])
    F=[(0.285,GY+0.075/R,0.052,0.44 if MODE=='wood' else 0.30),(0.735,GY+0.060/R,0.047,0.27 if MODE=='wood' else 0.30)]
    for (x,by,w,f),md in zip(F,(0.85,0.1)): tree(x,by,w,NEAR,2.2*U,f,0.3,6,0.02*(1 if x>0.5 else -1),mood=md)
    tree(0.155,GY+0.12/R,0.040,NEAR,2.2*U,0,0.4,5,-0.02); tree(0.875,GY+0.13/R,0.042,NEAR,2.2*U,0,0.4,5,0.02); mist(GY+0.07/R,0.040/R,(98,112,188),0.26)
    def shroom(x,y,s): # pale mushrooms that glow a little
        stroke([(x,y),(x+s*0.05,y-s*0.5),(x,y-s)],s*0.42,INK); stroke([(x,y),(x+s*0.05,y-s*0.5),(x,y-s)],s*0.24,(150,170,214)); th=np.linspace(math.pi,2*math.pi,20); C=np.r_[np.c_[np.cos(th)*s*0.72,np.sin(th)*s*0.60],[(s*0.72,s*0.12),(-s*0.72,s*0.12)]]+(x,y-s*0.85); fp((C-C.mean(0))*1.16+C.mean(0),INK); fp(C,(126,196,226)); fp(np.c_[np.cos(th)*s*0.46,np.sin(th)*s*0.40]+(x-s*0.12,y-s*0.95),(206,244,250)); info['caps'].append([float(x/W),float((y-s*0.9)/H),float(s*0.75/W)])
    for x,y,n in((0.225,0.115,4),(0.80,0.105,3),(0.185,0.235,4),(0.815,0.27,3),(0.33,0.075,2)):
        for i in sorted(range(n),key=lambda i:i%2): shroom((x+(i-n/2)*0.017)*W,(GY+(y+0.012*(i%2)+rs.uniform(0,0.01))/R)*H,U*rs.uniform(13,24)*(0.8+y*2.0))
    if MODE=='wood': tree(0.045,GY+0.30,0.090,CLOSE,3.4*U,0.55,0.5,5,0.02,mood=0.0); tree(0.945,GY+0.33,0.088,CLOSE,3.4*U,0.50,0.5,5,-0.01,mood=0.75)
    else:
        tree(0.05,0.92,0.075,CLOSE,3.4*U,0.34,0.5,9,0.0,mood=0.3); tree(0.94,0.94,0.080,CLOSE,3.4*U,0.52,0.5,9,0.0,mood=0.8)
    for _ in range(26 if MODE=='wood' else 34): # boughs hanging into the picture from above
        x=rs.uniform(-0.05,1.05); x=x if abs(x-0.5)>0.17 or rs.random()<0.3 else x+0.3*np.sign(x-0.5); limb((x*W,-0.02*H),math.pi/2+rs.normal()*0.55,U*rs.uniform(70,190),U*rs.uniform(3,7),CLOSE,2.0*U,2,0.75,-0.02)
    vg=1-0.50*np.clip(np.hypot((X-0.5)/0.80,(Y-GY-0.06)/(0.78))-0.42,0,1)[...,None]; im=im*vg+cv2.GaussianBlur(im,(0,0),16*K)*0.12
im=cv2.resize(im.clip(0,255),(W0,H0),interpolation=cv2.INTER_AREA).astype(np.uint8)[...,::-1]
if A is not None: a=cv2.resize(A,(W0,H0),interpolation=cv2.INTER_AREA); im=np.dstack([np.where(a[...,None]>0,im/np.maximum(a[...,None]/255,1e-3),0).clip(0,255).astype(np.uint8),a])
cv2.imwrite(out,im); json.dump({k:[[round(z,4) for z in v] for v in q] for k,q in info.items()},open(out+'.json','w')); print(MODE,W0,H0,{k:len(v) for k,v in info.items()})
