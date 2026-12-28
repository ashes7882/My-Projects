# Where the pack sleeps: a hollow under the oldest tree in the wood. hollow.py den out.png [seed] [day]   At night there is nothing to see but eyes. day: the first morning the wood has ever had, and everybody lying in it.
# Also writes out.png.json: where the eyes are, so that js/scene.js can make them blink.
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0])
DAY='day' in sys.argv; Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0=0.430; gm=lambda x,y,r,q=1.0:np.exp(-((u-x)**2+((v-y)*H/W*q)**2)/(r*r)); info['eyes2']=[]
if DAY: FAR,MID,NEAR,CLOSE=((214,164,112),(238,192,132),(255,228,170)),((138,94,84),(176,122,92),(246,190,116)),((66,44,62),(108,70,74),(232,160,90)),((38,26,50),(64,42,62),(196,122,76)); LEAF=((236,170,60),(214,112,48),(250,206,96),(150,150,70)); FUR=((24,17,42),(46,33,80),(86,62,140)); GRND=((206,140,84),(110,70,74))
else: FAR,MID,NEAR,CLOSE=((44,46,96),(54,58,116),(78,86,156)),((26,27,64),(36,38,86),(66,74,144)),((15,14,38),(27,26,64),(62,66,140)),((10,9,27),(19,18,46),(48,52,116)); LEAF=RUST; FUR=((13,11,30),(22,18,46),(40,34,82)); GRND=((58,52,96),(17,16,40))
if DAY: im=np.ascontiguousarray(mix((126,176,214),(255,226,160),np.clip(sm(0,G0,v)*0.80+gm(0.5,0.20,0.34)*0.9,0,1)).astype(np.float32)); m=gm(0.5,0.195,0.115)[...,None]; im=np.ascontiguousarray((im*(1-m)+np.array((255,250,224),np.float32)*m).astype(np.float32)); q=np.linspace(0,2*math.pi,90); fp(np.array((0.5*W,0.195*H))+np.c_[np.cos(q),np.sin(q)]*0.066*W,(255,252,232))
else: im=np.ascontiguousarray(mix((9,10,28),(50,54,112),np.clip(sm(0,G0,v)*0.62,0,1)).astype(np.float32))
for x in np.r_[np.linspace(-0.02,0.40,10),np.linspace(0.60,1.02,10)]+rs.normal(size=20)*0.012: tree(x,G0+0.002,rs.uniform(0.010,0.018),FAR,0,0,0.3 if DAY else 0,4)
mist(G0-0.02,0.09,(255,226,164) if DAY else (74,80,150),0.62 if DAY else 0.45)
for x in (-0.01,0.09,0.20,0.31,0.70,0.81,0.91,1.02): tree(x+rs.normal()*0.01,G0+rs.uniform(0.010,0.024),rs.uniform(0.020,0.032),MID,0,0,0.5 if DAY else 0.2,5)
mist(G0,0.05,(255,220,150) if DAY else (66,70,136),0.42)
# the ground, sloping down to the middle, thick with leaves
top_=G0+0.010+0.020*np.abs(u-0.5)*2-0.010+0.004*np.sin(u*27); gnd=np.clip((v-top_)*H/2+0.5,0,1)[...,None]; near=np.clip((v-G0)/(1-G0),0,1); g_=mix(GRND[0],GRND[1],near**0.7); pool=np.exp(-((u-0.5)/0.40)**2-((v-0.60)/0.20)**2)[...,None]; g_=g_+pool*np.array((70,62,34) if DAY else (44,24,6),np.float32); im=np.ascontiguousarray((im*(1-gnd)+g_*gnd).astype(np.float32))
# the oldest tree: its roots make a roof
def root(P,w0,w1,pal,ink):
    P=np.array(P,float)*(W,H); C=bez(*P,n=44); g=np.gradient(C,axis=0); g/=np.linalg.norm(g,axis=1,keepdims=True); m=np.c_[-g[:,1],g[:,0]]; t=np.linspace(0,1,44); ww=((w0*(1-t)+w1*t)*W*(1+0.07*np.interp(t,np.linspace(0,1,14),rs.normal(size=14))))[:,None]; s=np.where(m[:,1]<0,1,-1)[:,None]
    fp(np.r_[C+m*(ww+ink),(C-m*(ww+ink))[::-1]],INK); fp(np.r_[C+m*ww,(C-m*ww)[::-1]],pal[1]); fp(np.r_[C-m*ww*s,(C-m*ww*s*0.30)[::-1]],pal[0]); fp(np.r_[C+m*ww*s,(C+m*ww*s*0.62)[::-1]],pal[2])
    for _ in range(int(16+w0*400)): i0=rs.integers(0,30); l=rs.integers(6,14); k=np.arange(i0,min(44,i0+l)); o=rs.uniform(-0.85,0.85); lit=rs.random()<0.3; stroke(C[k]+m[k]*ww[k]*o*s[k]*(1+0*k[:,None]),w0*W*rs.uniform(0.03,0.07),pal[2] if lit and o>0 else tuple(c*0.5 for c in pal[0]))
q=np.linspace(math.pi,2*math.pi,50); mouth=np.c_[0.5*W+np.cos(q)*0.255*W,0.500*H+np.sin(q)*0.135*H]; fp(np.r_[mouth,[(0.76*W,0.50*H),(0.24*W,0.50*H)]],(58,36,48) if DAY else (6,5,16)) # the hollow itself
if DAY: d_=np.exp(-((u-0.5)/0.17)**2-((v-0.470)/0.050)**2)[...,None]*(v<0.505)[...,None]*(np.abs(u-0.5)<0.25)[...,None]; im=np.ascontiguousarray((im*(1-d_*0.55)+np.array((236,164,92),np.float32)*d_*0.55).astype(np.float32))
root([(0.505,0.300),(0.36,0.315),(0.235,0.40),(0.185,0.545)],0.060,0.030,NEAR,3*U); root([(0.495,0.300),(0.64,0.315),(0.765,0.40),(0.820,0.550)],0.060,0.030,NEAR,3*U); root([(0.47,0.30),(0.40,0.34),(0.33,0.42),(0.315,0.520)],0.034,0.013,NEAR,3*U); root([(0.53,0.30),(0.61,0.34),(0.68,0.42),(0.690,0.524)],0.034,0.013,NEAR,3*U)
tree(0.5,0.352,0.105,NEAR,3.0*U,0,0.45 if DAY else 0.2,8,0.0,-0.10); root([(0.44,0.335),(0.30,0.36),(0.12,0.41),(0.02,0.470)],0.036,0.012,NEAR,3*U); root([(0.56,0.335),(0.70,0.36),(0.88,0.41),(0.98,0.474)],0.036,0.012,NEAR,3*U)
for x,y,r in((0.185,0.545,0.060),(0.820,0.550,0.060),(0.315,0.520,0.040),(0.690,0.524,0.040)): # the roots go down into drifts of leaves
    c=np.array((x*W,y*H)); q=np.linspace(math.pi,2*math.pi,30); d0=np.r_[c+np.c_[np.cos(q)*r*W*1.25,np.sin(q)*r*W*(0.40+0.05*np.sin(q*7))],[c+(r*W*1.25,r*W*0.16),c+(-r*W*1.25,r*W*0.16)]]; gx,gy=int(c[0]),int(min(H-1,c[1]+r*W*0.30)); fp(d0,im[gy,gx]*0.94); [leaf(c+(rs.uniform(-1.15,1.15)*r*W*math.sqrt(max(0,1-k_**2)),-k_*r*W*0.38+r*W*0.10),rs.uniform(0,6.3),rs.uniform(9,15)*U*(0.6+r*6),LEAF[rs.integers(4)],1.1*U) for k_ in np.linspace(1,0,46)]
def fox(x,y,s,f=1,up=0): # curled up, or sitting with its head raised
    c=np.array((x*W,y*H)); s=s*U; fl=np.array((f,1.0)); B=lambda P:c+np.array(P,float)*fl*s; fz=lambda P,k:np.array([p+(np.array((math.cos(a),math.sin(a)))*k*s if i%2 else 0) for i,(p,a) in enumerate(zip(P,np.linspace(math.pi,3*math.pi,len(P))))]); t=np.linspace(math.pi,3*math.pi,64)
    if DAY: sh=np.exp(-((Xp-c[0])/(s*62))**2-((Yp-c[1]-s*2)/(s*13))**2)[...,None]*0.75; im[:]=im*(1-sh)+np.array((70,38,52),np.float32)*sh
    body=fz(np.c_[np.cos(t)*46,np.sin(t)*23-20],4.0); body[:,0]*=1; P_=c+body*fl*s if False else np.array([c+(b_/s if False else b_)*fl*s for b_ in np.c_[np.cos(t)*(46+3*(np.arange(64)%2)),np.sin(t)*(23+3*(np.arange(64)%2))-20]])
    hx,hy=(34,-42) if up else (36,-26); hd=np.array([(hx-17,hy+4),(hx-16,hy-8),(hx-19,hy-28),(hx-6,hy-16),(hx+4,hy-15),(hx+14,hy-26),(hx+13,hy-6),(hx+20,hy+4),(hx+24,hy+9),(hx+16,hy+13),(hx,hy+15),(hx-12,hy+12)]); tl_=bez((-40,-16),(-64,2),(-20,6),(30,-2),n=22); g=np.gradient(tl_,axis=0); g/=np.linalg.norm(g,axis=1,keepdims=True); m=np.c_[-g[:,1],g[:,0]]; w=(3+11*np.sin(np.linspace(0.1,1,22)*math.pi)**0.7)[:,None]*(1+0.18*(np.arange(22)%2))[:,None]; TL=np.r_[tl_+m*w,(tl_-m*w)[::-1]]
    out=2.8/s*U if s else 0; big=lambda P,k:(P-P.mean(0))*(1+k)+P.mean(0)
    for P,k in((P_,0.07),(B(hd),0.13),(B(TL),0.10)): fp(big(P,k),INK)
    fp(P_,FUR[1]); fp(np.array([p for p in P_ if p[1]>c[1]-20*s]) if len(P_) else P_,FUR[0]); r_=t[(t>math.pi*1.12)&(t<math.pi*1.9)]; rim=np.r_[np.c_[np.cos(r_)*45,np.sin(r_)*22-20],np.c_[np.cos(r_)*40,np.sin(r_)*16-20][::-1]]; fp(B(rim),(246,176,84) if DAY else FUR[2])
    for _ in range(16): a=rs.uniform(math.pi*1.05,math.pi*1.95); r=rs.uniform(0.2,0.85); p=np.array((math.cos(a)*44*r,math.sin(a)*21*r-20)); stroke([B(p),B(p+(-8,2.5))],3.0*s,FUR[2] if rs.random()<0.6 else FUR[0])
    fp(B(TL),FUR[1]); fp(B(tl_[13:][:,:]+m[13:]*w[13:]*np.array((1,1))) if 0 else B(np.r_[tl_[15:]+m[15:]*w[15:],(tl_[15:]-m[15:]*w[15:])[::-1]]),(240,150,56) if DAY else (70,40,56)); fp(B(big(hd,-0.02)),FUR[1]); fp(B([(hx-15,hy+2),(hx-15,hy-7),(hx-17,hy-23),(hx-9,hy-13)]),FUR[2]); fp(B([(hx+6,hy-14),(hx+13,hy-22),(hx+12,hy-6)]),FUR[2])
    if DAY: fp(B([(hx-18.5,hy-26),(hx-6,hy-15.5),(hx+4,hy-14.5),(hx+13.5,hy-25),(hx+11,hy-14),(hx+3,hy-10.5),(hx-6,hy-11.5),(hx-14,hy-16)]),(250,190,100)); [stroke(bez(B((hx+a,hy+1)),B((hx+a+3.5,hy+4)),B((hx+a+7,hy+0.5))),2.6*s,INK) for a in(-7,6)]; fp(B([(hx+20,hy+4),(hx+25,hy+8),(hx+19,hy+10)]),INK) # asleep
    else:
        for a in(-4,9): e=B((hx+a,hy+1)); fp(e+np.c_[np.cos(t)*3.8*s,np.sin(t)*2.6*s],(255,176,64)); info['eyes2'].append([float(e[0]/W),float(e[1]/H),float(4.2*s/W)])
if not DAY: # deeper in: only eyes
    for _ in range(46):
        x,y=(rs.uniform(0.30,0.70),rs.uniform(0.425,0.490)) if rs.random()<0.40 else (rs.choice((rs.uniform(0.02,0.25),rs.uniform(0.75,0.98))),rs.uniform(0.395,0.520)); s=rs.uniform(0.7,1.5)*U; d=rs.uniform(9,13)*s
        for k in(-1,1): e=np.array((x*W+k*d*0.5,y*H+rs.normal()*0.6*U)); fp(e+np.c_[np.cos(np.linspace(0,6.28,14))*3.0*s,np.sin(np.linspace(0,6.28,14))*2.2*s],(246,168,60)); info['eyes2'].append([float(e[0]/W),float(e[1]/H),float(3.4*s/W)])
L=[(0.36,0.492,0.62,1),(0.635,0.494,0.62,-1),(0.445,0.486,0.52,-1),(0.545,0.486,0.50,1),(0.105,0.545,0.86,1),(0.895,0.548,0.88,-1),(0.215,0.585,0.95,-1),(0.795,0.590,0.95,1)]+([(0.30,0.530,0.74,1),(0.71,0.536,0.74,-1),(0.075,0.655,1.20,1),(0.925,0.665,1.22,-1),(0.40,0.522,0.66,1),(0.60,0.524,0.66,-1),(0.50,0.516,0.60,1)] if DAY else [])
for x,y,s,f in sorted(L,key=lambda q:q[1]): fox(x,y,s,f,rs.random()<0.35)
for _ in range(900): # leaves, everywhere
    y=rs.uniform(0.50,1.0); x=rs.uniform(0,1); s=(0.30+1.35*(y-0.46)/0.54)*U; edge=abs(x-0.5)>0.26 or y>0.86; k=rs.random()
    if k<0.80 and (edge or rs.random()<0.45): leaf((x*W,y*H),rs.uniform(0,6.3),rs.uniform(9,20)*s,LEAF[rs.integers(4)],1.3*s if y>0.62 else 0)
    elif edge: a=rs.uniform(7,17)*s; q=np.linspace(0,2*math.pi,14); P=np.c_[np.cos(q)*a,np.sin(q)*a*0.46]*(1+0.12*rs.normal(size=(14,1))); fp((x*W,y*H)+P*1.16,INK); fp((x*W,y*H)+P,NEAR[0]); fp((x*W,y*H)+P*(0.8,0.55)+(-a*0.08,-a*0.13),NEAR[2] if DAY else NEAR[1])
if DAY: # long bars of light, the first the hollow has ever seen
    for a,w,k in((-0.62,0.050,0.30),(-0.36,0.075,0.34),(-0.10,0.055,0.24),(0.16,0.080,0.34),(0.42,0.055,0.30),(0.66,0.050,0.26)): c_=0.5+a*(v-0.195)*1.15; m=np.exp(-((u-c_)/(w*(0.25+0.95*(v-0.15))))**4)*np.clip((v-0.21)*5,0,1)*np.clip(1.25-v*0.9,0,1)*k; im=np.ascontiguousarray((255-(255-im)*(1-m[...,None]*np.array((1.0,0.82,0.50),np.float32))).astype(np.float32))
    mist(0.50,0.03,(255,224,160),0.30)
tree(0.015,0.83,0.082,CLOSE,3.4*U,0,0.5,6,0.03); tree(0.992,0.85,0.084,CLOSE,3.4*U,0,0.5,6,-0.03)
for _ in range(26): x=rs.uniform(-0.05,1.05); x=x if abs(x-0.5)>0.26 or rs.random()<0.10 else x+0.32*np.sign(x-0.5); RUST=LEAF; limb((x*W,-0.02*H),math.pi/2+rs.normal()*0.55,U*rs.uniform(70,180),U*rs.uniform(3,7),CLOSE,2.0*U,2,0.75,-0.02)
vg=1-(0.24 if DAY else 0.46)*np.clip(np.hypot((u-0.5)/0.80,(v-0.48)/0.76)-0.45,0,1)[...,None]; im=im*vg+cv2.GaussianBlur(im.astype(np.float32),(0,0),16*K)*(0.10 if DAY else 0.12)
from PIL import Image; Image.fromarray(cv2.resize(im.clip(0,255).astype(np.float32),(W0,H0),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)).save(out); json.dump(info,open(out+'.json','w')); print('eyes',len(info['eyes2']))
