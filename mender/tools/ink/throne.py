# Where the Cold Queen lives: an empty throne, a floor like still water, roses that have never opened, and one tall window with the whole valley in it. throne.py pond out.png [seed] [lit]
# With lit, there is a fire in every chimney down there, and the ice has begun to run.
import os, sys
LIT='lit' in sys.argv; sys.argv=[a for a in sys.argv if a!='lit']
here=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(here,'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0]); V=open(os.path.join(here,'village.py')).read()
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0=0.452; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t; q0=np.linspace(0,2*math.pi,30)
exec(V[V.index('def quad('):V.index('# the ground')]); exec(V[V.index('def drift('):V.index('def icicles(')])
im=np.ascontiguousarray(mix((46,42,104),(92,92,176),np.clip(np.exp(-((u-0.5)/0.30)**2-((v-0.26)/0.26)**2),0,1)).astype(np.float32))
# the back wall, in tall flat facets
for i in range(14): x0=i/14; c=np.array((66,64,142),float)*rs.uniform(0.80,1.14); fp([P_(x0,-0.02),P_(x0+1/14,-0.02),P_(x0+1/14+rs.uniform(-0.01,0.01),G0),P_(x0+rs.uniform(-0.01,0.01),G0)],c); stroke([P_(x0,-0.02),P_(x0,G0)],2.4*U,(110,112,204))
m=np.exp(-((u-0.5)/0.26)**2-((v-0.24)/0.24)**2)[...,None]*0.34; im=np.ascontiguousarray((im*(1-m)+np.array((206,190,236) if LIT else (160,170,250),np.float32)*m).astype(np.float32))
# the window
wx0,wx1,wy1,wy0,ap=0.318,0.682,0.400,0.130,0.012; frame=[P_(wx0,wy1),P_(wx0,wy0),P_(0.5-0.10,0.050),P_(0.5,ap),P_(0.5+0.10,0.050),P_(wx1,wy0),P_(wx1,wy1)]; C=np.mean(frame,0); fp((np.array(frame)-C)*(1.10,1.055)+C,INK); fp((np.array(frame)-C)*(1.085,1.048)+C,(150,160,236)); fp((np.array(frame)-C)*(1.02,1.012)+C,INK); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(frame)*8).astype(np.int32)],255,cv2.LINE_AA,3); M=(m.astype(np.float32)/255)[...,None]; keep=im.copy()
im=np.ascontiguousarray(mix((14,16,54),(206,140,150) if LIT else (92,104,190),np.clip(sm(0.0,0.31,v)**1.3,0,1)).astype(np.float32))
for _ in range(60 if LIT else 110): c=P_(rs.uniform(wx0,wx1),rs.uniform(0.02,0.28)); r_=rs.uniform(0.7,2.2)*U; fp(c+np.c_[np.cos(q0),np.sin(q0)]*r_,(220,226,255))
if not LIT: c=P_(0.59,0.115); fp(c+np.c_[np.cos(q0),np.sin(q0)]*44*U,(206,216,255)); fp(c+np.c_[np.cos(q0)-0.08,np.sin(q0)-0.08]*39*U,(236,240,255))
for base,amp,c in((0.300,0.050,(60,66,140)),(0.325,0.032,(80,90,168))): xs=np.linspace(wx0-0.02,wx1+0.02,15); ys=base-amp*np.abs(np.sin(xs*21+amp*60)); fp(np.r_[np.c_[xs*W,ys*H],[P_(wx1+0.02,0.5),P_(wx0-0.02,0.5)]],c)
fp([P_(wx0-0.02,0.322),P_(0.44,0.330),P_(0.56,0.326),P_(wx1+0.02,0.334),P_(wx1+0.02,0.45),P_(wx0-0.02,0.45)],(236,206,206) if LIT else (150,166,224)); fp([P_(wx0-0.02,0.356),P_(0.5,0.362),P_(wx1+0.02,0.350),P_(wx1+0.02,0.45),P_(wx0-0.02,0.45)],(216,184,206) if LIT else (124,140,206))
hs=[(rs.uniform(wx0+0.02,wx1-0.02),rs.uniform(0.330,0.392)) for _ in range(60)]; sel=[]
for h_ in sorted(hs,key=lambda q:q[1]):
    if all(abs(h_[0]-q[0])>0.026 or abs(h_[1]-q[1])>0.013 for q in sel): sel.append(h_)
for x_,y_ in sel[:30]: # thirty of them
    z=0.55+(y_-0.33)*7; c=P_(x_,y_); f=lambda a,b:c+np.array((a,b))*z*U; quad([f(-9,0),f(-9,-10),f(0,-19),f(9,-10),f(9,0)],(140,86,92) if LIT else (52,56,112),1.5); fp([f(-11,-9),f(0,-21),f(11,-9),f(9,-7),f(0,-16),f(-9,-7)],(255,240,232) if LIT else (206,220,250)); fp([f(-3,-3),f(-3,-9),f(3,-9),f(3,-3)],(255,214,110) if LIT else (28,32,78)); quad([f(4,-14),f(4,-23),f(8,-23),f(8,-12)],(110,80,96) if LIT else (56,58,108),1)
    if LIT: g=np.exp(-((Xp-c[0])/(20*z*U))**2-((Yp-c[1]+6*U)/(16*z*U))**2)[...,None]*0.75; y0,y1,x0,x1=[int(k) for k in(max(0,c[1]-70*U),c[1]+60*U,max(0,c[0]-80*U),c[0]+80*U)]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-g[y0:y1,x0:x1])+np.array((255,186,90),np.float32)*g[y0:y1,x0:x1]; stroke(bez(f(6,-24),f(14,-44),f(4,-66)),7*z*U,(236,216,226))
im=np.ascontiguousarray((keep*(1-M)+im*M).astype(np.float32))
for x_ in(0.409,0.5,0.591): stroke([P_(x_,wy1),P_(x_,0.045 if x_!=0.5 else 0.012)],8*U,INK); stroke([P_(x_,wy1),P_(x_,0.046 if x_!=0.5 else 0.013)],4.4*U,(176,186,246))
for y_ in(0.130,0.262): stroke([P_(wx0,y_),P_(wx1,y_)],7*U,INK); stroke([P_(wx0,y_),P_(wx1,y_)],3.8*U,(176,186,246))
# the floor, and everything upside down in it
hz=int(G0*H); n=H-hz; src=im[:hz][::-1]; rows=np.clip((np.arange(n)*0.76).astype(int),0,hz-1); ref=G(src[rows],(3.0*U,1.6*U,0)); t=np.linspace(0,1,n)[:,None,None]; im[hz:]=ref*(0.62-0.24*t)+np.array((60,58,140) if not LIT else (110,80,130),np.float32)*(0.36+0.22*t); im=np.ascontiguousarray(im.astype(np.float32)); fp([P_(-0.02,G0-0.008),P_(1.02,G0-0.008),P_(1.02,G0+0.004),P_(-0.02,G0+0.004)],INK); fp([P_(-0.02,G0-0.006),P_(1.02,G0-0.006),P_(1.02,G0+0.001),P_(-0.02,G0+0.001)],(176,186,246))
for i in range(8): y_=G0+0.012+(1-G0)*(i/8)**1.8; stroke([P_(-0.02,y_),P_(0.5,y_+0.002),P_(1.02,y_)],(1+3*i/8)*U,(120,126,214))
for k in np.linspace(-2.6,2.6,13): stroke([P_(0.5+k*0.13,G0+0.004),P_(0.5+k*0.62,1.03)],2.0*U,(112,118,206))
# pillars of ice, two and two, with roses climbing them
def rose(c,r): fp(c+np.c_[np.cos(q0),np.sin(q0)]*r*1.14,INK); fp(c+np.c_[np.cos(q0),np.sin(q0)]*r,(172,200,240)); fp(c+np.c_[np.cos(q0)*0.8-0.14,np.sin(q0)*0.8-0.14]*r,(222,236,255)); [stroke(c+np.c_[np.cos(q0[:20]+j*1.9)*r*z,np.sin(q0[:20]+j*1.9)*r*z],r*0.13,(96,128,200)) for j,z in enumerate((0.62,0.40,0.20))]
def pillar(x,s,y):
    w=46*s*U; b=P_(x,y); top=-0.02*H; X=lambda a:b[0]+a*w; fp([(X(-1.16),b[1]),(X(-1.10),top),(X(1.10),top),(X(1.16),b[1])],INK); fp([(X(-1.06),b[1]),(X(-1.0),top),(X(1.0),top),(X(1.06),b[1])],(108,116,208)); fp([(X(-1.04),b[1]),(X(-0.98),top),(X(-0.30),top),(X(-0.36),b[1])],(206,216,255)); fp([(X(-0.36),b[1]),(X(-0.30),top),(X(0.16),top),(X(0.10),b[1])],(154,166,240)); quad([(X(-1.5),b[1]+16*s*U),(X(-1.35),b[1]-26*s*U),(X(1.35),b[1]-26*s*U),(X(1.5),b[1]+16*s*U)],(134,142,226),3); fp([(X(-1.4),b[1]-10*s*U),(X(-1.32),b[1]-24*s*U),(X(1.32),b[1]-24*s*U),(X(1.3),b[1]-14*s*U)],(224,232,255)); ys=np.linspace(b[1]-30*s*U,b[1]-1.15*w*9,60); L=np.array([(X(1.05*math.sin(k*0.20+x*9)),yy) for k,yy in enumerate(ys)]); stroke(L,12*s*U,INK); stroke(L,7*s*U,(128,120,196))
    for k in range(4,58,7): c=L[k]; e=np.array((1 if k%2 else -1,-0.5)); fp([c,c+e*26*s*U+(0,8*s*U),c+e*40*s*U,c+e*24*s*U-(0,10*s*U)],INK); fp([c+e*3*s*U,c+e*25*s*U+(0,5*s*U),c+e*36*s*U,c+e*23*s*U-(0,7*s*U)],(150,186,232)); rose(c-e*8*s*U,(15+5*math.sin(k))*s*U)
pillar(0.215,0.86,G0+0.026); pillar(0.785,0.86,G0+0.026)
# the throne: nobody is in it
c=P_(0.885,G0+0.150); f=lambda a,b:c+np.array((a,b))*1.18*U
for i,(w,y_) in enumerate(((150,34),(122,14),(96,-6))): quad([f(-w,y_+20),f(-w+8,y_),f(w-8,y_),f(w,y_+20)],(124,130,220),2.8); fp([f(-w+8,y_+7),f(-w+10,y_+1),f(w-10,y_+1),f(w-8,y_+7)],(230,236,255))
for a,h_ in((-66,210),(-44,270),(-22,330),(0,380),(22,330),(44,270),(66,210)): quad([f(a-13,-20),f(a-13,-h_*0.72),f(a,-h_),f(a+13,-h_*0.72),f(a+13,-20)],(126,138,230),2.6); fp([f(a-12,-20),f(a-12,-h_*0.71),f(a,-h_+4),f(a-3,-h_*0.70),f(a-4,-20)],(220,230,255))
quad([f(-60,-8),f(-60,-74),f(60,-74),f(60,-8)],(92,98,190),2.8); quad([f(-66,-74),f(-56,-92),f(56,-92),f(66,-74)],(206,216,255),2.6); [quad([f(k*60-12,-8),f(k*60-12,-124),f(k*60+12,-124),f(k*60+12,-8)],(150,160,240),2.6) for k in(-1,1)]; [rose(f(k*60,-132),17*U) for k in(-1,1)]; quad([f(-34,-92),f(-30,-108),f(6,-112),f(16,-92)],(150,60,86),2.2) # a cushion. Somebody has sat on it exactly once
pillar(0.035,1.55,G0+0.150); pillar(1.045,1.30,G0+0.260)
for _ in range(26): x_=rs.uniform(0.02,0.98); l=rs.uniform(24,90)*U; c=P_(x_,-0.004); w=rs.uniform(7,13)*U; fp([c+(-w-2.4*U,0),c+(0,l+6*U),c+(w+2.4*U,0)],INK); fp([c+(-w,0),c+(0,l),c+(w,0)],(150,164,240)); fp([c+(-w,0),c+(0,l),c+(-w*0.2,0)],(232,240,255))
# moonlight, or something warmer, lying on the floor
L_=[P_(0.36,G0+0.010),P_(0.64,G0+0.010),P_(0.80,0.98),P_(0.20,0.98)]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(L_)).astype(np.int32)],255); m=G(m.astype(np.float32)/255,14*U)[...,None]*0.26; im=im*(1-m)+np.array((255,196,140) if LIT else (206,216,255),np.float32)*m
if LIT:
    for _ in range(70): c=P_(rs.uniform(0.02,0.98),rs.uniform(0.05,0.98)); r_=rs.uniform(2,5)*U; stroke([c-(0,r_*5),c],r_*0.8,(236,246,255)); fp(c+np.c_[np.cos(q0),np.sin(q0)]*r_,(240,248,255))
vg=1-0.46*np.clip(np.hypot((u-0.5)/0.74,(v-0.46)/0.74)-0.42,0,1); im=im*vg[...,None]*np.array((1.04,0.98,0.96) if LIT else (0.96,0.96,1.0),np.float32); a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); print('ok')
