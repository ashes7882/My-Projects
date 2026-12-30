# The Flats by night. flatland.py pond out.png grass|tilling|bridge [seed]   (the first word only sets the size of the picture)
# grass: a path through grass taller than a fox. tilling: eleven houses, every shutter closed, a poster on every wall. bridge: where the toll is, and nobody to pay it to.
# The light at the top of the tower is not painted: js/scene.js turns it (beam). lamp() says where it is.
import os, sys
PLACE=[a for a in sys.argv if a in('grass','tilling','bridge')][0]; sys.argv=[a for a in sys.argv if a!=PLACE]
here=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(here,'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0])
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0={'grass':0.440,'tilling':0.455,'bridge':0.430}[PLACE]; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t; q0=np.linspace(0,6.28,40)
def quad(P,c,w=3.0): P=np.array(P,float); C=P.mean(0); d=P-C; fp(C+d*(1+2.0*w*U/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1)),INK); fp(P,c)
def disc(c,r,col,ry=None): fp(c+np.c_[np.cos(q0)*r,np.sin(q0)*(ry or r)],col)
im=np.ascontiguousarray(mix((14,18,56),(112,122,196),np.clip(sm(0,G0,v)**1.25*0.95+0.22*np.exp(-((u-0.5)/0.34)**2-((v-G0)/0.13)**2),0,1)).astype(np.float32))
for _ in range(210): x_,y_=rs.uniform(0,1),rs.uniform(0,0.34); disc(P_(x_,y_),rs.uniform(0.7,2.5)*U,(214,222,255))
def cloud(x,y,s,c,hi):
    for dx,dy,r in((-1.5,0.1,0.55),(-0.7,-0.15,0.8),(0.2,-0.28,1.0),(1.1,-0.05,0.75),(1.9,0.12,0.5)): disc(P_(x,y)+np.array((dx,dy))*s*U,r*s*U,c,r*s*U*0.55)
    for dx,dy,r in((-0.75,-0.28,0.62),(0.12,-0.46,0.78),(1.05,-0.18,0.55)): disc(P_(x,y)+np.array((dx,dy))*s*U,r*s*U,hi,r*s*U*0.42)
cloud(0.14,0.13,64,(44,54,112),(64,78,146)); cloud(0.90,0.20,56,(46,56,116),(66,80,150)); cloud(0.55,0.065,42,(38,48,104),(56,70,138))
TW={'grass':(0.715,0.225,1.0),'tilling':(0.505,0.175,1.05),'bridge':(0.235,0.150,1.45)}[PLACE]
def tower(x,y,s): # y: where the lamp is
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a,b))*s; b_=(H*(G0+0.01)-c[1])/s
    quad([f(-46,b_),f(-26,44),f(26,44),f(46,b_)],(58,66,122),3); fp([f(6,b_),f(6,44),f(26,44),f(46,b_)],(40,46,96)); fp([f(-42,b_),f(-23,46),f(-15,46),f(-28,b_)],(98,110,178)); n=int(b_/34)
    for i in range(1,n): yy=44+(b_-44)*i/n; w_=26+20*i/n; stroke([f(-w_*0.9,yy),f(0,yy+4),f(w_*0.9,yy)],2.2*s,(36,42,88))
    for i,yy in enumerate((90,150,215)):
        if yy<b_-30: fp([f(-7,yy+22),f(-7,yy+5),f(0,yy-5),f(7,yy+5),f(7,yy+22)],INK); fp([f(-4.6,yy+20),f(-4.6,yy+6),f(0,yy-1),f(4.6,yy+6),f(4.6,yy+20)],(255,214,130) if i!=1 else (30,34,80))
    quad([f(-44,46),f(-44,28),f(44,28),f(44,46)],(78,88,152),3); [fp([f(a-3,28),f(a-3,14),f(a+3,14),f(a+3,28)],INK) for a in(-38,-24,24,38)]; stroke([f(-44,14),f(0,12),f(44,14)],4*s,INK)
    quad([f(-21,28),f(-21,-24),f(21,-24),f(21,28)],(255,244,196),3); disc(f(0,2),17*s,(255,255,240)); [stroke([f(a,28),f(a,-24)],3*s,INK) for a in(-21,-8,8,21)]
    quad([f(-32,-22),f(0,-66),f(32,-22)],(66,76,142),3); fp([f(2,-24),f(0,-62),f(28,-24)],(44,50,104)); stroke([f(0,-66),f(0,-88)],3.4*s,INK); disc(f(0,-90),5*s,INK)
def hills(L):
    for base,amp,c,hi,ph in L:
        xs=np.linspace(-0.05,1.05,40); ys=base-amp*(0.5+0.5*np.sin(xs*7+ph))-amp*0.35*np.sin(xs*17+ph*2); T_=np.c_[xs*W,ys*H]; fp(np.r_[T_,[(1.05*W,H*0.6),(-0.05*W,H*0.6)]],c); fp(np.r_[T_,(T_+(0,9*U))[::-1]],hi)
hills(((G0-0.040,0.050,(70,80,148),(108,120,188),0.6),)); tower(*TW); hills(((G0-0.012,0.036,(56,72,132),(92,112,176),2.4),)); mist(G0-0.010,0.045,(160,170,232),0.5)
def blade(x,y,h,w,lean,c): a=P_(x,y); t=a+np.array((lean*h,-h)); m=np.array((w,0)); k=a+np.array((lean*h*0.25,-h*0.55)); fp(np.r_[bez(a-m,k-m*0.7,t),bez(t,k+m*0.7,a+m)],c)
def turf(y0,y1,rows,h,cols,skip=None,dens=70): # rows of grass, back to front
    for r in range(rows):
        t=(r+0.5)/rows; y=y0+(y1-y0)*t**1.25; hh=h*(0.42+0.75*t)*H; c=cols[r%len(cols)]; n=int(dens*(1.25-0.55*t))
        for i in rs.permutation(n):
            x=(i+rs.uniform(0,1))/n*1.08-0.04
            if skip and skip(x,y): continue
            l=hh*rs.uniform(0.6,1.25); g_=rs.uniform(0.86,1.16)*(0.80+0.32*(1-t)); blade(x,y+0.004,l,(2.2+4.2*t)*U*rs.uniform(0.8,1.3),0.16+0.13*math.sin(x*9+r)+rs.normal()*0.10,tuple(np.clip(np.array(c)*g_,0,255)))
def ground(c0,c1): # flat, in two tones
    global im
    top_=G0+0.004+0.004*np.sin(u*9+1); gnd=np.clip((v-top_)*H/2+0.5,0,1)[...,None]; near=np.clip((v-G0)/(1-G0),0,1); nz=cv2.resize(G(rs.normal(size=(H//16+2,W//16+2)),(1.8,9)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz=(nz-nz.min())/np.ptp(nz); two=G(np.clip((nz-0.52)*50,0,1).astype(np.float32),1.6)[...,None]
    s9=(np.array(c0,np.float32)*two+np.array(c1,np.float32)*(1-two))*(1-0.22*near[...,None]**2); im=np.ascontiguousarray((im*(1-gnd)+s9*gnd).astype(np.float32))
GRASS=((58,92,132),(48,80,120),(68,104,140),(42,70,110))
def path(cx,w0,w1,c,edge,p=1.10): # a path that comes towards you. cx: a function of how near it is, 0 to 1
    t=np.linspace(0,1.04,60); ys=G0+0.006+(1-G0)*t; hw=w0+(w1-w0)*t**p; x=np.array([cx(k) for k in t]); wob=0.010*np.sin(t*23)*t; L=np.c_[(x-hw+wob)*W,ys*H]; R_=np.c_[(x+hw+wob*0.7)*W,ys*H]; fp(np.r_[L-(7*U,0),(R_+(7*U,0))[::-1]],edge); fp(np.r_[L,R_[::-1]],c); return lambda xx,yy:abs(xx-cx(np.clip((yy-G0)/(1-G0),0,1)))<(w0+(w1-w0)*np.clip((yy-G0)/(1-G0),0,1)**p)*1.02
def pebbles(on,n,c0,c1):
    for _ in range(n):
        x,y=rs.uniform(0,1),rs.uniform(G0+0.03,0.99)
        if on(x,y): z=(y-G0)/(1-G0); r=rs.uniform(3,9)*U*(0.4+z); c=P_(x,y); disc(c+(0,r*0.35),r*1.12,c1,r*0.62); disc(c,r,c0,r*0.55)
def poster(c,w,h,tilt=0.0): # Nim, wanted, by somebody who has never met her
    a=math.cos(tilt); b=math.sin(tilt); f=lambda x,y:np.array(c)+np.array((x*a-y*b,x*b+y*a)); quad([f(-w,-h),f(w,-h),f(w,h),f(-w,h)],(238,226,198),2.0); fp([f(-w*0.72,-h*0.86),f(w*0.72,-h*0.86),f(w*0.72,-h*0.68),f(-w*0.72,-h*0.68)],INK); o=lambda x,y,r,ry,col:fp(np.array([f(x+math.cos(k)*r,y+math.sin(k)*ry) for k in q0]),col); o(0,-h*0.10,w*0.50,h*0.34,(204,146,92)); [o(k*w*0.18,-h*0.16,w*0.055,h*0.055,INK) for k in(-1,1)]; stroke([f(-w*0.2,h*0.10),f(0,h*0.05),f(w*0.2,h*0.11)],max(2.0*U,w*0.07),INK); [stroke([f(k*w*0.10,-h*0.40),f(k*w*0.13-w*0.04,-h*0.56),f(k*w*0.12+w*0.03,-h*0.50)],max(2.2*U,w*0.10),(206,72,52)) for k in range(-4,5)]; [stroke([f(-w*0.66,h*(0.42+0.18*i)),f(w*(0.66-0.4*(i==2)),h*(0.42+0.18*i))],max(1.6*U,w*0.06),(70,60,80)) for i in(0,1,2)]
def lamp_post(x,y,s):
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a,b))*s; quad([f(-6,0),f(-4,-150),f(4,-150),f(6,0)],(74,62,92),2.4); quad([f(-13,2),f(-10,-13),f(10,-13),f(13,2)],(74,62,92),2.4); quad([f(-15,-150),f(-20,-190),f(20,-190),f(15,-150)],(255,206,112),2.6); disc(f(0,-168),9*s,(255,246,206)); quad([f(-26,-188),f(0,-214),f(26,-188)],(74,62,92),2.4)
def fence(x0,y0,x1,y1,n,s0,s1,c=((132,102,110),(92,70,92),(176,146,146))):
    a,b=P_(x0,y0),P_(x1,y1); pts=[(a*(1-t)+b*t,s0*(1-t)+s1*t) for t in np.linspace(0,1,n)]
    for h_ in(0.42,0.78): fp([pts[0][0]-(0,pts[0][1]*U*(h_+0.05)),pts[-1][0]-(0,pts[-1][1]*U*(h_+0.05)),pts[-1][0]-(0,pts[-1][1]*U*(h_-0.09)),pts[0][0]-(0,pts[0][1]*U*(h_-0.09))],INK); fp([pts[0][0]-(0,pts[0][1]*U*(h_+0.025)),pts[-1][0]-(0,pts[-1][1]*U*(h_+0.025)),pts[-1][0]-(0,pts[-1][1]*U*(h_-0.06)),pts[0][0]-(0,pts[0][1]*U*(h_-0.06))],c[0])
    for p,s in pts: w=s*U*0.10; h_=s*U; l=rs.normal()*0.05*h_; quad([p+(-w,0),p+(-w+l,-h_*0.92),p+(l,-h_*1.04),p+(w+l,-h_*0.92),p+(w,0)],c[0],2.4); fp([p+(w*0.2,0),p+(w*0.2+l,-h_*0.96),p+(w+l,-h_*0.92),p+(w,0)],c[1])
if PLACE=='grass':
    ground((74,104,140),(62,92,130)); on=path(lambda k:0.60-0.10*k+0.055*math.sin(k*5.2+0.4),0.012,0.330,(150,140,170),(78,82,122)); t9=np.clip((v-G0)/(1-G0),0,1); pebbles(on,150,(186,176,200),(112,104,144))
    turf(G0+0.012,G0+0.21,9,0.040,GRASS,on,150)
    fence(0.02,G0+0.115,0.40,G0+0.035,9,64,26); fence(0.80,G0+0.040,1.02,G0+0.085,6,30,54)
    c=P_(0.155,G0+0.165); f=lambda a,b:c+np.array((a,b))*U*1.05; quad([f(-6,0),f(-5,-196),f(5,-196),f(6,0)],(132,102,110),2.6); quad([f(-76,-150),f(-74,-162),f(74,-150),f(74,-138)],(132,102,110),2.6); quad([f(-58,-168),f(-24,-176),f(24,-172),f(62,-158),f(48,-128),f(30,-132),f(38,-62),f(-36,-62),f(-28,-134),f(-50,-134)],(112,72,96),2.8); fp([f(4,-172),f(24,-172),f(62,-158),f(48,-128),f(30,-132),f(38,-62),f(6,-62)],(82,52,80)); [stroke([f(a,-66),f(a+rs.normal()*3,-44)],5*U,(222,186,112)) for a in range(-32,38,8)]; [stroke([f(k*62,-152),f(k*(80+abs(j)*2),-150+j*9)],4*U,(222,186,112)) for k in(-1,1) for j in(-1,0,1)]; disc(f(0,-206),32*U,INK); disc(f(0,-206),28*U,(226,206,170)); disc(f(-10,-210),4.4*U,INK); disc(f(11,-210),4.4*U,INK); stroke([f(-13,-194),f(0,-190),f(13,-195)],4*U,INK); quad([f(-48,-224),f(48,-228),f(26,-240),f(20,-270),f(-18,-268),f(-24,-238)],(96,78,120),2.6) # somebody to talk to
    turf(G0+0.17,0.90,9,0.105,GRASS,lambda x,y:on(x,y) or (0.02<x<0.30 and y<G0+0.19),84); turf(0.93,1.06,3,0.150,((30,52,92),(24,42,80),(36,60,100)),lambda x,y:0.24<x<0.80,46)
    for _ in range(64): # the only flowers that open at night
        x,y=rs.uniform(0,1),rs.uniform(G0+0.06,0.95)
        if not on(x,y): z=(y-G0)/(1-G0); r=(2.4+5.4*z)*U; c=P_(x,y-0.05*z); [disc(c+np.array((math.cos(a),math.sin(a)))*r*0.9,r*0.62,(238,228,255)) for a in np.arange(5)*1.2566]; disc(c,r*0.5,(255,214,120))
if PLACE=='tilling':
    ground((132,128,166),(116,112,152)); 
    for i in range(15): # cobbles
        y0=G0+0.008+(1-G0)*(i/15)**1.55; y1=G0+0.008+(1-G0)*((i+1)/15)**1.55; n=int(34-20*(i/15)); z=(y0-G0)/(1-G0)
        for j in range(-1,n+1): x=(j+(i%2)*0.5)/n; w_=0.46/n*W; h_=(y1-y0)*0.42*H; k=rs.uniform(0.95,1.05); c=P_(x+rs.normal()*0.002,(y0+y1)/2); a_=w_*rs.uniform(0.86,0.97); b_=h_*rs.uniform(0.84,0.96); rr=lambda a,b:np.c_[np.sign(np.cos(q0))*np.abs(np.cos(q0))**0.55*a,np.sign(np.sin(q0))*np.abs(np.sin(q0))**0.55*b]; fp(c+rr(a_*1.03,b_*1.05)+(0,b_*0.10),(96,92,134)); fp(c+rr(a_,b_),tuple(np.clip(np.array((132,127,166))*k*(0.94+0.08*z),0,255))); fp(c+rr(a_*0.80,b_*0.34)-(0,b_*0.44),tuple(np.clip(np.array((144,139,178))*k*(0.94+0.08*z),0,255)))
    WALL=(((206,190,204),(158,142,176),(232,222,232)),((178,168,206),(132,122,170),(212,204,234)),((214,184,176),(164,134,150),(238,216,208)))
    def house(x,y,w,h,k,i,roof=(92,66,108)): # x: the middle of its front. k: which way it leans
        c=P_(x,y); w*=U; h*=U; f=lambda a,b:c+np.array((a*w+k*b*w*0.05,-b*h)); W1,W2,W3=WALL[i%3]
        quad([f(-0.5,0),f(-0.5,0.98),f(0.5,0.98),f(0.5,0)],W1,3); fp([f(0.22,0),f(0.22,0.98),f(0.5,0.98),f(0.5,0)],W2); BM=(104,74,96); [quad([f(a-0.018,0),f(a-0.018,0.98),f(a+0.018,0.98),f(a+0.018,0)],BM,1.6) for a in(-0.482,0.0,0.482)]; [quad([f(-0.5,b-0.018),f(-0.5,b+0.018),f(0.5,b+0.018),f(0.5,b-0.018)],BM,1.6) for b in(0.50,0.97)]; stroke([f(-0.46,0.54),f(-0.22,0.92)],0.035*w,BM); stroke([f(0.46,0.54),f(0.24,0.92)],0.035*w,BM)
        quad([f(-0.62,0.94),f(-0.30,1.50),f(0.10,1.56),f(0.62,0.94)],roof,3.2); fp([f(0.10,0.95),f(0.10,1.55),f(0.60,0.95)],tuple(np.array(roof)*0.72)); [stroke([f(-0.56+0.09*j,0.99+0.16*j),f(-0.1,0.97+0.17*j),f(0.54-0.13*j,0.99+0.16*j)],2.4*U,tuple(np.array(roof)*0.62)) for j in(0,1,2)]; quad([f(0.22,1.24),f(0.22,1.70),f(0.36,1.70),f(0.36,1.10)],(120,92,122),2.8)
        for a,b in((-0.25,0.72),(0.25,0.72),(-0.25,0.24)): # every shutter is closed, and there is somebody behind every one of them
            quad([f(a-0.125,b-0.135),f(a-0.125,b+0.135),f(a+0.125,b+0.135),f(a+0.125,b-0.135)],(70,96,142),2.4); fp([f(a-0.008,b-0.13),f(a-0.008,b+0.13),f(a+0.008,b+0.13),f(a+0.008,b-0.13)],(255,222,140) if (i+int(a*4))%2 else INK); [stroke([f(a+s_*0.06-0.045,b+d),f(a+s_*0.06+0.045,b+d)],2.4*U,(46,66,110)) for s_ in(-1,1) for d in(-0.09,-0.045,0,0.045,0.09)]
        quad([f(0.12,0.0),f(0.12,0.36),f(0.25,0.41),f(0.38,0.36),f(0.38,0.0)],(116,78,88),2.6); fp([f(0.25,0.01),f(0.25,0.40),f(0.37,0.355),f(0.37,0.01)],(88,58,78)); disc(f(0.155,0.18),0.016*w,(240,200,110)); return f
    for a in((0.40,G0+0.012,96,92,1,0),(0.62,G0+0.012,100,100,-1,1),(0.30,G0+0.030,150,150,1,2,(74,74,128)),(0.73,G0+0.030,150,140,-1,0,(74,74,128))): house(*a)
    lamp_post(0.455,G0+0.055,0.62); lamp_post(0.575,G0+0.055,0.62)
    f=house(0.135,G0+0.090,268,262,1,1); poster(f(0.25,0.60)*(0.5,0.5)+f(-0.02,0.44)*(0.5,0.5),20*U,28*U,0.06); g_=house(0.875,G0+0.095,272,270,-1,2); poster(g_(-0.02,0.30),21*U,29*U,-0.08); poster(f(0.02,0.20),17*U,24*U,-0.05)
    c=P_(0.505,G0+0.095); h_=lambda a,b:c+np.array((a,b))*U*0.86; disc(h_(0,4),62*U,INK,20*U); disc(h_(0,2),58*U,(120,126,176),17*U); quad([h_(-13,0),h_(-11,-96),h_(11,-96),h_(13,0)],(84,104,160),2.8); fp([h_(3,0),h_(3,-96),h_(11,-96),h_(13,0)],(58,74,128)); quad([h_(-16,-94),h_(0,-116),h_(16,-94)],(84,104,160),2.8); quad([h_(10,-74),h_(34,-70),h_(34,-56),h_(26,-56),h_(26,-62),h_(10,-64)],(84,104,160),2.6); stroke([h_(-10,-84),h_(-40,-92),h_(-52,-54)],9*U,INK); stroke([h_(-10,-84),h_(-40,-92),h_(-52,-54)],5*U,(150,170,214)) # the pump
    a,b=f(0.52,0.80),g_(-0.52,0.84); L=bez(a,(a+b)/2+(0,64*U),b,n=30); stroke(L,3*U,INK)
    for i,(k,col) in enumerate(((6,(232,226,244)),(10,(196,120,132)),(14,(232,226,244)),(18,(126,152,206)),(22,(236,206,150)))): p=L[k]; w_=(22,16,26,15,20)[i]*U; h9=(44,34,50,30,40)[i]*U; quad([p+(-w_,0),p+(w_,2*U),p+(w_*0.9+4*U,h9),p+(-w_*0.9+4*U,h9)],col,2.2); [disc(p+(s_*w_*0.8,0),2.6*U,(150,110,90)) for s_ in(-1,1)]
    p0=P_(0.030,0.845); quad([p0+np.array(q)*U for q in((-60,40),(-60,-250),(-34,-262),(-34,40))],(104,74,96),3); quad([p0+np.array(q)*U for q in((-90,-150),(-90,-262),(84,-274),(88,-160))],(150,116,124),3); poster(p0+np.array((-2,-214))*U,34*U,46*U,-0.05); poster(p0+np.array((62,-216))*U,17*U,30*U,0.10) # the notice board is full
if PLACE=='bridge':
    ground((74,96,140),(62,84,128)); wat=(v>G0+0.035); q9=np.clip((v-G0)/(1-G0),0,1); m=np.clip((v-(G0+0.030+0.004*np.sin(u*20)))*H/2,0,1)[...,None]; wv=0.5+0.5*np.sin((v-G0)*150/(0.35+q9)+3*np.sin(u*9+v*30)); riv=mix((40,54,112),(76,96,166),np.clip(wv*0.6+0.4*(1-q9),0,1)); im=np.ascontiguousarray((im*(1-m)+riv*m).astype(np.float32))
    for _ in range(90): y=rs.uniform(G0+0.045,0.99); z=(y-G0)/(1-G0); x=rs.uniform(0,1); l=rs.uniform(16,60)*U*(0.3+z); c=P_(x,y); stroke([c-(l,0),c+(0,-2*U*z),c+(l,0)],(1.6+3*z)*U,(150,172,232) if rs.random()<0.6 else (255,236,180))
    turf(G0+0.012,G0+0.036,3,0.030,GRASS,lambda x,y:0.42<x<0.60,150)
    RX=lambda y,k:0.52-0.02*((y-G0)/(1-G0))+k*(0.045+0.335*((y-G0)/(1-G0))**1.06); ys=np.linspace(G0+0.004,1.30,50); E=lambda k:np.array([P_(RX(y,k),y) for y in ys]); L_,R_=E(-1),E(1)
    for sx,e in((-1,L_),(1,R_)): # the side of the bridge, down to the water
        w_=(6+134*np.linspace(0,1,50)**1.1)*U; d=np.c_[sx*w_*0.55,w_*1.6]; fp(np.r_[e,(e+d)[::-1]],INK); fp(np.r_[e+(0,2*U),(e+d*0.94)[::-1]],(72,74,122))
    fp(np.r_[L_-(6*U,0),(R_+(6*U,0))[::-1]],INK); fp(np.r_[L_,R_[::-1]],(158,150,182))
    for i in range(17): # flagstones
        y0=G0+0.006+(1-G0)*(i/17)**1.6; y1=G0+0.006+(1-G0)*((i+1)/17)**1.6; n=5+(i%2); z=i/17
        for j in range(n):
            a=-1+2*(j+(0.0 if i%2 else 0.0))/n; b=a+2/n; g_=0.02; P=[P_(RX(y0+(y1-y0)*0.06,a+g_),y0+(y1-y0)*0.06),P_(RX(y0+(y1-y0)*0.06,b-g_),y0+(y1-y0)*0.06),P_(RX(y1-(y1-y0)*0.05,b-g_),y1-(y1-y0)*0.05),P_(RX(y1-(y1-y0)*0.05,a+g_),y1-(y1-y0)*0.05)]; k=rs.uniform(0.90,1.09); fp(P,(104,98,138)); fp([p+(0,-1.6*U) for p in P[:2]]+[p+(0,-(2+4*z)*U) for p in P[2:]],tuple(np.clip(np.array((176,168,198))*k,0,255)))
    for sx,e in((-1,L_),(1,R_)): # low walls, about the height for sitting on
        hgt=(9+172*np.linspace(0,1,50)**1.08)*U; tk=(4+64*np.linspace(0,1,50)**1.08)*U; t_=e-np.c_[0*hgt,hgt]; o=np.c_[sx*tk,0*tk]; fp(np.r_[e-(sx*3*U,0),(t_-(sx*3*U,4*U))[::-1]],INK); fp(np.r_[e,t_[::-1]],(126,120,162) if sx<0 else (104,98,146)); fp(np.r_[t_-(sx*3*U,5*U),(t_+o+(sx*4*U,-4*U))[::-1]],INK); fp(np.r_[t_,(t_+o)[::-1]],(206,200,224))
        for i in range(3,49,3): stroke([e[i],t_[i]],(1.6+2.4*i/50)*U,(78,74,118)); stroke([t_[i],(t_+o)[i]],(1.6+2.4*i/50)*U,(150,144,184))
        for a_ in(0.36,0.70): stroke((e*(1-a_)+t_*a_)[2:],3*U,(86,82,126))
    lamp_post(RX(G0+0.10,-1.26),G0+0.100,0.86); lamp_post(RX(G0+0.10,1.26),G0+0.100,0.86)
    c=P_(0.845,G0+0.080); f=lambda a,b:c+np.array((a,b))*U*1.06; quad([f(-66,6),f(-66,-126),f(66,-126),f(66,6)],(178,150,160),3.2); fp([f(20,6),f(20,-126),f(66,-126),f(66,6)],(136,110,136)); quad([f(-84,-120),f(-6,-190),f(84,-120)],(86,72,128),3.2); fp([f(0,-122),f(-4,-186),f(80,-122)],(62,52,102)); quad([f(-46,-94),f(-46,-44),f(8,-44),f(8,-94)],(54,60,112),3); quad([f(-54,-44),f(-54,-34),f(16,-34),f(16,-44)],(132,102,110),2.6); poster(f(42,-66),16*U,23*U,0.05); quad([f(-58,-34),f(-58,-22),f(-6,-22),f(-6,-34)],(120,92,104),2.2) # the toll house. There is nobody in it
    a,b=f(-76,-60),f(-76,-60)+np.array((-300,-206))*U; 
    for i in range(9): p,q=up(a,b,i/9),up(a,b,(i+1)/9); d=np.array((0.56,-0.82))*7*U; quad([p-d,p+d,q+d,q-d],(236,228,236) if i%2 else (206,70,78),2.4) # the pole is up
    disc(a,14*U,INK); disc(a,10*U,(240,196,96))
if PLACE!='bridge': im=np.ascontiguousarray(im)
vg=1-0.34*np.clip(np.hypot((u-0.5)/0.74,(v-0.54)/0.72)-0.46,0,1); im=im*vg[...,None]*np.array((0.92,0.93,1.0),np.float32); a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); print(PLACE,'lamp',TW[:2])
