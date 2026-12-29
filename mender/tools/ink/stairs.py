# The glass stairs: four hundred and four of them, up the inside of the palace. The walls are glass, and there is somebody in them. People are sitting on the steps, and look very comfortable. stairs.py pond out.png [seed]
import os, sys
here=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(here,'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0]); V=open(os.path.join(here,'village.py')).read()
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0=0.405; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t; q0=np.linspace(0,2*math.pi,30)
exec(V[V.index('def quad('):V.index('# the ground')]); exec(V[V.index('def drift('):V.index('def icicles(')])
VX,VY=0.5,0.300 # where everything runs to
d=np.hypot((u-VX)*1.0,(v-VY)*1.2); im=np.ascontiguousarray(mix((214,222,255),(30,30,86),np.clip(d*2.1,0,1)**0.75).astype(np.float32))
T=lambda a,k:up((VX,VY),a,k)*np.array((W,H)) # a point between the far end (k=0) and the edge of the picture (k=1)
KS=[0.13*1.30**i for i in range(10)]
for sx in(-1,1): # panes of glass, one behind the other, with a dark seam between them
    for i in range(len(KS)-1):
        k0,k1=KS[i]*1.0,KS[i+1]*0.985; x_=0.5+sx*0.62; Q=[T((x_,1.02),k0),T((x_,-0.52),k0),T((x_,-0.52),k1),T((x_,1.02),k1)]; t=i/8; c=np.array((150,164,240),float)*(1-t)+np.array((44,46,120),float)*t; fp(Q,INK); C=np.mean(Q,0); q=(np.array(Q)-C)*(0.94,0.995)+C; fp(q,c); fp([q[1],q[2],up(q[2],q[3],0.30),up(q[1],q[0],0.62)],c*1.16); fp([up(q[1],q[0],0.10),up(q[1],q[2],0.30)+(0,(q[0]-q[1])[1]*0.05),up(up(q[1],q[0],0.72),up(q[2],q[3],0.72),0.30),up(q[1],q[0],0.72)],np.minimum(255,c*1.34)); stroke([up(q[2],q[3],0.02),up(q[2],q[3],0.98)],(1.2+3.6*t)*U,(226,234,255))
# who is in the glass: the same people, standing very straight
def ghost(x,y,s,kind,col):
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a,b))*s; m0=im.copy()
    if kind=='fox': fp([f(-20,0),f(-26,-34),f(-14,-58),f(14,-58),f(26,-34),f(20,0)],col); fp(f(0,-72)+np.c_[np.cos(q0)*24*s,np.sin(q0)*20*s],col); [fp([f(k*8,-84),f(k*24,-112),f(k*24,-76)],col) for k in(-1,1)]; stroke(bez(f(22,-6),f(56,-20),f(44,-70)),20*s,col); [fp(f(k*9,-74)+np.c_[np.cos(q0)*3.4*s,np.sin(q0)*4.4*s],(240,246,255)) for k in(-1,1)]
    else: fp([f(-26,0),f(-22,-80),f(-30,-128),f(30,-128),f(22,-80),f(26,0)],col); fp(f(0,-150)+np.c_[np.cos(q0)*18*s,np.sin(q0)*21*s],col); fp([f(-20,-156),f(-26,-108),f(-14,-126),f(14,-126),f(28,-104),f(20,-158),f(0,-176)],col); [fp(f(k*7,-148)+np.c_[np.cos(q0)*2.6*s,np.sin(q0)*3.4*s],(240,246,255)) for k in(-1,1)]
    im[:]=m0*0.42+im*0.58
ghost(0.118,0.640,1.75,'girl',(196,212,255)); ghost(0.885,0.622,1.60,'fox',(196,212,255)); ghost(0.262,0.500,0.86,'fox',(214,226,255)); ghost(0.742,0.498,0.86,'girl',(214,226,255))
# the door at the top, open, and a great deal of white behind it
b=P_(0.5,0.352); f=lambda a,d:b+np.array((a,d))*U; m=np.exp(-(np.hypot(Xp-b[0],(Yp-b[1]+60*U)*0.8)/(150*U))**2)[...,None]*0.85; im=np.ascontiguousarray((im*(1-m)+np.array((250,250,255),np.float32)*m).astype(np.float32)); quad([f(-62,4),f(-62,-92),f(0,-158),f(62,-92),f(62,4)],(122,134,222),3); fp([f(-46,4),f(-46,-86),f(0,-134),f(46,-86),f(46,4)],(252,252,255)); [stroke([f(k*54,2),f(k*54,-90)],4*U,(214,224,255)) for k in(-1,1)]; stroke(bez(f(-54,-92),f(0,-150),f(54,-92)),4*U,(214,224,255))
# the stairs
N=17; Y=lambda i:0.352+0.70*((i/N)**1.85); HW=lambda y:0.056+0.62*((y-0.352)/0.70)**1.02
for i in range(N):
    y0,y1=Y(i),Y(i+1); w0,w1=HW(y0),HW(y1); r=(y1-y0)*0.46; t=i/N; tp=np.array((222,230,255),float)*(1-0.42*t); fr=np.array((108,120,216),float)*(1-0.40*t); A,B,C_,D=P_(0.5-w0,y0),P_(0.5+w0,y0),P_(0.5+w1,y1-r),P_(0.5-w1,y1-r)
    fp([A-(4*U,3*U),B+(4*U,-3*U),C_+(6*U,0),C_+(6*U,r*H+4*U),D+(-6*U,r*H+4*U),D-(6*U,0)],INK); fp([A,B,C_,D],tp); fp([D,C_,C_+(0,r*H),D+(0,r*H)],fr); fp([up(D,C_,0.30),up(D,C_,0.62),up(D,C_,0.56)+(0,r*H),up(D,C_,0.24)+(0,r*H)],fr*1.22); stroke([D,C_],(1.6+4.0*t)*U,(255,255,255)); fp([up(A,B,0.34),up(A,B,0.60),up(D,C_,0.66),up(D,C_,0.30)],np.minimum(255,tp*1.14))
    for _ in range(int(3+5*t)): a=rs.uniform(0.08,0.9); p=up(up(A,D,rs.uniform(0.2,0.9)),up(B,C_,0.5),a); stroke([p,p+(rs.uniform(14,40)*t*U,-3*U*t)],2*U*t+0.6*U,(255,255,255))
def sitter(x,y,s,k,col,hat): # asleep, with snow on
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a*k,b))*s; D_=tuple(q*0.66 for q in col); quad([f(-30,4),f(-34,-40),f(-20,-72),f(16,-72),f(30,-40),f(56,-30),f(60,-4),f(40,4)],col,2.6); fp([f(2,4),f(8,-60),f(16,-72),f(30,-40),f(56,-30),f(60,-4),f(40,4)],D_); quad([f(46,-10),f(74,-10),f(76,26),f(50,26)],(70,60,96),2.2); fp(f(2,-90)+np.c_[np.cos(q0)*23*s,np.sin(q0)*23*s],INK); fp(f(2,-90)+np.c_[np.cos(q0)*20*s,np.sin(q0)*20*s],(214,196,216)); fp([f(-20,-94),f(-16,-114),f(2,-122),f(20,-114),f(24,-94)],hat); [stroke(bez(f(a-4,-88),f(a,-85),f(a+4,-88)),2.2*s,INK) for a in(6,17)]; stroke(bez(f(8,-79),f(12,-76),f(16,-79)),2*s,INK); snowcap(f(-20,-108),f(22,-110),13*s,4*s); snowcap(f(-34,-54),f(-6,-72),11*s,4*s); snowcap(f(30,-36),f(58,-28),10*s,3*s)
sitter(0.392,0.452,0.42,1,(120,104,150),(170,110,140)); sitter(0.628,0.500,0.58,-1,(96,120,170),(196,150,110)); sitter(0.250,0.585,0.90,1,(150,104,120),(110,140,180)); sitter(0.800,0.700,1.30,-1,(104,110,166),(180,110,120)); sitter(0.115,0.830,1.75,1,(112,132,160),(200,160,110))
c=P_(0.62,0.985); q=[P_(0.36,0.945),P_(0.64,0.945),P_(0.67,0.990),P_(0.33,0.990)]; quad(q,(150,110,130),3); [stroke([up(q[0],q[3],k)+(16*U,0),up(q[1],q[2],k)-(16*U,0)],3*U,(206,160,160)) for k in(0.18,0.82)]
from PIL import Image, ImageDraw, ImageFont
vg=1-0.44*np.clip(np.hypot((u-0.5)/0.74,(v-0.50)/0.74)-0.42,0,1); im=im*vg[...,None]; a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); A_=Image.fromarray(a); D=ImageDraw.Draw(A_)
try: F_=ImageFont.truetype('DejaVuSerif-Bold.ttf',34)
except Exception: F_=ImageFont.load_default(34)
D.text((W0*0.5,H0*0.968),'WELCOME',font=F_,anchor='mm',fill=(240,214,206)); A_.save(out); print('ok')
