# The lake at the top of the road: black ice as clear as a window, the palace upside down in it, and a figure of eight that has been skated ten thousand times. rink.py pond out.png [seed]
import os, sys
here=os.path.dirname(os.path.abspath(__file__)); R9=open(os.path.join(here,'iceroad.py')).read(); exec(R9[R9.index('import os, sys'):R9.index('# hills')].replace('G0=0.430','G0=0.415').replace('P_(0.5,0.205)','P_(0.30,0.150)')); exec(R9[R9.index('# the palace'):R9.index('mist(G0-0.012')])
# (the palace stands on the far shore, with the wood on both sides of it)
for sx in(-1,1):
    for i in range(15): x=0.5+sx*(0.185+0.024*i+rs.uniform(-0.006,0.006)); h=(60+66*rs.uniform(0.5,1)+i*5)*U; b=P_(x,G0-0.004); w=h*0.27; [fp([b+(-w*(1-k*0.22),-h*0.22*k),b+(0,-h*(0.52+k*0.24)),b+(w*(1-k*0.22),-h*0.22*k)],c_) for k,c_ in((0,(52,58,122)),(1,(60,68,136)),(2,(72,82,152)))]; fp([b+(-w*0.55,-h*0.44),b+(0,-h),b+(w*0.10,-h*0.60)],(176,192,238))
mist(G0-0.016,0.040,(176,190,244),0.55); im=np.ascontiguousarray(im.astype(np.float32))
# the ice: what is above it, upside down, dark and a little bent
hz=int(G0*H); n=H-hz; src=im[:hz][::-1]; rows=np.clip((np.arange(n)*0.80).astype(int),0,hz-1); ref=src[rows].copy(); wob=(np.sin(np.arange(n)/ (26*U))*3.2*U*np.linspace(0.2,1.6,n)).astype(int); ref=np.stack([np.roll(ref[i],wob[i],0) for i in range(n)]); ref=G(ref,(2.2*U,1.2*U,0)); t=np.linspace(0,1,n)[:,None,None]; im[hz:]=ref*(0.60-0.22*t)+np.array((14,16,46),np.float32)*(0.34+0.30*t); im=np.ascontiguousarray(im.astype(np.float32))
sh=np.exp(-((u-0.42)/0.30)**2-((v-0.66)/0.22)**2)[...,None]*(v>G0)[...,None]*0.24; im=np.ascontiguousarray((im*(1-sh)+np.array((130,160,244),np.float32)*sh).astype(np.float32))
bnk=lambda x,y,w,h:drift(x,y,w,h)
P=[P_(x,G0+0.004+0.004*math.sin(x*23)) for x in np.linspace(-0.02,1.02,40)]; fp(np.r_[np.array(P)-(0,9*U),(np.array(P)+(0,5*U))[::-1]],(214,224,252)); fp(np.r_[np.array(P)+(0,2*U),(np.array(P)+(0,9*U))[::-1]],(120,136,210))
# the figure of eight, cut deep
def per(X,Y): z=max(0,(Y+1.1)/2.2); yy=G0+0.085+0.42*z**1.22; return P_(0.5+X*(0.150+0.235*z),yy) # the ice seen from where we stand
for r_,w_,c in((1.0,13,(60,78,160)),(1.0,7.5,(196,216,255)),(0.955,3,(150,176,240)),(1.045,3,(150,176,240)),(0.90,1.8,(110,134,212)),(1.10,1.8,(110,134,212))):
    for sg in(-1,1): a=np.linspace(0,2*math.pi,90); Q=np.array([per(math.sin(q)*0.90*r_,sg*(0.50-0.50*math.cos(q)*r_)) for q in a]); stroke(Q,w_*U,c)
for _ in range(34): a=rs.uniform(0,6.28); sg=1 if rs.uniform()>0.45 else -1; r_=rs.uniform(0.78,1.22); l=rs.uniform(0.2,0.7); Q=np.array([per(math.sin(q)*0.90*r_,sg*(0.50-0.50*math.cos(q)*r_)) for q in np.linspace(a,a+l,14)]); stroke(Q,rs.uniform(1.0,2.4)*U,(120,146,222))
for _ in range(16): # cracks, far down
    p=P_(rs.uniform(0.02,0.98),rs.uniform(G0+0.10,0.98)); z=(p[1]/H-G0)/(1-G0); a=rs.uniform(0,6.28); Q=[p]
    for _ in range(5): a+=rs.uniform(-0.7,0.7); Q.append(Q[-1]+np.array((math.cos(a),math.sin(a)*0.45))*rs.uniform(20,56)*z*U)
    stroke(Q,(1+2.4*z)*U,(96,120,204)); stroke(np.array(Q)+(2*U,2*U),(0.8+1.4*z)*U,(190,210,252))
for _ in range(60): x_,y_=rs.uniform(0,1),rs.uniform(G0+0.03,1); z=(y_-G0)/(1-G0); q=np.linspace(0,6.28,10); r_=rs.uniform(1,4.4)*z*U+0.8*U; fp(P_(x_,y_)+np.c_[np.cos(q)*r_,np.sin(q)*r_*0.55],(150,176,240)) # air that has been in there a long time
# a bench, with room for two, and a pair of skates hung on the end of it
c=P_(0.865,G0+0.120); s=1.2*U; f=lambda a,b:c+np.array((a,b))*s; drift(0.90,G0+0.150,0.42,0.050); [quad([f(x,8),f(x,-34),f(x+9,-34),f(x+9,8)],(96,80,124),2.2) for x in(-62,50)]; quad([f(-74,-34),f(-74,-44),f(70,-44),f(70,-34)],(134,110,150),2.4); [quad([f(-70,b),f(-70,b-11),f(66,b-11),f(66,b)],(134,110,150),2.4) for b in(-58,-76)]; [quad([f(x,-30),f(x,-92),f(x+7,-92),f(x+7,-30)],(96,80,124),2.0) for x in(-58,48)]; snowcap(f(-72,-46),f(68,-46),14*s,4*s); snowcap(f(-70,-88),f(66,-88),11*s,3*s)
stroke([f(62,-84),f(74,-66),f(72,-50)],3*s,INK); quad([f(62,-50),f(62,-24),f(88,-18),f(88,-28),f(74,-34),f(74,-50)],(232,238,254),2.2); stroke([f(60,-14),f(92,-10)],4*s,INK); stroke([f(60,-14),f(92,-10)],2*s,(190,214,252))
drift(0.02,G0+0.170,0.34,0.050); drift(1.02,0.86,0.30,0.080); drift(-0.02,0.90,0.30,0.090); drift(0.06,1.03,0.52,0.070); drift(0.97,1.04,0.52,0.080)
vg=1-0.40*np.clip(np.hypot((u-0.5)/0.74,(v-0.54)/0.72)-0.46,0,1); im=im*vg[...,None]; a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); print('ok')
