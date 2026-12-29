# The village that waited: heavy snow, dark windows, northern lights, three people stopped in the middle of a minute, and smoke from the last chimney. village.py pond out.png [seed]
# With lit at the end, every window is warm and every chimney smokes (stage 5 of chapter 3).
# Also writes out.png.json: where the smoke and the warm window are, so that js/scene.js can move them.
import os, sys
LIT='lit' in sys.argv; OUT_='dark' in sys.argv; DAY='day' in sys.argv; LIT=LIT or DAY; sys.argv=[a for a in sys.argv if a not in('lit','dark','day')] # dark: even the last window. day: the first morning, and nobody is frozen
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0])
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0=0.405; P_=lambda *q:np.array(q,float)*(W,H); up=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
im=np.ascontiguousarray(mix((255,196,150) if DAY else (8,14,40),(255,232,178) if DAY else (66,104,156),np.clip(sm(0,G0,v)**1.4+0.25*np.exp(-((u-0.52)/0.3)**2-((v-G0)/0.12)**2),0,1)).astype(np.float32))
for _ in range(0 if DAY else 190): x_,y_=rs.uniform(0,1),rs.uniform(0,0.30); r_=rs.uniform(0.7,2.2)*U; q=np.linspace(0,6.28,8); fp(P_(x_,y_)+np.c_[np.cos(q),np.sin(q)]*r_,(196,220,250))
# northern lights: curtains, brightest along the lower hem
if DAY: # the sun, coming over the hill
    q=np.linspace(0,6.28,70); c=P_(0.66,G0-0.085); m=np.exp(-(np.hypot(Xp-c[0],Yp-c[1])/(430*U))**2)[...,None]*0.75; im=im*(1-m)+np.array((255,246,206),np.float32)*m; t9=np.arctan2(Yp-c[1],Xp-c[0]); m=(np.sin(t9*22)>0.25)[...,None]*0.22*np.clip(1-np.hypot(Xp-c[0],Yp-c[1])/(1100*U),0,1)[...,None]; im=np.ascontiguousarray((im*(1-m)+np.array((255,255,236),np.float32)*m).astype(np.float32)); fp(c+np.c_[np.cos(q),np.sin(q)]*86*U,(255,238,170)); fp(c+np.c_[np.cos(q),np.sin(q)]*74*U,(255,252,226))
    for cx_,cy_,w_ in((0.16,0.10,0.30),(0.52,0.055,0.24),(0.92,0.13,0.28),(0.30,0.20,0.22)):
        for k_,col in((0,(255,170,150)),(1,(255,226,206))):
            for j in range(5): o=P_(cx_+w_*(j/4-0.5),cy_-0.004*k_); r=(30+26*math.sin(j*1.3+cx_*9)**2)*U; fp(o+np.c_[np.cos(q)*r*1.7,np.sin(q)*r*0.55-k_*r*0.16],col)
for y0,amp,hh,c,k,ph in() if DAY else((0.135,0.030,0.13,(64,226,170),0.62,0.0),(0.205,0.022,0.10,(70,190,220),0.42,1.9),(0.085,0.024,0.09,(150,120,230),0.34,3.6)):
    hem=y0+amp*np.sin(u*7.5+ph)+amp*0.45*np.sin(u*17+ph*2); d=(hem-v)/hh; ray=0.62+0.38*np.sin(u*150+6*np.sin(u*11+ph))*np.sin(u*47+ph); m=np.where(d>0,np.exp(-d*2.6),np.exp(d*22))*ray*k*np.clip(np.sin(u*3.1+0.05),0,1)**0.6; im=im*(1-m[...,None])+np.array(c,np.float32)*m[...,None]
im=np.ascontiguousarray(im.astype(np.float32))
# mountains, in flat steps
for base,amp,c,hi in((G0-0.045,0.115,(188,142,176) if DAY else (44,66,118),(255,214,190) if DAY else (122,158,212)),(G0-0.012,0.070,(166,150,200) if DAY else (58,84,138),(255,232,210) if DAY else (150,184,230))):
    n=26; xs=np.linspace(-0.05,1.05,n); ys=base-amp*np.abs(np.sin(xs*7+amp*60))*rs.uniform(0.45,1.0,n); ys[1::2]+=amp*0.30; T_=np.c_[xs*W,ys*H]; fp(np.r_[T_,[(1.05*W,H*0.5),(-0.05*W,H*0.5)]],c)
    for i in range(1,n-1):
        if ys[i]<ys[i-1] and ys[i]<ys[i+1]: a=T_[i]; b=up(a,T_[i-1],0.72); d=a+(4*U,(ys[i-1]-ys[i])*H*0.70); e=up(a,T_[i-1],0.40)+(16*U,10*U); fp([a,b,e,d],hi)
mist(G0-0.012,0.045,(255,226,200) if DAY else (150,190,226),0.55)
def quad(P,c,w=3.0): P=np.array(P,float); C=P.mean(0); d=P-C; fp(C+d*(1+2.0*w*U/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1)),INK); fp(P,c)
DAY=globals().get('DAY',False); SN=((255,250,238),(236,222,240),(184,172,216)) if DAY else ((236,246,255),(186,210,244),(128,158,214)) # snow: lit, plain, in shade
# the ground
top_=G0+0.010+0.007*np.sin(u*8+1)+0.003*np.sin(u*29); gnd=np.clip((v-top_)*H/2+0.5,0,1)[...,None]; near=np.clip((v-G0)/(1-G0),0,1); nz=cv2.resize(G(rs.normal(size=(H//16+2,W//16+2)),(2.0,10)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz=(nz-nz.min())/np.ptp(nz); two=G(np.clip((nz-0.50)*50,0,1).astype(np.float32),1.6)[...,None]; lit=np.exp(-((u-0.5)/0.40)**2-((v-0.60)/0.26)**2)[...,None]
snow_=np.array((255,240,226) if DAY else (216,228,252),np.float32)*two+np.array((232,216,236) if DAY else (178,198,242),np.float32)*(1-two); snow_=snow_*(0.90+0.12*lit if DAY else 0.70+0.34*lit)*(1-(0.10 if DAY else 0.26)*near[...,None]**2); im=np.ascontiguousarray((im*(1-gnd)+snow_*gnd).astype(np.float32)); smoke=[]
def drift(x,y,w,h,c=SN): # a bank of snow
    t=np.linspace(0,math.pi,30); c0=P_(x,y); r=1+0.10*np.sin(t*5+x*30)+0.05*np.sin(t*11); A_=c0+np.c_[-np.cos(t)*w*W/2,-np.sin(t)**0.8*h*H*r]; fp(A_,c[1]); k_=np.sin(np.linspace(0,math.pi,22))**0.7; fp(np.r_[A_[2:24],(A_[2:24]+np.c_[0*k_,k_*h*H*0.40])[::-1]],c[0]); n_=np.linspace(0,1,16)**1.3; B=A_[14:]+np.c_[0*n_,n_*np.sin(t[14:])**0.8*h*H*0.72]; fp(np.r_[A_[14:],B[::-1]],c[2])
def snowcap(a,b,th,lip): # snow lying on an edge that runs from a to b, th thick, with a soft hanging lip
    a,b=np.array(a,float),np.array(b,float); n=26; t=np.linspace(0,1,n)[:,None]; d=(b-a)/np.linalg.norm(b-a); m=np.array((d[1],-d[0])); m=m if m[1]<0 else -m; T_=a+(b-a)*t+m*(th*np.sin(np.clip(t*1.0,0.02,0.98)*math.pi)**0.35)*(1+0.10*np.sin(t*13+a[0])); L=a+(b-a)*t-m*(lip*(0.55+0.45*np.sin(t*21+a[0]*0.7)))
    O=np.r_[T_+m*3.2*U,(L-m*3.2*U)[::-1]]; fp(O,INK); fp(np.r_[T_,L[::-1]],SN[1]); fp(np.r_[T_,(T_-m*th*0.42)[::-1]],SN[0]); fp(np.r_[L,(L+m*lip*0.45)[::-1]],SN[2])
def icicles(a,b,n,l):
    a,b=np.array(a,float),np.array(b,float)
    for i in range(n): t=(i+rs.uniform(0.2,0.8))/n; p=a+(b-a)*t; w=l*rs.uniform(0.10,0.17); q=l*rs.uniform(0.45,1.0); fp([p+(-w-2*U,-3*U),p+(0,q+5*U),p+(w+2*U,-3*U)],INK); fp([p+(-w,-3*U),p+(0,q),p+(w,-3*U)],(196,226,255)); fp([p+(-w,-3*U),p+(-w*0.2,q*0.8),p+(-w*0.1,-3*U)],(246,252,255))
glow_=[]
def house(x,y,s,side,wall,warm=0,door=1,chim=0,ink=3.0): # its gable towards us, its long side running back into the picture on the side given (1: to the right)
    if OUT_: warm=0; chim=min(chim,1)
    if LIT: warm=1; chim=2; wall=tuple(k*g for k,g in zip(wall,(1.42,1.16,1.02) if DAY else (1.12,1.0,0.92))); glow_.append((x,y,s))
    c=P_(x,y); w,h,g_,d=92*s*U,104*s*U,86*s*U,120*s*U; S=side; f=lambda a,b:c+(a*S,b); wl=[tuple(q*k for q in wall) for k in(1.0,0.72,1.28)]; back=0.80
    quad([f(w,0),f(w,-h),f(w+d,-h*back-10*s*U),f(w+d,-14*s*U)],wl[1],ink) # the long side
    for i in range(1,6): t=i/6; stroke([f(w,-h*t),f(w+d,-(14*s*U+(h*back-4*s*U)*t))],2.2*s*U,tuple(q*0.55 for q in wl[1]))
    ap=f(0,-h-g_); bk=f(d*0.92,-(h+g_)*back-14*s*U); ev=f(w+15*s*U,-h+12*s*U); eb=f(w+d+6*s*U,-h*back-2*s*U)
    if chim: q=f(d*0.44,-(h+g_)*0.98); cw,ch=17*s*U,64*s*U; quad([q+(-cw,30*s*U),q+(-cw,-ch),q+(cw,-ch),q+(cw,30*s*U)],(120,92,96),ink); fp([q+(-cw,30*s*U),q+(-cw,-ch),q+(-cw*0.3,-ch),q+(-cw*0.3,30*s*U)],(168,128,118) if chim>1 else (156,140,150)); snowcap(q+(-cw*1.1,-ch),q+(cw*1.1,-ch),11*s*U,3*s*U); smoke.append([float(q[0]/W),float((q[1]-ch)/H),s]) if chim>1 else None
    quad([ap,bk,eb,ev],SN[1],ink); fp([ap,bk,up(bk,eb,0.30),up(ap,ev,0.36)],SN[0]); fp([up(ap,ev,0.80),up(bk,eb,0.80),eb,ev],SN[2])
    quad([f(-w,0),f(-w,-h),ap,f(w,-h),f(w,0)],wl[0],ink); fp([f(-w,0),f(-w,-h),f(-w*0.72,-h-g_*0.28),f(-w*0.72,0)],wl[2])
    for i in range(1,11): yy=-(h+g_)*i/11.5; hw=w if -yy<h else w*(1-(-yy-h)/g_); stroke([f(-hw*0.97,yy),f(hw*0.97,yy)],2.4*s*U,tuple(q*0.62 for q in wall))
    for sx in(-1,1): quad([f(sx*w*0.99,2*s*U),f(sx*w*0.99,-h),f(sx*w*0.86,-h),f(sx*w*0.86,2*s*U)],wl[1],1.6)
    def win(a,b,ww,wh): # frosted panes; one house has a light on
        q=f(a,b); quad([q+(-ww-5*s*U,wh+5*s*U),q+(-ww-5*s*U,-wh-5*s*U),q+(ww+5*s*U,-wh-5*s*U),q+(ww+5*s*U,wh+5*s*U)],wl[1],2.2); fp([q+(-ww,wh),q+(-ww,-wh),q+(ww,-wh),q+(ww,wh)],(255,190,88) if warm else (30,46,92)); fp([q+(-ww,wh),q+(-ww,-wh*0.2),q+(-ww*0.1,wh)],(255,226,150) if warm else (120,164,220)); fp([q+(ww,-wh),q+(ww,wh*0.1),q+(ww*0.15,-wh)],(255,214,128) if warm else (84,124,190)); stroke([q+(0,-wh),q+(0,wh)],5*s*U,INK); stroke([q+(-ww,0),q+(ww,0)],5*s*U,INK); snowcap(q+(-ww-9*s*U,wh+7*s*U),q+(ww+9*s*U,wh+7*s*U),7*s*U,2*s*U); warm and info['caps'].append([float(q[0]/W),float(q[1]/H),float(ww*1.3/W)])
    win(0,-h-g_*0.30,15*s*U,17*s*U)
    if door: q=f(-w*0.36,0); dw,dh=25*s*U,74*s*U; quad([q+(-dw,0),q+(-dw,-dh),q+(dw,-dh),q+(dw,0)],tuple(k_*0.50 for k_ in wall),2.6); [stroke([q+(k_*dw,-dh),q+(k_*dw,0)],2*s*U,INK) for k_ in(-0.35,0.35)]; r_=np.linspace(0,6.28,14); fp(q+(dw*0.62,-dh*0.45)+np.c_[np.cos(r_),np.sin(r_)]*4*s*U,(214,190,120)); win(w*0.50,-h*0.52,18*s*U,20*s*U)
    else: win(-w*0.42,-h*0.50,19*s*U,21*s*U); win(w*0.42,-h*0.50,19*s*U,21*s*U)
    icicles(f(w+14*s*U,-h+15*s*U),eb+(0,4*s*U),9,34*s*U)
    for sx in(-1,1): e=f(sx*(w+17*s*U),-h+17*s*U); (sx*S>0 or 1) and snowcap(ap+(0,-2*s*U),e,24*s*U,9*s*U); icicles(up(ap,e,0.35)+(0,8*s*U),e+(0,4*s*U),5,26*s*U)
    return f
# ---- people, stopped
def frozen(x,y,s,kind):
    c=P_(x,y); s*=U; f=lambda a,b:c+(a*s,b*s); q=np.linspace(0,6.28,26); COAT,DARK,SKIN,HAT={'well':((92,84,128),(62,58,98),(206,186,196),(120,76,92)),'door':((112,92,136),(78,64,106),(214,192,204),(150,104,120)),'boy':((92,116,146),(62,84,118),(214,192,200),(164,92,96))}[kind]; b=0.72 if kind=='boy' else 1
    ell=lambda a,d,r,t,col:fp(f(a,d)+np.c_[np.cos(q)*r,np.sin(q)*t]*s,col)
    for sx in(-1,1): fp([f(sx*9*b-6*b,0),f(sx*9*b-5*b,-34*b),f(sx*9*b+6*b,-34*b),f(sx*9*b+7*b,0)],(48,46,82))
    body=[(-20,-26),(-22,-60),(-15,-86),(15,-86),(22,-60),(21,-26)]; fp([f(a*b*1.12,d*b-1) for a,d in body],INK); fp([f(a*b,d*b) for a,d in body],COAT); fp([f(a*b,d*b) for a,d in((4,-26),(6,-84),(15,-86),(22,-60),(21,-26))],DARK)
    arms={'well':[((-15,-80),(-30,-62),(-44,-70)),((15,-80),(6,-58),(-38,-60))],'door':[((-15,-80),(-28,-58),(-18,-40)),((15,-80),(32,-70),(38,-92))],'boy':[((-15,-80),(-34,-92),(-40,-122)),((15,-80),(26,-58),(24,-36))]}[kind]
    for a,m,e in arms: L=bez(f(a[0]*b,a[1]*b),f(m[0]*b,m[1]*b),f(e[0]*b,e[1]*b)); [stroke(np.r_[L[:1],L,L[-1:]],w_*b*s,col) for w_,col in((19,INK),(14,COAT))]; ell(e[0]*b,e[1]*b,6*b,6*b,SKIN)
    ell(0,-101*b,15.6*b,17*b,INK); ell(0,-101*b,13.4*b,15*b,SKIN); fp([f(a*b,d*b) for a,d in((-15,-104),(-13,-118),(0,-125),(13,-118),(15,-104))],HAT); ell(0,-126*b,5*b,5*b,SN[0]); [stroke([f(k*5*b-2*b,-99*b),f(k*5*b+2*b,-99*b)],2.4*s,INK) for k in(-1,1)]; stroke(bez(f(-5*b,-93*b),f(0,-90*b),f(5*b,-93*b)),2.2*s,INK)
    if kind!='boy': fp([f(a*b,d*b) for a,d in((-14,-90),(14,-90),(16,-80),(-16,-80))],HAT)
    if DAY: drift(x-0.004,y+0.004*s/U,70*s/W,8*s/H); return
    # the ice: a clear block with flat faces, whatever is inside it showing through
    hh=150*b if kind!='boy' else 134*b; ww=(56 if kind!='door' else 50)*b; ox=-10*b if kind=='well' else 3*b if kind=='door' else -7*b; B=np.array([f(ox+a*ww,d*hh) for a,d in((-0.92,0.02),(-1,-0.60),(-0.66,-0.97),(-0.10,-1.05),(0.62,-0.96),(0.98,-0.55),(0.90,0.02))]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(B*8).astype(np.int32)],255,cv2.LINE_AA,3); m=(m.astype(np.float32)/255)[...,None]; im[:]=im*(1-0.40*m)+np.array((150,206,250),np.float32)*0.40*m
    cl=np.r_[B,B[:1]]; [stroke(np.array([cl[i],up(cl[i],cl[i+1],0.5),cl[i+1]]),4.6*s,INK) for i in range(len(B))]
    a_=[B[1],B[2],up(B[2],B[3],0.4),up(B[0],B[6],0.24)+(0,-hh*0.30*s)]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(a_)*8).astype(np.int32)],255,cv2.LINE_AA,3); m=(m.astype(np.float32)/255)[...,None]; im[:]=im*(1-0.42*m)+np.array((236,248,255),np.float32)*0.42*m; stroke([B[4]+(-7*s,12*s),up(B[4],B[5],0.7)+(-9*s,4*s)],4*s,(246,252,255)); stroke([B[5]+(-9*s,22*s),B[6]+(-10*s,-26*s)],3*s,(214,236,255)); drift(x+ox*s/W,y+0.006*s/U,ww*2.5*s/W,20*s/H)
def well(x,y,s):
    c=P_(x,y); s*=U; f=lambda a,b:c+(a*s,b*s)
    for sx in(-1,1): quad([f(sx*38-5,-30),f(sx*38-5,-128),f(sx*38+5,-128),f(sx*38+5,-30)],(96,70,84),2.6)
    quad([f(-40,-104),f(-40,-112),f(40,-112),f(40,-104)],(124,92,100),2.2); quad([f(-54,-122),f(0,-160),f(54,-122),f(44,-116),f(-44,-116)],(110,80,92),2.8); snowcap(f(0,-158),f(-58,-119),15*s,5*s); snowcap(f(0,-158),f(58,-119),15*s,5*s); stroke([f(4,-104),f(4,-62)],3*s,INK); quad([f(-8,-62),f(-5,-42),f(13,-42),f(16,-62)],(134,104,108),2.2)
    quad([f(-46,0),f(-48,-38),f(48,-38),f(46,0)],(112,124,162),3); q=np.linspace(0,6.28,30); fp(f(0,-38)+np.c_[np.cos(q)*50*s,np.sin(q)*11*s],INK); fp(f(0,-38)+np.c_[np.cos(q)*46*s,np.sin(q)*8.4*s],(24,34,70))
    for r_ in range(2):
        for k in range(4+r_%2): a=-42+k*22-(r_%2)*8; quad([f(max(-44,a),-3-r_*17),f(max(-44,a),-17-r_*17),f(min(44,a+19),-17-r_*17),f(min(44,a+19),-3-r_*17)],((138,150,188),(124,138,178),(152,164,200))[(k+r_)%3],1.4)
    drift(x,y+0.007*s/U,118*s/W,17*s/H)
def coat(x,y,s,col,rab=0): # a winter coat, hung up by its shoulders
    c=P_(x,y); s*=U; f=lambda a,b:c+(a*s,b*s); D_=tuple(k*0.68 for k in col)
    for sx in(-1,1): quad([f(sx*13,2),f(sx*30,40),f(sx*21,45),f(sx*10,20)],D_ if sx>0 else col,2.4); quad([f(sx*31,38),f(sx*32,46),f(sx*20,51),f(sx*20,43)],SN[0],1.8)
    quad([f(-14,0),f(-20,62),f(20,62),f(14,0)],col,2.8); fp([f(4,0),f(5,62),f(20,62),f(14,0)],D_); quad([f(-21,58),f(-21,68),f(21,68),f(21,58)],SN[0],2); quad([f(-13,-5),f(-15,7),f(15,7),f(13,-5)],SN[0],2); [fp(f(0,16+k*14)+np.c_[np.cos(q:=np.linspace(0,6.28,10)),np.sin(q)]*2.6*s,(240,214,130)) for k in range(3)]
# ---- the street, from far to near
house(0.545,G0+0.020,0.50,-1,(124,82,86),warm=1,door=1,chim=2,ink=2.0)
house(0.385,G0+0.034,0.62,1,(94,84,122),door=0,chim=1,ink=2.2) if 0 else None
house(0.225,G0+0.062,0.92,1,(100,82,116),door=1,chim=1); house(0.795,G0+0.070,0.98,-1,(88,92,134),door=0,chim=1)
mist(G0+0.050,0.040,(255,226,204) if DAY else (176,206,238),0.32)
frozen(0.330,G0+0.108,0.86,'door'); drift(0.68,G0+0.090,0.20,0.022)
# the fence, and the washing on it
for k,x0 in enumerate(np.linspace(0.655,1.03,8)): c=P_(x0,G0+0.150+0.012*(k%2)*0.3); s=1.05*U; quad([c+(-6*s,0),c+(-6*s,-74*s),c+(0,-84*s),c+(6*s,-74*s),c+(6*s,0)],(100,80,104),2.4); snowcap(c+(-8*s,-78*s),c+(8*s,-78*s),8*s,2*s)
for yy in(0.110,0.130): stroke([P_(0.645,G0+yy),P_(0.84,G0+yy+0.004),P_(1.04,G0+yy)],12*U,INK); stroke([P_(0.645,G0+yy),P_(0.84,G0+yy+0.004),P_(1.04,G0+yy)],8*U,(124,98,116))
coat(0.735,G0+0.104,1.12,(150,70,84)); coat(0.835,G0+0.106,0.80,(214,160,84)); coat(0.935,G0+0.104,1.16,(66,96,150))
house(-0.015,G0+0.215,1.75,1,(82,74,112),door=1); house(1.05,G0+0.300,1.55,-1,(76,80,120),door=0)
well(0.215,G0+0.252,1.42); frozen(0.350,G0+0.262,1.22,'well'); frozen(0.700,G0+0.330,1.30,'boy')
drift(0.02,0.80,0.44,0.050); drift(0.99,0.83,0.40,0.052); drift(0.10,0.985,0.60,0.060); drift(0.93,1.00,0.56,0.062)
for k in range(9): # their own footprints, coming up the street
    for sx in(-1,1): y=0.965-k*0.047; f_=(y-G0)/(1-G0); c=P_(0.505+sx*0.022*f_+0.012*math.sin(k*1.3),y+0.012*(sx>0)); a=np.linspace(0,6.28,14); r_=(2+13*f_)*U; fp(c+np.c_[np.cos(a)*r_*0.62,np.sin(a)*r_],(110,140,204)); fp(c+np.c_[np.cos(a)*r_*0.46,np.sin(a)*r_*0.74]+(0,r_*0.16),(86,114,184))
# warm light from the last window, lying on the snow
for x_,y_,s_ in glow_: c=P_(min(0.95,max(0.05,x_)),y_); m=np.exp(-((Xp-c[0])/(190*s_*U))**2-((Yp-c[1]-40*s_*U)/(70*s_*U))**2)[...,None]; im=im*(1-0.16*m)+np.array((150,84,20),np.float32)*m*0.85
c=P_(0.545,G0+0.020); m=np.exp(-((Xp-c[0])/(150*U))**2-((Yp-c[1]-34*U)/(48*U))**2)[...,None]*0.50*(not OUT_); im=im*(1-m)+np.array((255,186,96),np.float32)*m
vg=1-0.42*np.clip(np.hypot((u-0.5)/0.74,(v-0.52)/0.72)-0.46,0,1); im=im*(1-(1-vg)*(0.35 if DAY else 1))[...,None]*np.array((1.0,0.985,0.96) if DAY else (0.86,0.92,1.0),np.float32); a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); info['smoke']=smoke; json.dump(info,open(out+'.json','w')); print(json.dumps({'caps':info['caps'],'smoke':smoke}))
