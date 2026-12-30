# The Flats by night. flatland.py pond out.png grass|tilling|bridge|under|roofs|laundry|cells [seed]   (the first word only sets the size of the picture)
# grass: a path through grass taller than a fox. tilling: eleven houses, every shutter closed, a poster on every wall. bridge: where the toll is, and nobody to pay it to.
# under: Underlamp, at the foot of the tower. Every window is painted shut, and a nicer window has been painted on top. roofs: the same, from above, where the washing is. laundry: nine hundred and twelve sheets a week, and the hoist that takes them up. cells: forty doors, and every one of them with a very good lock.
# The light at the top of the tower is not painted: js/scene.js turns it (beam). lamp() says where it is.
import os, sys
PLACE=[a for a in sys.argv if a in('grass','tilling','bridge','under','roofs','laundry','cells')][0]; sys.argv=[a for a in sys.argv if a!=PLACE]
here=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(here,'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0])
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0={'grass':0.440,'tilling':0.455,'bridge':0.430,'under':0.475,'roofs':0.365,'laundry':0.475,'cells':0.470}[PLACE]; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t; q0=np.linspace(0,6.28,40)
def quad(P,c,w=3.0): P=np.array(P,float); C=P.mean(0); d=P-C; fp(C+d*(1+2.0*w*U/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1)),INK); fp(P,c)
def disc(c,r,col,ry=None): fp(c+np.c_[np.cos(q0)*r,np.sin(q0)*(ry or r)],col)
im=np.ascontiguousarray(mix((14,18,56),(112,122,196),np.clip(sm(0,G0,v)**1.25*0.95+0.22*np.exp(-((u-0.5)/0.34)**2-((v-G0)/0.13)**2),0,1)).astype(np.float32))
for _ in range(210): x_,y_=rs.uniform(0,1),rs.uniform(0,0.34); disc(P_(x_,y_),rs.uniform(0.7,2.5)*U,(214,222,255))
def cloud(x,y,s,c,hi):
    for dx,dy,r in((-1.5,0.1,0.55),(-0.7,-0.15,0.8),(0.2,-0.28,1.0),(1.1,-0.05,0.75),(1.9,0.12,0.5)): disc(P_(x,y)+np.array((dx,dy))*s*U,r*s*U,c,r*s*U*0.55)
    for dx,dy,r in((-0.75,-0.28,0.62),(0.12,-0.46,0.78),(1.05,-0.18,0.55)): disc(P_(x,y)+np.array((dx,dy))*s*U,r*s*U,hi,r*s*U*0.42)
cloud(0.14,0.13,64,(44,54,112),(64,78,146)); cloud(0.90,0.20,56,(46,56,116),(66,80,150)); cloud(0.55,0.065,42,(38,48,104),(56,70,138))
TW={'grass':(0.715,0.225,1.0),'tilling':(0.505,0.175,1.05),'bridge':(0.235,0.150,1.45),'under':(0.500,0.170,2.45),'roofs':(0.790,0.135,1.75),'laundry':(0.5,0.2,1),'cells':(0.5,0.2,1)}[PLACE]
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
def cobbles():
    for i in range(15): # cobbles
        y0=G0+0.008+(1-G0)*(i/15)**1.55; y1=G0+0.008+(1-G0)*((i+1)/15)**1.55; n=int(34-20*(i/15)); z=(y0-G0)/(1-G0)
        for j in range(-1,n+1): x=(j+(i%2)*0.5)/n; w_=0.46/n*W; h_=(y1-y0)*0.42*H; k=rs.uniform(0.95,1.05); c=P_(x+rs.normal()*0.002,(y0+y1)/2); a_=w_*rs.uniform(0.86,0.97); b_=h_*rs.uniform(0.84,0.96); rr=lambda a,b:np.c_[np.sign(np.cos(q0))*np.abs(np.cos(q0))**0.55*a,np.sign(np.sin(q0))*np.abs(np.sin(q0))**0.55*b]; fp(c+rr(a_*1.03,b_*1.05)+(0,b_*0.10),(96,92,134)); fp(c+rr(a_,b_),tuple(np.clip(np.array((132,127,166))*k*(0.94+0.08*z),0,255))); fp(c+rr(a_*0.80,b_*0.34)-(0,b_*0.44),tuple(np.clip(np.array((144,139,178))*k*(0.94+0.08*z),0,255)))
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
    cobbles()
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
def sheet(a,b,h,c=(236,238,250),d=(176,186,222),wind=0.0): # hung up by two corners
    a=np.array(a,float); b=np.array(b,float); n=7; t=np.linspace(0,1,n); T_=a+(b-a)*t[:,None]+np.c_[0*t,np.sin(t*3.14)*h*0.05]; B=T_+np.c_[wind*h*(0.5+0.5*np.sin(t*5)),h*(1+0.05*np.sin(t*9+a[0]))]; quad(np.r_[T_,B[::-1]],c,2.6)
    for q in(0.22,0.5,0.76): m=a+(b-a)*q; fp([m+(-0.012*h,h*0.10),m+(0.035*h+wind*h*0.5,h*0.97),m+(0.085*h+wind*h*0.5,h*0.96),m+(0.02*h,h*0.10)],d)
    [quad([p+(-3*U,-7*U),p+(3*U,-7*U),p+(3*U,8*U),p+(-3*U,8*U)],(196,150,104),1.6) for p in(a,b)]
def basket(x,y,s,full=True):
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a,b))*s
    if full: [disc(f(a,b),r*s*1.06,INK,r*s*0.72) or disc(f(a,b),r*s,col,r*s*0.66) for a,b,r,col in((-22,-58,24,(214,220,244)),(20,-60,26,(236,238,250)),(-2,-72,25,(246,247,253)))]
    quad([f(-52,-54),f(52,-54),f(42,0),f(-42,0)],(190,136,92),3); fp([f(16,-54),f(52,-54),f(42,0),f(12,0)],(146,98,76)); [stroke([f(-50+i*2,-42+i*14),f(50-i*2,-42+i*14)],2.6*s,(112,72,64)) for i in(0,1,2)]; [stroke([f(a,-54),f(a*0.82,0)],2.2*s,(112,72,64)) for a in(-34,-17,0,17,34)]; quad([f(-57,-62),f(57,-62),f(57,-50),f(-57,-50)],(214,160,110),2.6)
def tall(x,y,w,h,i,k=0,roof=(92,66,108),door=1): # x: the middle of its front. Every storey sticks out a little further than the one below, to get a better look
    WL=(((198,184,208),(152,138,178)),((160,170,208),(116,126,172)),((214,186,184),(164,136,158)),((186,176,214),(140,130,180)))[i%4]; SH=((78,132,164),(196,104,112),(104,150,120),(210,152,86),(128,104,168))
    c=P_(x,y); w*=U; h*=U; f=lambda a,b:c+np.array((a*w*(1+0.10*math.floor(min(b,0.99)*3))+k*b*w*0.06,-b*h))
    for n in(0,1,2):
        z=1+0.10*n; g_=lambda a,b,n=n,z=z:c+np.array((a*w*z+k*(n+b)/3*w*0.06,-(n+b)/3*h)); quad([g_(-0.5,0),g_(-0.5,1),g_(0.5,1),g_(0.5,0)],WL[0],3); fp([g_(0.24,0),g_(0.24,1),g_(0.5,1),g_(0.5,0)],WL[1]); quad([g_(-0.53,-0.05),g_(-0.53,0.06),g_(0.53,0.06),g_(0.53,-0.05)],(98,70,98),2)
        for a in((-0.25,0.25) if n or not door else (-0.25,)):
            col=SH[(i*2+n+int(a>0))%5]; dk=tuple(np.array(col)*0.66); b0,b1=0.24,0.84; quad([g_(a-0.17,b0),g_(a-0.17,b1),g_(a+0.17,b1),g_(a+0.17,b0)],col,2.6); fp([g_(a-0.006,b0),g_(a-0.006,b1),g_(a+0.006,b1),g_(a+0.006,b0)],INK); m=g_(a,0.55); r=0.085*w
            j_=(i+n*2+int(a>0))%4 # what has been painted on them, to be cheerful
            if j_==0: [disc(m+np.array((q*0.085*w,(-0.05+0.07*(q>0))*h/3))+np.array((math.cos(t),math.sin(t)))*r*0.52,r*0.36,((250,222,236),(255,224,140))[q>0]) for q in(-1,1) for t in np.arange(5)*1.2566]; [disc(m+np.array((q*0.085*w,(-0.05+0.07*(q>0))*h/3)),r*0.30,(255,176,84)) for q in(-1,1)]
            elif j_==1: disc(m,r*0.95,(255,216,110)); [disc(m+np.array((q*r*0.34,-r*0.14)),r*0.10,INK) for q in(-1,1)]; stroke([m+np.array((-r*0.42,r*0.22)),m+np.array((0,r*0.48)),m+np.array((r*0.42,r*0.22))],r*0.14,INK)
            elif j_==2: quad([m+np.array(q)*r for q in((-1.15,-1.2),(1.15,-1.2),(1.15,1.2),(-1.15,1.2))],(170,220,246),1.6); fp([m+np.array(q)*r for q in((-1.15,0.35),(1.15,0.1),(1.15,1.2),(-1.15,1.2))],(140,196,130)); stroke([m+(0,-1.2*r),m+(0,1.2*r)],r*0.16,(246,240,226)); stroke([m+(-1.15*r,0),m+(1.15*r,0)],r*0.16,(246,240,226))
            else: [stroke([g_(a-0.13,b0+0.09+0.10*q),g_(a+0.13,b0+0.09+0.10*q)],2.2*U,dk) for q in range(6)]
            quad([g_(a-0.19,b0-0.07),g_(a-0.19,b0),g_(a+0.19,b0),g_(a+0.19,b0-0.07)],(98,70,98),1.8)
            if j_==3: fp([g_(a-0.012,b0+0.02),g_(a-0.012,b0+0.30),g_(a+0.012,b0+0.30),g_(a+0.012,b0+0.02)],(255,222,140)) # somebody is up
        if n==0 and door: quad([g_(0.10,0),g_(0.10,0.72),g_(0.24,0.82),g_(0.38,0.72),g_(0.38,0)],(106,70,86),2.6); fp([g_(0.24,0.02),g_(0.24,0.80),g_(0.37,0.70),g_(0.37,0.02)],(80,52,76)); disc(g_(0.145,0.36),0.018*w,(240,200,110)); fp([g_(0.11,0.0),g_(0.11,0.03),g_(0.37,0.03),g_(0.37,0.0)],(255,214,130))
    z=1.2; t=c+np.array((k*w*0.06,-h)); quad([t+np.array(q)*w for q in((-0.70,0.02),(-0.34,-0.62),(0.12,-0.70),(0.70,0.02))],roof,3.2); fp([t+np.array(q)*w for q in((0.12,0.0),(0.12,-0.69),(0.68,0.0))],tuple(np.array(roof)*0.72)); [stroke([t+np.array(q)*w for q in((-0.62+0.10*j,-0.06-0.17*j),(-0.1,-0.03-0.18*j),(0.60-0.15*j,-0.06-0.17*j))],2.4*U,tuple(np.array(roof)*0.62)) for j in(0,1,2)]; quad([t+np.array(q)*w for q in((0.24,-0.36),(0.24,-0.86),(0.40,-0.86),(0.40,-0.22))],(120,92,122),2.8)
if PLACE=='under':
    ground((132,128,166),(116,112,152)); cobbles()
    for a in((0.408,G0+0.014,74,196,1),(0.592,G0+0.014,74,204,2)): tall(*a)
    for a in((0.300,G0+0.036,116,286,3,1,(74,74,128)),(0.705,G0+0.036,116,276,0,-1,(74,74,128))): tall(*a)
    lamp_post(0.425,G0+0.060,0.66); lamp_post(0.590,G0+0.060,0.66)
    tall(0.105,G0+0.100,196,452,1,1); tall(0.905,G0+0.105,200,470,2,-1)
    c=P_(0.262,G0-0.115); quad([c+np.array(q)*U for q in((-52,-40),(-52,-34),(6,-34),(6,-40))],(74,62,92),2); [stroke([c+np.array((a,-34))*U,c+np.array((a,-18))*U],3*U,INK) for a in(-38,-6)]; e=c+np.array((-22,2))*U; disc(e,34*U,INK,23*U); disc(e,30*U,(246,238,214),19*U); disc(e,14*U,INK); disc(e,11*U,(96,150,206)); disc(e,5.4*U,INK); disc(e+np.array((-4,-4))*U,3*U,(255,255,255)) # HE IS ONLY LOOKING
    hz=(0.40*(1-sm(G0+0.02,G0+0.13,v))*sm(0.02,0.30,v))[...,None]; im=np.ascontiguousarray((im*(1-hz)+np.array((66,72,146),np.float32)*hz).astype(np.float32)) # a bit of night in front of the houses, so that whoever stands there can be seen
    basket(0.235,G0+0.128,0.62); basket(0.785,G0+0.155,0.80); basket(0.865,G0+0.170,0.66)
if PLACE=='roofs':
    ground((70,72,128),(58,60,114)); RF=((78,62,112),(66,66,122),(94,68,106),(60,72,124),(84,74,130))
    for r in range(6): # everybody's roof but theirs
        y=G0+0.006+0.125*(r/5.0)**1.15; w=(44+20*r)*U; n=int(W/(w*1.7))+2
        for i in range(n):
            x=((i+0.5*(r%2)+rs.uniform(-0.12,0.12))*w*1.72)/W; c=P_(x,y+rs.uniform(-0.004,0.006)); hh=w*rs.uniform(0.74,1.02); q=RF[rs.integers(5)]; q=np.array(q)*(0.80+0.05*r); f=lambda a,b:c+np.array((a*w,-b*hh))
            if rs.random()<0.75: quad([f(0.30,0.5),f(0.30,1.32),f(0.52,1.32),f(0.52,0.3)],tuple(q*1.12),2.4); quad([f(0.26,1.30),f(0.26,1.40),f(0.56,1.40),f(0.56,1.30)],tuple(q*1.3),2)
            quad([f(-0.95,-0.7),f(-0.95,0.0),f(-0.42,0.96),f(0.34,1.0),f(0.95,0.0),f(0.95,-0.7)],tuple(q),2.8); fp([f(0.34,0.98),f(0.93,0.0),f(0.93,-0.7),f(0.34,-0.7)],tuple(q*0.76)); [stroke([f(-0.86+0.17*j,0.12+0.27*j),f(0.30,0.12+0.27*j)],2*U,tuple(q*0.68)) for j in(0,1,2)]
            if rs.random()<0.45: quad([f(-0.38,0.18),f(-0.38,0.56),f(-0.20,0.70),f(-0.02,0.56),f(-0.02,0.18)],tuple(q*1.25),2); fp([f(-0.215,0.22),f(-0.215,0.60),f(-0.185,0.60),f(-0.185,0.22)],(255,218,130))
    y0=0.505; fp([P_(-0.02,y0-0.022),P_(1.02,y0-0.022),P_(1.02,1.02),P_(-0.02,1.02)],(112,108,156)) # a flat roof, for the washing
    for i in range(13):
        a=y0+(1-y0)*(i/13)**1.55; b=y0+(1-y0)*((i+1)/13)**1.55; 
        for j in range(-6,12):
            X=lambda k,yy:0.5+(k-3+0.5*(i%2)-0.5)*(0.085+0.235*(yy-y0)/(1-y0)); k_=rs.uniform(0.93,1.07); g_=0.018; P=[P_(X(j+g_,a),a+(b-a)*0.04),P_(X(j+1-g_,a),a+(b-a)*0.04),P_(X(j+1-g_,b),b-(b-a)*0.05),P_(X(j+g_,b),b-(b-a)*0.05)]; fp(P,(76,74,122)); fp([P[0]-(0,1.4*U),P[1]-(0,1.4*U),P[2]-(0,(2+4*i/13)*U),P[3]-(0,(2+4*i/13)*U)],tuple(np.clip(np.array((132,128,178))*k_,0,255)))
    quad([P_(-0.02,y0-0.052),P_(1.02,y0-0.052),P_(1.02,y0+0.004),P_(-0.02,y0+0.004)],(104,98,148),3); quad([P_(-0.02,y0-0.064),P_(1.02,y0-0.064),P_(1.02,y0-0.044),P_(-0.02,y0-0.044)],(164,156,196),3); [stroke([P_(x,y0-0.043),P_(x,y0+0.002)],2.4*U,(74,70,116)) for x in np.linspace(0.03,0.97,15)] # low enough to look over
    def stack(x,y,w,h):
        c=P_(x,y); f=lambda a,b:c+np.array((a*w,-b*h))*U; quad([f(-0.5,0),f(-0.5,1),f(0.5,1),f(0.5,0)],(134,98,130),3.2); fp([f(0.16,0.0),f(0.16,1),f(0.5,1),f(0.5,0)],(98,70,112)); [stroke([f(-0.48,b),f(0.48,b)],2.2*U,(94,68,106)) for b in np.arange(0.08,1,0.09)]; [stroke([f(a+0.12*(i%2),0.08+0.09*i),f(a+0.12*(i%2),0.17+0.09*i)],2.2*U,(94,68,106)) for i in range(10) for a in(-0.3,-0.02,0.26)]; quad([f(-0.6,0.97),f(-0.6,1.06),f(0.6,1.06),f(0.6,0.97)],(168,128,150),3); [quad([f(a-0.12,1.05),f(a-0.09,1.26),f(a+0.09,1.26),f(a+0.12,1.05)],(198,120,98),2.6) for a in(-0.3,0.02,0.33)]
    stack(0.085,0.610,150,330); stack(0.935,0.600,140,280)
    L=bez(P_(0.150,0.372),P_(0.36,0.430),P_(0.560,0.366),n=30); stroke(L,3*U,INK); M=P_(0.565,0.520); quad([M+np.array(q)*U for q in((-6,0),(-5,-236),(5,-236),(6,0))],(150,112,110),2.6)
    for k,w_,h9,col,d9 in((3,26,74,(236,238,250),(176,186,222)),(9,34,88,(244,246,254),(184,192,226)),(16,20,60,(214,132,142),(168,92,116)),(21,28,80,(236,238,250),(176,186,222))): p=L[k]; q=L[min(29,k+max(2,int(w_/7)))]; sheet(p+(0,2*U),q+(0,2*U),h9*U,col,d9,0.10)
    basket(0.225,0.640,0.92); basket(0.815,0.655,0.72,False)
if PLACE=='laundry':
    F0=G0; im[:]=np.array((92,86,128),np.float32); t9=np.clip(v/F0,0,1)[...,None]; im=np.ascontiguousarray((np.array((70,60,104),np.float32)*(1-t9)+np.array((132,116,150),np.float32)*t9).astype(np.float32)); XL,XR,YT=0.13,0.87,0.075
    VP=0.335; side=lambda s_,a,b:P_(0.5+s_*0.37*(1+a*1.24),VP+(b-VP)*(1+a*1.24)) # a: how far along the wall towards you. b: how high up, at the back
    for s_ in(-1,1): fp([side(s_,0,YT-0.2),side(s_,1.2,YT-0.2),side(s_,1.2,F0),side(s_,0,F0)],(104,92,132) if s_<0 else (92,80,124))
    for r in range(17): # bricks on the wall, and tiles where it gets wet
        y=YT-0.08+r*0.0335
        if y<F0-0.17: [stroke([P_(XL,y),P_(XR,y)],1.8*U,(98,84,122))]+[stroke([P_(x+(r%2)*0.022,y),P_(x+(r%2)*0.022,y+0.0335)],1.8*U,(98,84,122)) for x in np.arange(XL,XR-0.02,0.044)]
    wt=F0-0.165; fp([P_(XL,wt),P_(XR,wt),P_(XR,F0),P_(XL,F0)],(120,170,184)); [stroke([P_(XL,y),P_(XR,y)],1.8*U,(88,136,158)) for y in np.arange(wt,F0,0.0275)]; [stroke([P_(x,wt),P_(x,F0)],1.8*U,(88,136,158)) for x in np.arange(XL,XR,0.033)]; quad([P_(XL,wt-0.012),P_(XR,wt-0.012),P_(XR,wt),P_(XL,wt)],(238,226,206),2.4)
    for s_ in(-1,1): fp([side(s_,0,wt),side(s_,1.2,wt),side(s_,1.2,F0),side(s_,0,F0)],(98,146,166) if s_<0 else (84,128,152)); [stroke([side(s_,0,y),side(s_,1.2,y)],2*U,(70,112,138)) for y in np.arange(wt,F0,0.0275)]; [stroke([side(s_,a,wt),side(s_,a,F0)],2*U,(70,112,138)) for a in np.linspace(0,1.1,15)**1.3]; quad([side(s_,0,wt-0.012),side(s_,1.2,wt-0.012),side(s_,1.2,wt),side(s_,0,wt)],(214,200,190),2.4); stroke([side(s_,0,YT-0.3),side(s_,0,F0)],3*U,INK); stroke([side(s_,0,F0),side(s_,1.2,F0)],3.4*U,INK)
    fp([P_(XL,F0),P_(XR,F0),side(1,4,F0),side(-1,4,F0)],(206,200,220)); stroke([P_(XL,F0),P_(XR,F0)],3.4*U,INK) # the floor
    im=np.ascontiguousarray(im.astype(np.float32)); n=9; fx=lambda k,r_:P_(0.5+(k/n-0.5)*0.74*r_,VP+(F0-VP)*r_); AT=[1/(1-i*0.0665) for i in range(13)]
    for i in range(12):
        for k in range(n):
            if (i+k)%2: fp([fx(k,AT[i]),fx(k+1,AT[i]),fx(k+1,AT[i+1]),fx(k,AT[i+1])],tuple(np.array((112,120,166))*(1.02-0.12*i/12)))
        stroke([fx(0,AT[i]),fx(n,AT[i])],(1.4+2*i/12)*U,(150,146,184))
    c=P_(0.5,F0); f=lambda a,b:c+np.array((a,-b))*U; ar=np.array([f(-84,0),f(-84,178)]+[f(84*math.cos(t),178+84*math.sin(t)) for t in np.linspace(3.14,0,16)]+[f(84,178),f(84,0)]); C=ar.mean(0); fp(C+(ar-C)*1.24+(0,10*U),INK); fp(C+(ar-C)*1.21+(0,10*U),(176,160,190)); fp(C+(ar-C)*1.03,INK); fp(ar,(42,34,74)) # the hoist. It goes up to the top of the tower, and nobody looks in it
    [stroke([f(a,0),f(a*0.82,250)],4*U,(74,60,104)) for a in(-50,-16,18,52)]; fp([f(-40,262),f(40,262),f(22,214),f(-22,214)],(255,226,150)); fp([f(-24,214),f(24,214),f(58,8),f(-58,8)],(92,78,110)); stroke([f(-2,262),f(-2,92)],5*U,INK); stroke([f(-2,262),f(-2,92)],2.6*U,(226,190,130)); stroke([f(-46,58),f(-2,96),f(46,58)],4*U,INK); basket(0.5,F0-0.004,1.02); quad([f(-104,4),f(104,4),f(108,-10),f(-108,-10)],(150,134,168),2.6)
    for x,s_,k in((0.245,1.0,0),(0.755,1.0,1)): # the coppers
        c=P_(x,F0+0.030); f=lambda a,b:c+np.array((a,-b))*U*s_; quad([f(-92,0),f(-86,52),f(86,52),f(92,0)],(116,84,110),3.2); fp([f(20,2),f(20,50),f(84,50),f(90,2)],(88,62,96)); quad([f(-34,2),f(-30,34),f(30,34),f(34,2)],INK,1); fp([f(-26,3),f(-23,26),f(23,26),f(26,3)],(255,150,60)); fp([f(-15,3),f(-6,22),f(2,12),f(10,20),f(16,3)],(255,226,130)); quad([f(-98,52),f(-104,150),f(-84,172),f(84,172),f(104,150),f(98,52)],(214,126,82),3.4); fp([f(34,54),f(40,170),f(84,170),f(103,150),f(97,54)],(160,84,70)); fp([f(-88,60),f(-94,150),f(-74,162),f(-68,60)],(248,186,130)); disc(f(0,172),92*U*s_,INK,21*U*s_); disc(f(0,173),86*U*s_,(236,240,252),17*U*s_); [disc(f(a,b),r*U,(252,253,255),r*0.7*U) for a,b,r in((-50,180,26),(-10,188,30),(34,182,27),(62,177,18),(-72,176,15))]; [disc(f(a,110),4.6*U,(120,62,60)) for a in(-80,-40,0,40,80)]
        stroke([f(26 if k else -26,176),f(64 if k else -64,262)],13*U,INK); stroke([f(26 if k else -26,176),f(64 if k else -64,262)],8*U,(190,140,96))
    for x in(0.305,0.695): # round windows, for the light to look in at
        c=P_(x,0.200); disc(c,54*U,INK); disc(c,49*U,(176,160,190)); disc(c,41*U,INK); disc(c,38*U,(62,76,150)); disc(c+(9*U,11*U),26*U,(82,98,178)); stroke([c-(38*U,0),c+(38*U,0)],5*U,(176,160,190)); stroke([c-(0,38*U),c+(0,38*U)],5*U,(176,160,190))
    for s_ in(-1,1): # shelves, and a great many sheets
        for y in(0.215,0.290): 
            a,b=side(s_,0.12,y),side(s_,0.92,y); quad([a,b,b+(0,16*U),a+(0,9*U)],(150,104,100),2.6)
            for j in range(6):
                t0,t1=0.15+j*0.125,0.15+(j+0.84)*0.125; k_=1+t0*1.55
                for q in range(3): e0,e1=side(s_,t0,y),side(s_,t1,y); hh=11*U*k_; col=((240,242,252),(214,222,246),(236,206,214),(208,226,232))[(j*3+q)%4]; quad([e0-(0,hh*q),e1-(0,hh*1.12*q),e1-(0,hh*1.12*(q+0.94)),e0-(0,hh*(q+0.94))],col,1.8)
    for y,x0,x1,z in((0.055,-0.02,1.02,1.0),(0.012,-0.02,1.02,1.45)): # the lines
        L=bez(P_(x0,y),P_(0.5,y+0.030),P_(x1,y),n=60); stroke(L,3*U,INK); k=1 if z<1.2 else 4
        while k<56:
            m=int(rs.choice((5,6,7)) if z<1.2 else rs.choice((7,8))); cen=abs((L[k][0]+L[min(59,k+m)][0])/2/W-0.5)
            if k+m<59 and (cen>0.20 if z>1.2 else cen>0.055): col,d9=(((238,240,251),(180,190,226)),((226,190,202),(182,142,170)),((238,240,251),(180,190,226)),((196,214,236),(146,166,206)))[rs.integers(4)]; sheet(L[k]+(0,2*U),L[k+m]+(0,2*U),(62 if z<1.2 else 96)*U*rs.uniform(0.85,1.15)*(1.0 if cen>0.3 else 0.72),col,d9)
            k+=m+1
    basket(0.075,0.700,1.35); basket(0.945,0.745,1.45); basket(0.905,0.640,1.0,False)
    warm=np.exp(-((u-0.245)/0.22)**2-((v-0.47)/0.16)**2)+np.exp(-((u-0.755)/0.22)**2-((v-0.47)/0.16)**2); im=im*(0.86+0.26*np.clip(warm,0,1))[...,None]+np.array((26,12,-6),np.float32)*np.clip(warm,0,1)[...,None]
if PLACE=='cells':
    VP=0.335; F0=0.452; hw=0.150; side=lambda s_,r,b:P_(0.5+s_*hw*r,VP+(b-VP)*r); YT=0.170; im=np.ascontiguousarray(np.broadcast_to(np.array((40,38,74),np.float32),(H,W,3)).copy()); far=9.0 # r: how near, 1 at the back
    fp([side(-1,1,YT),side(1,1,YT),side(1,far,YT),side(-1,far,YT)],(52,48,90)); fp([side(-1,1,F0),side(1,1,F0),side(1,far,F0),side(-1,far,F0)],(118,112,150)); [fp([side(s_,1,YT),side(s_,far,YT),side(s_,far,F0),side(s_,1,F0)],(96,92,146) if s_<0 else (82,78,130)) for s_ in(-1,1)]; fp([side(-1,1,YT),side(1,1,YT),side(1,1,F0),side(-1,1,F0)],(70,66,116))
    RR=[1/(1-i*0.0605) for i in range(16)]
    for i in range(15): # flagstones, and the beams overhead
        r0,r1=RR[i],RR[i+1]; k=5
        for j in range(k): a,b=-1+2*(j+0.0)/k,-1+2*(j+1)/k; g_=0.02; X=lambda q,r_,y_:P_(0.5+q*hw*r_,VP+(y_-VP)*r_); z=rs.uniform(0.90,1.07); fp([X(a+g_,r0*1.008,F0),X(b-g_,r0*1.008,F0),X(b-g_,r1*0.992,F0),X(a+g_,r1*0.992,F0)],tuple(np.array((140,134,172) if (i+j)%2 else (128,122,162))*z))
        stroke([side(-1,r0,F0),side(1,r0,F0)],(1.4+0.6*i/2)*U,(78,72,116))
        if i%3==1: quad([side(-1,r0,YT),side(1,r0,YT),side(1,r0*1.10,YT),side(-1,r0*1.10,YT)],(94,66,86),2.6); fp([side(-1,r0*1.10,YT),side(1,r0*1.10,YT),side(1,r0*1.10,YT+0.012),side(-1,r0*1.10,YT+0.012)],(66,46,70))
    for s_ in(-1,1): # stones in the wall, low down and high up
        for y in np.linspace(YT,F0,10): stroke([side(s_,1,y),side(s_,far,y)],1.6*U,(70,66,116))
    D9=[(1.12,1.36),(1.52,1.88),(2.14,2.72),(3.14,4.10)]
    for q,(r0,r1) in enumerate(D9):
        for s_ in(-1,1):
            f=lambda a,b,r0=r0,r1=r1,s_=s_:side(s_,1/((1/r0)*(1-a)+(1/r1)*a),F0-(F0-0.232)*b); num=(q*2+(1 if s_<0 else 2)); nine=False
            quad([f(-0.10,0),f(-0.10,1.07),f(1.10,1.07),f(1.10,0)],(150,142,184),3.0+q*0.6); quad([f(0,0),f(0,0.98),f(1,0.98),f(1,0)],(86,104,150) if (q+(s_>0))%2 else (104,88,140),2.6+q*0.6)
            [quad([f(-0.0,b),f(0.0,b+0.055),f(1.0,b+0.055),f(1.0,b)],(58,56,92),1.8+q*0.4) for b in(0.12,0.50,0.86)]; [disc(f(a,b+0.027),(2.2+1.7*q)*U,(196,176,140)) for b in(0.12,0.50,0.86) for a in(0.07,0.36,0.64,0.93)]
            quad([f(0.26,0.62),f(0.26,0.80),f(0.74,0.80),f(0.74,0.62)],(30,26,56),2.2+q*0.5); [stroke([f(a,0.62),f(a,0.80)],(2.6+1.6*q)*U,(150,146,176)) for a in(0.36,0.5,0.64)]; quad([f(0.76,0.30),f(0.76,0.46),f(0.95,0.46),f(0.95,0.30)],(226,176,92),2.0+q*0.5); c=f(0.855,0.40); disc(c,(2.6+2.2*q)*U,INK); fp([c+np.array(p_)*(1+0.85*q)*U for p_ in((-1.6,0),(1.6,0),(2.8,8),(-2.8,8))],INK)
            p=f(0.5,0.92); quad([f(0.36,0.87),f(0.36,0.975),f(0.64,0.975),f(0.64,0.87)],(240,226,190),1.6+q*0.4); h_=np.linalg.norm(f(0.5,0.87)-f(0.5,0.975)); w9=abs(f(0.36,0.9)[0]-f(0.64,0.9)[0]); L=np.zeros((60,44),np.uint8); cv2.putText(L,str(num),(6,46),cv2.FONT_HERSHEY_DUPLEX,1.7,255,4,cv2.LINE_AA); dst=np.float32([f(0.40,0.965),f(0.60,0.965),f(0.60,0.88),f(0.40,0.88)]) if s_>0 else np.float32([f(0.60,0.965),f(0.40,0.965),f(0.40,0.88),f(0.60,0.88)]); M=cv2.getPerspectiveTransform(np.float32([(0,0),(44,0),(44,60),(0,60)]),dst); m=cv2.warpPerspective(L,M,(W,H)).astype(np.float32)[...,None]/255; im[:]=im*(1-m)+np.array(INK,np.float32)*m
    c=P_(0.5,F0); f=lambda a,b:c+np.array((a,-b))*U; quad([f(-66,0),f(-66,190),f(66,190),f(66,0)],(150,142,184),3); quad([f(-54,0),f(-54,178),f(54,178),f(54,0)],(178,96,92),3); [quad([f(-54,b),f(-54,b+13),f(54,b+13),f(54,b)],(92,60,82),2) for b in(24,92,150)]; quad([f(-20,112),f(-20,142),f(20,142),f(20,112)],(255,222,140),2.4); [stroke([f(a,112),f(a,142)],3.4*U,INK) for a in(-7,7)]; quad([f(26,62),f(26,86),f(44,86),f(44,62)],(236,186,92),2); quad([f(-26,158),f(-26,176),f(26,176),f(26,158)],(240,226,190),2); L=np.zeros((60,44),np.uint8); cv2.putText(L,'9',(6,46),cv2.FONT_HERSHEY_DUPLEX,1.7,255,4,cv2.LINE_AA); M=cv2.getPerspectiveTransform(np.float32([(0,0),(44,0),(44,60),(0,60)]),np.float32([f(-8,177),f(8,177),f(8,157),f(-8,157)])); m=cv2.warpPerspective(L,M,(W,H)).astype(np.float32)[...,None]/255; im[:]=im*(1-m)+np.array(INK,np.float32)*m # number nine is at the end, and it is polished
    for r_ in(1.44,2.02,2.92): # lamps along both walls
        for s_ in(-1,1): p=side(s_,r_,0.250); z=r_*U*7.2; g_=np.exp(-(((u*W-p[0]))**2+((v*H-p[1]))**2)/(2*(z*4.4)**2))[...,None]; im=np.ascontiguousarray((im*(1-0.42*g_)+np.array((255,196,110),np.float32)*0.42*g_).astype(np.float32)); quad([p+np.array(q)*z for q in((-0.9,-1.5),(0.9,-1.5),(0.7,1.0),(-0.7,1.0))],(255,214,122),2.4); disc(p+(0,-0.1*z),0.42*z,(255,250,222)); quad([p+np.array(q)*z for q in((-1.2,-1.5),(0,-2.5),(1.2,-1.5))],(84,70,104),2.4); quad([p+np.array(q)*z for q in((-1.0,1.0),(1.0,1.0),(0.6,1.5),(-0.6,1.5))],(84,70,104),2.4)
    dk=np.clip((v-0.46)/0.5,0,1)[...,None]; im=np.ascontiguousarray((im*(1-0.16*dk)).astype(np.float32))
if PLACE!='bridge': im=np.ascontiguousarray(im)
vg=1-0.34*np.clip(np.hypot((u-0.5)/0.74,(v-0.54)/0.72)-0.46,0,1); im=im*vg[...,None]*np.array((0.92,0.93,1.0),np.float32); a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); print(PLACE,'lamp',TW[:2])
