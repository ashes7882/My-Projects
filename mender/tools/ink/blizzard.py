# The edge of the pine forest, in a blizzard: stumps, a felled tree, an axe somebody meant to come back for, and tracks that are filling in. blizzard.py pond out.png [seed]
import os, sys
here=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(here,'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0]); V=open(os.path.join(here,'village.py')).read()
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0=0.415; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
exec(V[V.index('def quad('):V.index('# the ground')]); exec(V[V.index('def drift('):V.index('def icicles(')])
im=np.ascontiguousarray(mix((40,58,104),(150,176,220),np.clip(sm(0,G0,v)**0.8*0.85+0.35*np.exp(-((u-0.5)/0.36)**2-((v-G0*0.92)/0.16)**2),0,1)).astype(np.float32))
# the wind, in long flat bands
for _ in range(46): y=rs.uniform(-0.02,G0+0.02); x=rs.uniform(-0.3,0.9); l=rs.uniform(0.25,0.8); a=rs.uniform(-0.02,0.05); stroke(bez(P_(x,y),P_(x+l*0.5,y+a+rs.uniform(-0.02,0.02)),P_(x+l,y+a*1.6)),rs.uniform(6,30)*U,tuple(np.array((120,146,200),float)*(1-(q:=rs.uniform(0,0.8)))+np.array((184,204,236),float)*q))
def pine(x,y,s,pal,ink=2.4,fog=0.0): # a pine, bent by the wind, with snow lying on every skirt
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a+0.16*(-b)*0.9*(-b/560),b))*s; F=np.array((160,184,224),float); tone=lambda q:tuple(np.array(q,float)*(1-fog)+F*fog); quad([f(-13,0),f(-10,-90),f(10,-90),f(13,0)],tone((78,58,74)),ink)
    for i in range(5):
        b=-52-i*88; w=(150-i*25)*(1+0.05*rs.normal()); h=150-i*12; n=9; low=[f(-w+2*w*t,b+(16 if k%2 else -4)+14*math.sin(t*3.14)) for k,t in enumerate(np.linspace(0,1,n))]; T=f(rs.normal()*5,b-h); Q=[T]+[up(T,low[0],0.55)+(6*s,0)]+low+[up(T,low[-1],0.55)-(6*s,0)]; C=np.mean(Q,0); (ink and fp((np.array(Q)-C)*(1+ink*2.2*U/(w*s))+C,INK)); fp(Q,tone(pal[0])); fp([T,up(T,low[-1],0.55)-(6*s,0)]+low[n//2:][::-1],tone(pal[1]))
        L=low[:n//2+2]; fp(np.r_[[T],[up(T,low[0],0.5)+(4*s,-2*s)],np.array(L)+(0,-6*s),np.array(L)[::-1]+(6*s,-34*s-i*0)],tone((206,222,248))); fp(np.r_[[T+(2*s,0)],[up(T,low[0],0.42)+(10*s,0)],np.array(L[1:-1])+(2*s,-22*s),np.array(L[1:-1])[::-1]+(10*s,-44*s)],tone((240,248,255)))
A9=((44,74,104),(30,50,84))
for x in np.linspace(-0.04,1.04,15): pine(x+rs.normal()*0.012,G0+0.004+rs.uniform(0,0.006),rs.uniform(0.34,0.50),A9,0,0.66)
mist(G0-0.03,0.07,(172,194,230),0.55)
for x in (-0.03,0.07,0.17,0.28,0.71,0.82,0.92,1.02): pine(x+rs.normal()*0.01,G0+rs.uniform(0.016,0.032),rs.uniform(0.62,0.84),A9,1.4,0.36)
mist(G0+0.01,0.045,(184,204,236),0.5)
top_=G0+0.022+0.008*np.sin(u*7+0.6)+0.004*np.sin(u*23); gnd=np.clip((v-top_)*H/2+0.5,0,1)[...,None]; near=np.clip((v-G0)/(1-G0),0,1); nz=cv2.resize(G(rs.normal(size=(H//16+2,W//16+2)),(1.6,14)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz=(nz-nz.min())/np.ptp(nz); two=G(np.clip((nz-0.50)*50,0,1).astype(np.float32),1.6)[...,None]; lit=np.exp(-((u-0.5)/0.42)**2-((v-0.62)/0.26)**2)[...,None]
s9=np.array((214,226,250),np.float32)*two+np.array((180,200,240),np.float32)*(1-two); s9=s9*(0.74+0.30*lit)*(1-0.24*near[...,None]**2); im=np.ascontiguousarray((im*(1-gnd)+s9*gnd).astype(np.float32))
def stump(x,y,s,axe=0):
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a,b))*s; q=np.linspace(0,2*math.pi,30); quad([f(-44,4),f(-36,-50),f(36,-50),f(46,4)],(112,78,76),2.8); fp([f(8,-2),f(10,-48),f(36,-50),f(46,4)],(78,54,64)); [stroke([f(a,-44),f(a*1.15,-4)],3*s,(64,44,54)) for a in(-26,-10,6,22)]; fp(f(0,-50)+np.c_[np.cos(q)*39*s,np.sin(q)*13*s],INK); fp(f(0,-51)+np.c_[np.cos(q)*35*s,np.sin(q)*10.6*s],(222,170,124)); [stroke(f(0,-51)+np.c_[np.cos(q[:24]+k)*r_*s,np.sin(q[:24]+k)*r_*0.3*s],2*s,(156,108,86)) for k,r_ in((0,24),(2,12))]
    if axe: a,b=f(10,-52),f(64,-150); stroke([a,b,b+(b-a)*0.02],15*s,INK); stroke([a,b],9*s,(160,108,78)); quad([f(-8,-44),f(-10,-74),f(18,-82),f(26,-60)],(126,134,160),2.4); fp([f(-8,-46),f(-10,-72),f(-2,-74),f(0,-47)],(220,230,248)); snowcap(f(36,-112),f(66,-160),9*s,3*s)
    else: snowcap(f(-36,-52),f(30,-55),14*s,4*s)
    drift(x,y+0.008,0.115*s/U,0.016*s/U)
def log(x,y,s,l): # a felled tree, half buried
    c=P_(x,y); s*=U; f=lambda a,b:c+np.array((a,b-a*0.05))*s; q=np.linspace(0,2*math.pi,30); quad([f(0,0),f(0,-60),f(l,-48),f(l,2)],(116,80,78),3); fp([f(0,-2),f(0,-24),f(l,-16),f(l,2)],(78,54,64)); [stroke([f(a,-52+rs.uniform(0,34)),f(a+rs.uniform(30,70),-48+rs.uniform(0,34))],3.4*s,(66,46,56)) for a in np.linspace(14,l-70,8)]; snowcap(f(8,-62),f(l,-50),24*s,8*s); fp(f(0,-30)+np.c_[np.cos(q)*19*s,np.sin(q)*33*s],INK); fp(f(0,-30)+np.c_[np.cos(q)*15.5*s,np.sin(q)*29*s],(226,174,128)); [stroke(f(0,-30)+np.c_[np.cos(q[:24]+k)*r_*0.52*s,np.sin(q[:24]+k)*r_*s],2.2*s,(156,108,86)) for k,r_ in((0,19),(2.4,9))]
    for a in(l*0.42,l*0.72): stroke(bez(f(a,-50),f(a+10,-84),f(a+34,-104)),14*s,INK); stroke(bez(f(a,-50),f(a+10,-82),f(a+32,-101)),8*s,(116,80,78))
stump(0.360,G0+0.072,0.66); stump(0.655,G0+0.066,0.60); drift(0.50,G0+0.062,0.26,0.020)
pine(0.085,G0+0.135,1.42,A9,2.6,0.12); pine(0.945,G0+0.150,1.50,A9,2.6,0.12); log(0.700,G0+0.205,1.08,330); stump(0.190,G0+0.225,1.18,1); drift(0.93,G0+0.235,0.42,0.040); drift(-0.02,G0+0.176,0.26,0.030)
for sx in(-1,1): # their sledge has been this way
    P=bez(P_(0.5+sx*0.030,G0+0.075),P_(0.5+sx*0.046,0.70),P_(0.5+sx*0.12,1.02),n=30); stroke(P,11*U,(136,160,214)); stroke(P+(2.6*U,1.8*U),3.6*U,(238,246,255))
for k in range(8):
    for sx in(-1,1): y=0.955-k*0.052; f_=(y-G0)/(1-G0); c=P_(0.5+sx*0.015*f_-0.13*f_+0.01*math.sin(k*1.7),y+0.014*(sx>0)); a=np.linspace(0,6.28,14); r_=(2+13*f_)*U; fp(c+np.c_[np.cos(a)*r_*0.6,np.sin(a)*r_],(132,156,212)); fp(c+np.c_[np.cos(a)*r_*0.42,np.sin(a)*r_*0.7]+(0,r_*0.18),(106,130,196))
drift(0.02,0.860,0.50,0.060); drift(1.0,0.900,0.46,0.058); drift(0.32,1.010,0.62,0.046); drift(0.86,1.03,0.60,0.070)
vg=1-0.40*np.clip(np.hypot((u-0.5)/0.74,(v-0.54)/0.72)-0.46,0,1); im=im*vg[...,None]*np.array((0.84,0.90,1.0),np.float32); a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); print('ok')
