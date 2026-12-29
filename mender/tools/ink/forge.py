# Bram's forge: one fire, about as big as a cat, in a hearth built for a much bigger one. Tools in rows, snow at the window, and twenty years of marks on the wall. forge.py pond out.png [seed]
# Also writes out.png.json: where the fire is. The fire itself is drawn live by js/scene.js and js/living.js, so here there is only its light.
import os, sys
COLD='cold' in sys.argv; sys.argv=[a for a in sys.argv if a!='cold'] # cold: the fire is out, and there is only the window
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0])
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t; q0=np.linspace(0,2*math.pi,30)
def quad(P,c,w=3.0): P=np.array(P,float); C=P.mean(0); d=P-C; fp(C+d*(1+2.0*w*U/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1)),INK); fp(P,c)
def rect(x0,y0,x1,y1,c,w=3.0): quad([P_(x0,y1),P_(x0,y0),P_(x1,y0),P_(x1,y1)],c,w)
def ell(x,y,rx,ry,c): fp(P_(x,y)+np.c_[np.cos(q0)*rx*U,np.sin(q0)*ry*U],c)
def shade(c,k): return tuple(min(255,x*k) for x in c)
F=(0.500,0.352); FL=0.452 # the fire, and where the floor begins
im=np.zeros((H,W,3),np.float32); im[:]=(58,44,58)
# the back wall: big stones
rs=np.random.default_rng(seed); rows=17; y=-0.01
for r_ in range(rows):
    h_=(FL+0.02)/rows*1.05; x=-rs.uniform(0,0.08)
    while x<1.02:
        w_=rs.uniform(0.055,0.120); d=math.hypot((x+w_/2-F[0])*1.0,(y+h_/2-F[1])*1.15); k=np.clip(1.30-d*1.9,0.42,1.2); c=np.array((116,86,88),float)*rs.uniform(0.86,1.12); c=c*k*(1,0.94+0.06*k,1.10-0.20*k); g_=0.0022; Q=[P_(x+g_,y+h_-g_),P_(x+g_+rs.uniform(0,0.004),y+g_),P_(x+w_-g_,y+g_+rs.uniform(0,0.003)),P_(x+w_-g_-rs.uniform(0,0.004),y+h_-g_)]; fp(Q,INK); C=np.mean(Q,0); q=(np.array(Q)-C)*0.965+C; fp(q,c); fp([q[1],q[2],up(q[2],q[3],0.24),up(q[1],q[0],0.24)],np.array(c)*1.20); fp([q[3],q[0],up(q[0],q[1],0.16),up(q[3],q[2],0.16)],np.array(c)*0.72)
        if rs.random()<0.35: a=C+rs.normal(size=2)*(0.012*W,0.006*H); stroke([a,a+(rs.uniform(10,30)*U,rs.uniform(-6,6)*U)],2.2*U,np.array(c)*0.6)
        x+=w_
    y+=h_
# the floor: flagstones running away from us
def fl(a,t): z=t**1.75; return P_(0.5+(a-0.5)*(0.86+1.5*z),FL+(1.02-FL)*z)
for i in range(9):
    t0,t1=i/9,(i+1)/9; off=(i%2)*0.5
    for k in range(-3,11): a0,a1=(k+off)/7,(k+1+off)/7; Q=np.array([fl(a0,t1),fl(a0,t0),fl(a1,t0),fl(a1,t1)]); C=Q.mean(0); d=math.hypot((C[0]/W-F[0])*1.05,(C[1]/H-FL)*0.80); kk=np.clip(1.34-d*1.55,0.40,1.25); c=np.array((126,94,92),float)*rs.uniform(0.88,1.10)*kk*(1,0.95+0.05*kk,1.12-0.22*kk); fp(Q,INK); q=(Q-C)*(0.972,0.95)+C; fp(q,c); fp([q[1],q[2],up(q[2],q[3],0.10),up(q[1],q[0],0.10)],c*1.18)
rect(-0.02,FL-0.012,1.02,FL+0.006,(62,44,52),2)
# beams under the roof, with snow light coming between them
for x in(-0.02,0.24,0.76,1.02): rect(x-0.022,-0.02,x+0.022,FL-0.010,(74,50,52),3); fp([P_(x-0.020,FL-0.012),P_(x-0.020,0),P_(x-0.010,0),P_(x-0.010,FL-0.012)],(110,72,62) if x>0.5 else (58,40,48)); fp([P_(x+0.010,FL-0.012),P_(x+0.010,0),P_(x+0.020,0),P_(x+0.020,FL-0.012)],(58,40,48) if x>0.5 else (110,72,62))
rect(-0.03,0.030,1.03,0.072,(82,54,54),3); fp([P_(-0.03,0.060),P_(1.03,0.060),P_(1.03,0.070),P_(-0.03,0.070)],(128,82,64)); [stroke([P_(a,0.040+0.006*math.sin(a*30)),P_(a+0.09,0.042)],2.4*U,(54,36,42)) for a in np.linspace(0,0.95,11)]
# the hearth: a stone arch, a hood, and a chimney going up
hx0,hx1,hy=0.340,0.660,0.418; rect(hx0+0.045,0.066,hx1-0.045,0.205,(104,76,80),3); quad([P_(hx0-0.020,0.262),P_(hx0+0.040,0.196),P_(hx1-0.040,0.196),P_(hx1+0.020,0.262)],(134,94,86),3.4); fp([P_(hx0-0.016,0.260),P_(hx0+0.012,0.230),P_(hx1-0.012,0.230),P_(hx1+0.016,0.260)],(170,114,88)); rect(hx0-0.034,0.258,hx1+0.034,0.278,(96,66,62),3.4); fp([P_(hx0-0.032,0.270),P_(hx1+0.032,0.270),P_(hx1+0.032,0.277),P_(hx0-0.032,0.277)],(176,112,74))
rect(hx0,0.276,hx1,FL+0.002,(118,84,82),3.4)
arch=np.r_[[P_(hx0+0.044,hy)],np.c_[(0.5+np.cos(np.linspace(math.pi,0,22))*(0.5-hx0-0.044))*W,(0.352-np.sin(np.linspace(math.pi,0,22))*0.058)*H],[P_(hx1-0.044,hy)]]; ac=arch.mean(0)
for i in range(1,len(arch)-2): a,b=arch[i],arch[i+1]; o=lambda p:p+(p-P_(0.5,0.375))/np.linalg.norm((p-P_(0.5,0.375)))*30*U; (i%2) or quad([a,o(a),o(arch[min(i+2,len(arch)-2)]),arch[min(i+2,len(arch)-2)]],shade((160,110,92),rs.uniform(0.88,1.10)),1.8)
for sx in(0,1):
    for k in range(3): x_=hx0+0.006 if not sx else hx1-0.040; yy=0.362+k*0.019; rect(x_,yy,x_+0.034,yy+0.0165,shade((152,106,92),rs.uniform(0.86,1.08)),1.6)
fp((arch-ac)*(1.02,1.03)+ac,INK); fp(arch,(38,16,18)); g=np.exp(-((Xp-F[0]*W)/(0.10*W))**2-((Yp-0.398*H)/(0.040*H))**2)[...,None]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(arch*8).astype(np.int32)],255,cv2.LINE_AA,3); g=g*(m.astype(np.float32)/255)[...,None]; im=np.ascontiguousarray((im*(1-g*0.92)+np.array((214,84,26),np.float32)*g*0.92).astype(np.float32))
rect(hx0-0.026,hy-0.004,hx1+0.026,hy+0.030,(146,100,86),3.4); fp([P_(hx0-0.024,hy-0.002),P_(hx1+0.024,hy-0.002),P_(hx1+0.020,hy+0.007),P_(hx0-0.020,hy+0.007)],(226,140,82)); [stroke([P_(a,hy+0.010),P_(a+0.004,hy+0.028)],2.6*U,INK) for a in np.linspace(hx0+0.03,hx1-0.03,6)]
for a,b,r_,c in((0.452,0.4105,-0.10,(92,54,44)),(0.508,0.4110,0.12,(110,62,46)),(0.480,0.4030,0.02,(126,72,50))): e=np.array((math.cos(r_),math.sin(r_)))*46*U; p=P_(a+0.01,b); n_=np.array((-e[1],e[0]))/46/U*9*U; quad([p-e-n_,p+e-n_,p+e+n_,p-e+n_],c,2.4); fp([p-e-n_,p+e-n_,p+e-n_*0.4,p-e-n_*0.4],(255,170,84)); fp(p+e+np.c_[np.cos(q0)*5*U,np.sin(q0)*9*U],(196,128,86))
info['caps'].append([F[0],0.398,0.030])
# the window: night, snow, and the well with a man at it
wx,wy,ww,wh=0.872,0.215,0.066,0.062; rect(wx-ww-0.010,wy-wh-0.009,wx+ww+0.010,wy+wh+0.009,(104,68,58),3.4); rect(wx-ww,wy-wh,wx+ww,wy+wh,(30,48,98),2); ell(wx,wy+wh*1.0,70,24,(150,180,232)); fp([P_(wx-ww,wy+wh),P_(wx-ww,wy+wh*0.42),P_(wx+ww,wy+wh*0.34),P_(wx+ww,wy+wh)],(168,194,240)); m=np.exp(-((Yp-(wy-wh*0.55)*H-10*U*np.sin(Xp/40/U))/(16*U))**2)*(np.abs(Xp-wx*W)<ww*W)*0.55; im[:]=im*(1-m[...,None])+np.array((70,220,170),np.float32)*m[...,None]
c=P_(wx+0.012,wy+wh*0.62); f=lambda a,b:c+np.array((a,b))*0.62*U; quad([f(-26,0),f(-27,-18),f(20,-18),f(19,0)],(96,108,150),1.8); [quad([f(a-3,-16),f(a-3,-62),f(a+3,-62),f(a+3,-16)],(78,58,76),1.4) for a in(-22,15)]; quad([f(-34,-58),f(-4,-82),f(26,-58)],(214,230,252),1.8); quad([f(32,2),f(30,-34),f(38,-50),f(50,-50),f(56,-34),f(54,2)],(92,102,152),1.8); fp(f(44,-58)+np.c_[np.cos(q0),np.sin(q0)]*8*0.62*U,(186,190,224)); fp([f(34,-60),f(38,-72),f(50,-72),f(54,-60)],(130,96,120)); stroke([f(36,-42),f(16,-34)],8*0.62*U,(92,102,152)); fp([f(24,4),f(26,-70),f(40,-84),f(60,-70),f(62,4)],(150,200,246)) if 0 else None
for a in(-1,0,1): stroke([P_(wx+a*ww*0.0 if a==0 else wx+a*ww*1.0,wy-wh),P_(wx+a*ww*0.0 if a==0 else wx+a*ww*1.0,wy+wh)],8*U,INK) if a==0 else None
stroke([P_(wx,wy-wh),P_(wx,wy+wh)],4*U,(150,98,70)); stroke([P_(wx-ww,wy),P_(wx+ww,wy)],8*U,INK); stroke([P_(wx-ww,wy),P_(wx+ww,wy)],4*U,(150,98,70)); fp([P_(wx-ww-0.006,wy+wh+0.004),P_(wx-ww*0.4,wy+wh-0.008),P_(wx+ww*0.5,wy+wh-0.005),P_(wx+ww+0.006,wy+wh+0.004)],(222,234,252)); rect(wx-ww-0.018,wy+wh+0.004,wx+ww+0.018,wy+wh+0.016,(120,78,62),2.6)
# twenty years, in fives, scratched into the wall on the other side
for r_ in range(6):
    for k in range(4 if r_<5 else 2):
        c=P_(0.075+k*0.036,0.125+r_*0.022); [stroke([c+(j*7*U,rs.normal()*1.5*U),c+((j*7+rs.normal())*U,22*U)],3.0*U,(226,176,140)) for j in range(4)]; stroke([c+(-6*U,18*U),c+(28*U,3*U)],3.0*U,(226,176,140))
# tools on a rail, each in its own place
rail=0.290; rect(0.040,rail-0.004,0.222,rail+0.004,(96,64,58),2.4)
def tool(x,k):
    p=P_(x,rail); s=U; stroke([p,p+(0,86*s)],11*s,INK); stroke([p,p+(0,85*s)],6*s,(166,108,76))
    if k==0: quad([p+(-20*s,84*s),p+(-20*s,104*s),p+(20*s,104*s),p+(20*s,84*s)],(120,124,142),2.4); fp([p+(-19*s,85*s),p+(-19*s,91*s),p+(19*s,91*s),p+(19*s,85*s)],(210,190,176))
    elif k==1: [quad([p+(j*2*s,60*s),p+(j*13*s,96*s),p+(j*5*s,120*s),p+(j*8*s,96*s)],(112,116,136),2) for j in(-1,1)]
    elif k==2: quad([p+(-7*s,80*s),p+(-26*s,92*s),p+(-22*s,112*s),p+(8*s,102*s),p+(8*s,80*s)],(126,130,150),2.4); fp([p+(-24*s,94*s),p+(-21*s,110*s),p+(-15*s,108*s),p+(-17*s,90*s)],(214,206,206))
    else: fp(p+(0,102*s)+np.c_[np.cos(q0)*18*s,np.sin(q0)*18*s],INK); fp(p+(0,102*s)+np.c_[np.cos(q0)*15*s,np.sin(q0)*15*s],(130,120,132)); fp(p+(0,102*s)+np.c_[np.cos(q0)*9*s,np.sin(q0)*9*s],(66,48,56))
for i,x in enumerate((0.062,0.098,0.134,0.170,0.204)): tool(x,(0,1,2,3,0)[i])
# the anvil, on its block
c=P_(0.205,0.560); s=1.25*U; f=lambda a,b:c+np.array((a,b))*s; ell(0.205,0.566,110,18,(40,28,38)); quad([f(-46,0),f(-50,-62),f(50,-62),f(46,0)],(120,78,60),3); fp(f(0,-62)+np.c_[np.cos(q0)*50*s,np.sin(q0)*10*s],INK); fp(f(0,-62)+np.c_[np.cos(q0)*47*s,np.sin(q0)*8*s],(176,120,84)); [stroke([f(a,-52),f(a-1,-4)],2.6*s,(74,46,42)) for a in(-32,-14,8,26)]; [stroke([f(-49,b),f(49,b)],7*s,INK) or stroke([f(-48,b),f(48,b)],4*s,(110,112,130)) for b in(-46,-14)]
quad([f(-30,-62),f(-20,-78),f(-18,-90),f(18,-90),f(20,-78),f(30,-62)],(74,76,96),3); quad([f(-78,-112),f(-46,-92),f(44,-90),f(46,-120),f(-40,-120)],(94,96,118),3); fp([f(-76,-112),f(-40,-119),f(45,-119),f(45,-112),f(-42,-110)],(232,186,140)); fp([f(20,-110),f(44,-110),f(43,-92),f(26,-92)],(150,112,104))
# the woodpile, which is nearly all gone: five places, five logs
c=P_(0.800,0.540); s=1.15*U; f=lambda a,b:c+np.array((a,b))*s; ell(0.80,0.548,130,18,(40,28,38)); [quad([f(a-5,4),f(a-5,-104),f(a+5,-104),f(a+5,4)],(98,66,56),2.6) for a in(-88,88)]; quad([f(-92,-2),f(-92,-10),f(92,-10),f(92,-2)],(98,66,56),2.4)
for a in(-56,-14,28): fp(f(a,-29)+np.c_[np.cos(q0),np.sin(q0)]*21*s,INK); fp(f(a,-29)+np.c_[np.cos(q0),np.sin(q0)]*18*s,(128,82,60)); fp(f(a,-29)+np.c_[np.cos(q0),np.sin(q0)]*14.5*s,(224,164,112)); [stroke(f(a,-29)+np.c_[np.cos(q0[:24]+a),np.sin(q0[:24]+a)]*r_*s,1.8*s,(150,98,70)) for r_ in(9,4.5)]
# a stool, a kettle, and a cup, for one
c=P_(0.330,0.505); s=1.0*U; f=lambda a,b:c+np.array((a,b))*s; [stroke([f(a*0.8,-34),f(a,0)],11*s,INK) or stroke([f(a*0.8,-34),f(a,-1)],6*s,(150,98,70)) for a in(-26,0,26)]; fp(f(0,-38)+np.c_[np.cos(q0)*37*s,np.sin(q0)*11*s],INK); fp(f(0,-39)+np.c_[np.cos(q0)*34*s,np.sin(q0)*8.6*s],(206,138,90))
c=P_(0.610,0.412); s=0.95*U; f=lambda a,b:c+np.array((a,b))*s; stroke(bez(f(-14,-26),f(0,-58),f(14,-26)),8*s,INK); stroke(bez(f(-14,-26),f(0,-56),f(14,-26)),4*s,(150,150,166)); quad([f(-20,0),f(-22,-18),f(-10,-30),f(10,-30),f(22,-18),f(20,0)],(84,84,104),2.6); fp([f(-20,-2),f(-21,-18),f(-10,-29),f(-6,-29),f(-12,-14),f(-12,-2)],(236,160,104)); quad([f(20,-10),f(36,-26),f(38,-20),f(20,-2)],(84,84,104),2)
# the light of the fire, over everything, and the dark round the edges
if COLD: L9=im@np.array((0.34,0.50,0.16),np.float32); im=L9[...,None]*np.array((0.40,0.52,0.86),np.float32)*1.05+im*0.10; w9=np.exp(-((u-wx+0.10)/0.26)**2-((v-0.46)/0.20)**2)[...,None]*0.40; im=im*(1+w9)+np.array((30,56,120),np.float32)*w9
g=(0.0 if COLD else 1.0)*np.exp(-((u-F[0])/0.36)**2-((v-0.420)/0.21)**2)[...,None]; im=im*(0.70+0.62*g)*(1+g*np.array((0.16,0.02,-0.16),np.float32)); m=np.exp(-((u-F[0])/0.20)**2-((v-0.500)/0.060)**2)[...,None]*(0.0 if COLD else 0.34)*(v>FL)[...,None]; im=im*(1-m)+np.array((255,150,66),np.float32)*m
b=np.exp(-((u-wx)/0.10)**2-((v-wy)/0.09)**2)[...,None]*0.20; im=im*(1-b)+np.array((120,166,240),np.float32)*b; vg=1-0.62*np.clip(np.hypot((u-0.5)/0.76,(v-0.44)/0.74)-0.36,0,1); im=im*vg[...,None]; a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); json.dump(info,open(out+'.json','w')); print(json.dumps(info['caps']))
