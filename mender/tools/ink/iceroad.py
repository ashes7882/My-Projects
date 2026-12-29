# The Queen's road: a straight swept road of ice going up the hill between lamp posts with no light in them, and her palace at the top. iceroad.py pond out.png [seed]
import os, sys
here=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(here,'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0]); V=open(os.path.join(here,'village.py')).read()
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0=0.430; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
exec(V[V.index('def quad('):V.index('# the ground')]); exec(V[V.index('def drift('):V.index('def icicles(')])
im=np.ascontiguousarray(mix((14,16,52),(120,128,206),np.clip(sm(0,G0,v)**1.2*0.9+0.35*np.exp(-((u-0.5)/0.30)**2-((v-0.24)/0.16)**2),0,1)).astype(np.float32))
for _ in range(150): x_,y_=rs.uniform(0,1),rs.uniform(0,0.26); r_=rs.uniform(0.7,2.2)*U; q=np.linspace(0,6.28,8); fp(P_(x_,y_)+np.c_[np.cos(q),np.sin(q)]*r_,(206,214,255))
q=np.linspace(0,6.28,60); c=P_(0.5,0.205); m=np.exp(-(np.hypot(Xp-c[0],Yp-c[1])/(250*U))**2)[...,None]*0.55; im=np.ascontiguousarray((im*(1-m)+np.array((176,190,255),np.float32)*m).astype(np.float32)); fp(c+np.c_[np.cos(q),np.sin(q)]*122*U,(206,216,255)); fp(c+np.c_[np.cos(q)-0.08,np.sin(q)-0.08]*110*U,(232,238,255))
# hills
for base,amp,c,hi in((G0-0.050,0.10,(58,62,128),(118,130,200)),(G0-0.018,0.060,(78,88,156),(146,162,222))):
    n=22; xs=np.linspace(-0.05,1.05,n); ys=base-amp*np.abs(np.sin(xs*6+amp*50))*rs.uniform(0.45,1.0,n)*(0.35+1.1*np.abs(xs-0.5)); ys[1::2]+=amp*0.25; T_=np.c_[xs*W,ys*H]; fp(np.r_[T_,[(1.05*W,H*0.5),(-0.05*W,H*0.5)]],c)
    for i in range(1,n-1):
        if ys[i]<ys[i-1] and ys[i]<ys[i+1]: a=T_[i]; b=up(a,T_[i-1],0.72); d=a+(4*U,(ys[i-1]-ys[i])*H*0.70); e=up(a,T_[i-1],0.40)+(16*U,10*U); fp([a,b,e,d],hi)
# the palace: towers like icicles the wrong way up
I1,I2,I3=(150,176,238),(92,108,190),(224,238,255)
def tower(x,w,h,lean=0,win=1): # w and h in the picture's own units
    b=P_(x,G0-0.012); w*=U; h*=U; f=lambda a,d:b+np.array((a*w+lean*d*h,-d*h)); quad([f(-1,0),f(-0.80,0.62),f(-0.98,0.66),f(-0.70,0.76),f(0,1.0),f(0.70,0.76),f(0.98,0.66),f(0.80,0.62),f(1,0)],I1,2.6); fp([f(0.10,0),f(0.12,0.62),f(0,1.0),f(0.70,0.76),f(0.98,0.66),f(0.80,0.62),f(1,0)],I2); fp([f(-0.92,0),f(-0.74,0.62),f(-0.62,0.76),f(-0.06,0.98),f(-0.42,0.62),f(-0.54,0)],I3); [stroke([f(-0.80,d),f(0.02,d-0.012),f(0.80,d)],3*U,I2) for d in(0.20,0.40,0.62)]
    if win: [fp([f(-0.16,d),f(-0.16,d+0.05),f(0,d+0.085),f(0.16,d+0.05),f(0.16,d)],(36,34,92)) for d in(0.28,0.47)]
for a in((0.372,20,190,-0.03),(0.628,20,196,0.03),(0.408,25,268,-0.02),(0.592,25,278,0.02),(0.446,28,352,-0.01),(0.556,28,362,0.01),(0.5,42,500,0)): tower(*a)
b=P_(0.5,G0-0.010); f=lambda a,d:b+np.array((a,d))*U; quad([f(-150,4),f(-146,-70),f(-112,-98),f(-76,-72),f(-40,-112),f(0,-78),f(40,-112),f(76,-72),f(112,-98),f(146,-70),f(150,4)],I1,2.8); fp([f(0,4),f(0,-78),f(40,-112),f(76,-72),f(112,-98),f(146,-70),f(150,4)],I2); quad([f(-26,4),f(-26,-44),f(0,-72),f(26,-44),f(26,4)],(30,30,84),2.4); [stroke([f(x,4),f(x,-60+abs(x)*0.9)],2.4*U,I3) for x in(-13,0,13)]
mist(G0-0.012,0.040,(176,190,244),0.60)
# the ground, and the road up the middle of it
top_=G0+0.004+0.006*np.sin(u*8+1); gnd=np.clip((v-top_)*H/2+0.5,0,1)[...,None]; near=np.clip((v-G0)/(1-G0),0,1); nz=cv2.resize(G(rs.normal(size=(H//16+2,W//16+2)),(1.6,12)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz=(nz-nz.min())/np.ptp(nz); two=G(np.clip((nz-0.50)*50,0,1).astype(np.float32),1.6)[...,None]
s9=(np.array((206,214,250),np.float32)*two+np.array((172,184,236),np.float32)*(1-two))*(1-0.26*near[...,None]**2); im=np.ascontiguousarray((im*(1-gnd)+s9*gnd).astype(np.float32))
RX=lambda y,k:0.5+k*(0.030+0.330*((y-G0)/(1-G0))**1.12); ys=np.linspace(G0+0.004,1.03,40); L_=np.array([P_(RX(y,-1),y) for y in ys]); R_=np.array([P_(RX(y,1),y) for y in ys]); fp(np.r_[L_-(9*U,0),(R_+(9*U,0))[::-1]],INK); fp(np.r_[L_,R_[::-1]],(122,146,222)); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.r_[L_,R_[::-1]]*8).astype(np.int32)],255,cv2.LINE_AA,3); road=(m.astype(np.float32)/255)[...,None]
shine=np.exp(-((u-0.5)/(0.020+0.13*near))**2)[...,None]; im=im*(1-road*0.62*shine)+np.array((214,228,255),np.float32)*road*0.62*shine; im=np.ascontiguousarray(im.astype(np.float32))
for i in range(12): y0=G0+0.004+(1-G0)*(i/12)**1.7*1.02; stroke([P_(RX(y0,-1),y0),P_(0.5,y0+0.002),P_(RX(y0,1),y0)],(1.2+5*(i/12))*U,(88,108,196)) # slabs
for k in(-0.42,0.42): stroke([P_(RX(y,k),y) for y in ys],3.0*U,(92,112,200))
for _ in range(26): y=rs.uniform(G0+0.06,0.99); k=rs.uniform(-0.8,0.8); z=(y-G0)/(1-G0); c=P_(RX(y,k),y); l=rs.uniform(10,46)*z*U; stroke([c,c+(l,-l*0.35),c+(l*1.6,-l*0.2)],2.2*U,(226,238,255))
for sx in(-1,1): e=np.array([P_(RX(y,sx*1.0),y) for y in ys]); w_=(6+30*np.linspace(0,1,40)**1.2)*U; fp(np.r_[e+np.c_[sx*w_*1.5,w_*0.2],(e+np.c_[-sx*2*U*np.ones(40),-w_*0.55])[::-1]],INK); fp(np.r_[e+np.c_[sx*w_*1.4,w_*0.12],(e+np.c_[0*w_,-w_*0.42])[::-1]],(236,242,255)); fp(np.r_[e+np.c_[sx*w_*1.4,w_*0.12],(e+np.c_[sx*w_*0.4,-w_*0.05])[::-1]],(166,180,236)) # swept to the sides, very straight
# lamp posts, all out, and soldiers standing between them
def post(x,y,s):
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a,b))*s; quad([f(-7,0),f(-5,-190),f(5,-190),f(7,0)],(80,84,140),2.4); fp([f(-6,-4),f(-4,-188),f(-1,-188),f(-2,-4)],(150,160,216)); quad([f(-14,2),f(-12,-16),f(12,-16),f(14,2)],(80,84,140),2.4); quad([f(-17,-190),f(-24,-238),f(24,-238),f(17,-190)],(52,60,122),2.6); fp([f(-14,-193),f(-20,-234),f(-6,-234),f(-4,-193)],(136,156,226)); quad([f(-30,-236),f(0,-268),f(30,-236)],(80,84,140),2.4); snowcap(f(-30,-240),f(30,-240),20*s,4*s); drift(x,y+0.006,0.075*s/U,0.012*s/U)
def soldier(x,y,s,k):
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a*k,b))*s; q=np.linspace(0,6.28,22); quad([f(-13,0),f(-12,-26),f(12,-26),f(13,0)],(36,36,66),2); quad([f(-27,-24),f(-17,-60),f(-20,-94),f(20,-94),f(17,-60),f(27,-24)],(58,76,150),2.4); fp([f(2,-24),f(4,-94),f(20,-94),f(17,-60),f(27,-24)],(36,46,104)); fp([f(-18,-62),f(18,-62),f(18,-54),f(-18,-54)],(206,216,240)); stroke([f(-32,0),f(-30,-158)],5*s,INK); stroke([f(-32,0),f(-30,-158)],2.6*s,(140,126,180)); fp([f(-40,-150),f(-30,-178),f(-20,-150)],INK); fp([f(-37,-152),f(-30,-172),f(-23,-152)],(232,190,110)); fp(f(0,-108)+np.c_[np.cos(q)*15,np.sin(q)*17]*s,INK); fp(f(0,-108)+np.c_[np.cos(q)*12.6,np.sin(q)*14.6]*s,(176,214,250)); [fp(f(d,-109)+np.c_[np.cos(q)*2.4,np.sin(q)*2.4]*s,(24,28,78)) for d in(-5,5)]; stroke(bez(f(-5,-101),f(0,-98),f(5,-101)),2*s,INK); fp(f(0,-140)+np.c_[np.cos(q)*20,np.sin(q)*24]*s,INK); fp(f(0,-140)+np.c_[np.cos(q)*17.4,np.sin(q)*21.4]*s,(224,234,254)); fp(f(5,-136)+np.c_[np.cos(q)*11,np.sin(q)*15]*s,(176,194,238)); drift(x,y+0.005,0.075*s/U,0.010*s/U)
for i,(y,s) in enumerate(((G0+0.020,0.30),(G0+0.036,0.40),(G0+0.060,0.54),(G0+0.096,0.74),(G0+0.150,1.02),(G0+0.232,1.42))):
    for sx in(-1,1): k=1.0+(0.055+0.10*i/5)/(0.030+0.330*((y-G0)/(1-G0))**1.12)*0.55; (post if i%2==0 else soldier)(RX(y,sx*k),y,s,*((-sx,) if i%2 else ()))
drift(0.0,0.86,0.36,0.060); drift(1.0,0.88,0.36,0.060); drift(0.03,1.02,0.34,0.070); drift(0.98,1.03,0.34,0.075)
vg=1-0.40*np.clip(np.hypot((u-0.5)/0.74,(v-0.54)/0.72)-0.46,0,1); im=im*vg[...,None]*np.array((0.86,0.90,1.0),np.float32); a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); print('ok')
