# The Empty Den in ink: a hollow under a great oak, moonlight down the hole, a stump for a throne, seven beds of leaves and the wall where Mother Dusk counts. den.py den out.png
# den.py scratch out.png draws that wall close up, without its last row: js/living.js scratches it in, one mark at a time. Also writes out.png.json.
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0]) # the brush, the leaves and the boughs of the wood
E=[np.array(c,np.float32) for c in((17,13,31),(31,24,50),(49,39,75),(72,60,106),(104,92,146),(150,142,198))]; Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H
def noise(a,b,s=0): n=cv2.resize(G(np.random.default_rng(s).normal(size=(H//16+2,W//16+2)),(a,b)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); return n/n.std()
def bands(L,pal=E,w=0.10): # flat tones with soft, wandering edges
    o=np.ones((H,W,3),np.float32)*pal[0]
    for i,c in enumerate(pal[1:]): m=np.clip((L-(i+0.5))/w+0.5,0,1)[...,None]; o=o*(1-m)+c*m
    return o
BRK=((24,16,38),(46,33,62),(104,86,138)); DARK=((9,7,20),(18,13,34),(52,46,92)); PALB=((38,27,56),(72,55,92),(142,124,176))
def cat(P,n=14):
    P=[np.array(q,float) for q in P]; Q=[P[0]]+P+[P[-1]]; o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): o.append(0.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
def root(P,w0,w1,pal,ink=3.0,bark=1.0,knots=0): # a great root, lit from the side the moon is on
    C=cat([(x*W,y*H) for x,y in P]); n=len(C); t=np.linspace(0,1,n); g=np.gradient(C,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]; wd=(w0+(w1-w0)*t**0.8)*W/2*(1+0.07*np.interp(t,np.linspace(0,1,12),rs.normal(size=12))); at=lambda a,b:np.array((np.interp(a,t,C[:,0])+np.interp(a,t,m[:,0]*wd)*b,np.interp(a,t,C[:,1])+np.interp(a,t,m[:,1]*wd)*b)); w2=wd[:,None]; k=ink*U
    fp(np.r_[C+m*(w2+k),(C-m*(w2+k))[::-1]],INK); fp(np.r_[C+m*w2,(C-m*w2)[::-1]],pal[1]); lx=np.array((0.5*W,0.30*H)); s=1 if ((lx-C[n//2])@m[n//2])>0 else -1; e=lambda b,z:C+m*w2*s*(b+z*np.interp(t,np.linspace(0,1,20),rs.normal(size=20)))[:,None]; fp(np.r_[C-m*w2*s,e(-0.34,0.10)[::-1]],pal[0]); fp(np.r_[C+m*w2*s,e(0.66,0.09)[::-1]],pal[2])
    L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum()
    for _ in range(int(bark*L/(9*U)*max(0.5,w0*W/(60*U)))): a=rs.uniform(0,0.95); b=rs.uniform(-0.9,0.9); q=np.linspace(a,min(1,a+rs.uniform(18,70)*U/L),7); stroke(np.array([at(z,np.clip(b+0.06*math.sin(z*50+b*9),-0.95,0.95)) for z in q]),rs.uniform(1.2,4.2)*U,pal[2] if b*s>0.1 and rs.random()<0.45 else tuple(c*0.5 for c in pal[0]))
    for _ in range(knots): c=at(rs.uniform(0.1,0.85),rs.uniform(-0.4,0.4)); [stroke(c+np.c_[np.cos(a_:=np.linspace(0,5.7,18)+rs.uniform(0,6))*w0*W*r_,np.sin(a_)*w0*W*r_*0.8],3*U,INK) for r_ in (0.07,0.13)]
def shroom(x,y,s):
    stroke([(x,y),(x+s*0.05,y-s*0.5),(x,y-s)],s*0.42,INK); stroke([(x,y),(x+s*0.05,y-s*0.5),(x,y-s)],s*0.24,(150,170,214)); th=np.linspace(math.pi,2*math.pi,20); C=np.r_[np.c_[np.cos(th)*s*0.72,np.sin(th)*s*0.60],[(s*0.72,s*0.12),(-s*0.72,s*0.12)]]+(x,y-s*0.85); fp((C-C.mean(0))*1.16+C.mean(0),INK); fp(C,(126,196,226)); fp(np.c_[np.cos(th)*s*0.46,np.sin(th)*s*0.40]+(x-s*0.12,y-s*0.95),(206,244,250)); info['caps'].append([float(x/W),float((y-s*0.9)/H),float(s*0.75/W)])
def stone(x,y,a,b,pal=((50,42,74),(84,74,118),(128,118,170))): th=np.linspace(0,2*math.pi,16)[:-1]; P=np.c_[np.cos(th)*a,np.sin(th)*b]*(1+0.10*rs.normal(size=(15,1))); fp((x,y)+P*(1+2.6*U/min(a,b)),INK); fp((x,y)+P,pal[0]); fp((x,y)+P*(0.88,0.80)+(-a*0.05,-b*0.10),pal[1]); fp((x,y)+P*(0.55,0.36)+(-a*0.14,-b*0.40),pal[2])
def claw(x,y,h,w,lean,c0,c1): # one scratch: a dark cut with a pale lip
    P=np.array([(x+lean*h*(z-0.5)+0.10*w*math.sin(z*7+x),y+h*(z-0.5)) for z in np.linspace(0,1,12)]); stroke(P+(w*0.42,w*0.22),w*1.25,c1); stroke(P,w,c0)
if MODE=='den':
    HX,HY,HR=0.5,0.262,0.118; far=np.hypot((u-HX),(v-HY)*H/W); shaft=np.clip(1-np.abs(u-0.5-0.03*(v-HY))/(0.10+0.42*np.clip(v-HY,0,1)),0,1)*np.exp(-np.clip(v-HY,0,1)*1.5)*(v>HY)
    edge=GY+0.17*np.abs((u-0.5)/0.5)**2.3+0.006*np.sin(u*31)+0.004*np.sin(u*77); L=4.0*np.exp(-(far/0.30)**1.3)+1.05*shaft+0.62+0.30*noise(1.6,2.4,3)+0.16*noise(0.5,0.9,4)-1.1*np.clip(np.abs(u-0.5)-0.30,0,1)*2.6; im=np.ascontiguousarray(bands(L)); im0=im.copy()
    for _ in range(150): # stones and bits of old root in the earth
        x,y=rs.uniform(0,1),rs.uniform(0,0.62); 
        if math.hypot(x-HX,(y-HY)*H/W)<0.17 or y>GY+0.17*abs((x-0.5)/0.5)**2.3-0.012: continue
        k=float(np.clip(L[int(y*H),int(x*W)]/3.2,0.12,1)); s=rs.uniform(5,17)*U; pal=tuple(tuple(c*(0.35+0.75*k) for c in q) for q in((58,48,86),(92,80,130),(140,130,186))); stone(x*W,y*H,s,s*rs.uniform(0.55,0.85),pal) if rs.random()<0.62 else stroke(bez((x*W,y*H),(x*W+rs.normal()*30*U,y*H+20*U),(x*W+rs.normal()*50*U,y*H+rs.uniform(20,60)*U)),rs.uniform(2,5)*U,pal[1])
    th=np.linspace(0,2*math.pi,90)[:-1]; r=1+0.045*np.sin(th*3+1)+0.035*np.sin(th*7)+0.02*rs.normal(size=89); O=np.c_[np.cos(th)*HR*W*1.06*r,np.sin(th)*HR*W*0.98*r]+(HX*W,HY*H); c0=np.array((HX*W,HY*H)) # the way in, and the night outside
    fp(c0+(O-c0)*1.21,INK); fp(c0+(O-c0)*1.17,E[4]); fp(c0+(O-c0)*1.17+(0,7*U),E[3]); fp(c0+(O-c0)*1.05,INK); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(O*8).astype(np.int32)],255,cv2.LINE_AA,3); m=(m/255.0).astype(np.float32); sky=mix((92,112,200),(214,226,255),np.exp(-(((u-0.515)/0.06)**2+((v-0.225)/0.05)**2))); keep=im.copy(); im=np.ascontiguousarray(sky.astype(np.float32))
    for x in(0.405,0.437,0.468,0.548,0.580,0.606): tree(x,0.345,rs.uniform(0.006,0.011),((44,52,112),(56,66,132),(96,112,190)),0,0,0,5,rs.normal()*0.03,0.10)
    for _ in range(30): b=np.array((rs.uniform(0.39,0.61)*W,(HY+0.080+rs.uniform(0,0.02))*H)); stroke(bez(b,b+(rs.normal()*5*U,-14*U),b+(rs.normal()*14*U,-rs.uniform(16,34)*U)),4*U,(40,46,100))
    im=np.ascontiguousarray(keep*(1-m[...,None])+im*m[...,None]); [leaf(c0+(O[i]-c0)*rs.uniform(0.98,1.10),rs.uniform(0.6,2.4),rs.uniform(13,24)*U,RUST[rs.integers(4)],1.4*U) for i in rs.integers(0,89,22)]
    g=np.clip((v-edge)*H/(5*U)+0.5,0,1)[...,None]; pool=np.exp(-((u-0.5)/0.24)**2-((v-0.60)/0.13)**2); Lf=1.25+2.35*pool+0.22*noise(0.7,2.6,8)+0.12*noise(0.4,0.8,9)-1.5*np.clip(v-0.70,0,1)*1.7-1.2*np.clip(np.abs(u-0.5)-0.30,0,1)*2.0; im=np.ascontiguousarray((im*(1-g)+bands(Lf,E)*g).astype(np.float32)); xs_=np.linspace(-0.02,1.02,160); yb=GY+0.17*np.abs((xs_-0.5)/0.5)**2.3+0.006*np.sin(xs_*31)+0.004*np.sin(xs_*77); stroke(np.c_[xs_*W,yb*H],5*U,INK)
    for _ in range(330): # what gathers on a floor
        y=rs.uniform(GY+0.02,1); x=rs.uniform(0,1)
        if y<GY+0.17*abs((x-0.5)/0.5)**2.3+0.012: continue
        s=(0.35+1.5*(y-GY))*U; k=rs.random(); k<0.30 and stone(x*W,y*H,rs.uniform(5,14)*s,rs.uniform(3,6)*s,((40,33,64),(62,53,92),(98,88,138))); 0.30<k<0.78 and leaf((x*W,y*H),rs.uniform(0,6.3),rs.uniform(11,20)*s,RUST[rs.integers(4)],1.3*s); k>0.78 and stroke(bez((x*W,y*H),(x*W+12*s,y*H-3*s),(x*W+rs.uniform(18,46)*s,y*H+rs.normal()*7*s)),3.4*s,(58,42,66))
    # the wall that counts: rows of seven, neat as stitches
    wx,wy=0.778,0.322; pw_=np.exp(-(np.abs((u-wx)/0.125)**3.2+np.abs((v-wy)/0.104)**3.2)); im=np.ascontiguousarray((im*(1-np.clip(pw_*1.5+0.16*noise(0.9,1.4,6)*(pw_>0.08)-0.35,0,1)[...,None]*0.75)+E[3]*np.clip(pw_*1.5+0.16*noise(0.9,1.4,6)*(pw_>0.08)-0.35,0,1)[...,None]*0.75).astype(np.float32)); info['wall']=[wx,wy,0.118,0.098] # worn smooth, where a big paw has leaned night after night
    for r_ in range(8):
        for c in range(7): k=0.35+0.65*r_/7; claw((wx-0.076+c*0.0255+0.0034*rs.normal())*W,(wy-0.074+r_*0.0205+0.0016*rs.normal())*H,0.0150*H*(1+0.16*rs.normal()),(2.6+1.2*k)*U,-0.24+0.10*rs.normal(),tuple(E[4]*(1-k)+np.array((226,220,255))*k),(24,17,42))
    # great roots holding the roof up
    root([(0.36,-0.05),(0.335,0.06),(0.30,0.15),(0.31,0.27),(0.26,0.40),(0.205,0.535)],0.090,0.045,BRK,3.2,1,2); root([(0.66,-0.05),(0.655,0.05),(0.70,0.13),(0.655,0.215),(0.645,0.33),(0.665,0.475)],0.074,0.026,BRK,3.2,1,1); root([(0.43,-0.04),(0.45,0.05),(0.40,0.12),(0.39,0.20),(0.355,0.30)],0.050,0.012,BRK,2.8); root([(0.58,-0.04),(0.55,0.06),(0.60,0.12),(0.625,0.19)],0.044,0.010,BRK,2.8)
    for x,l,w in((0.47,0.10,0.012),(0.52,0.07,0.010),(0.555,0.12,0.009),(0.24,0.17,0.014),(0.80,0.12,0.013),(0.74,0.08,0.010),(0.16,0.13,0.011),(0.88,0.18,0.012)): z=rs.normal(size=4)*0.012; root([(x,-0.02),(x+z[0],l*0.35),(x+z[1],l*0.7),(x+z[2],l)],w,0.002,BRK,2.0,0.6)
    # the throne: a stump, with two roots for arms and a cushion of leaves
    tx,ty=0.5,0.505; a=0.098*W; WD=((50,32,54),(98,66,84),(166,122,124)); hs=[]; X_=np.linspace(-0.082,0.082,12) # what the lightning left of a tree
    for i,x in enumerate((X_[1:]+X_[:-1])/2): h_=0.060+0.082*math.exp(-(x/0.040)**2)+0.018*rs.normal()*(abs(x)<0.07); hs.append((x,h_))
    back=[(tx-0.082,ty+0.01)]+[q for (x,h_),x0,x1 in zip(hs,X_[:-1],X_[1:]) for q in((tx+x0,ty-h_*0.66),(tx+x+0.003*rs.normal(),ty-h_))]+[(tx+0.082,ty-hs[-1][1]*0.66),(tx+0.082,ty+0.01)]; back=np.array(back)*(W,H); bc=back.mean(0); fp((back-bc)*(1.075,1.05)+bc,INK); fp(back,WD[1])
    for (x,h_),x0,x1 in zip(hs,X_[:-1],X_[1:]): L0,L1,Tp=np.array((tx+x0,ty))*(W,H),np.array((tx+x1,ty))*(W,H),np.array((tx+x,ty-h_))*(W,H); fp(np.array([L0,(L0*0.34+Tp*0.66),Tp,(L0*0.62+L1*0.38)]),WD[2] if x<0.02 else WD[1]); fp(np.array([L1,L1*0.34+Tp*0.66,Tp,(L0*0.30+L1*0.70)]),WD[0]); stroke(np.linspace(L1+(0,-6*U),Tp,9),3.0*U,INK); [stroke(bez(L0+(L1-L0)*q+(0,-4*U),L0+(L1-L0)*q+(rs.normal()*3*U,-h_*H*0.35),L0+(L1-L0)*q+(rs.normal()*3*U,-h_*H*rs.uniform(0.45,0.75))),rs.uniform(1.4,3)*U,WD[0]) for q in(0.3,0.55,0.78)]; stroke(np.linspace(Tp,L0*0.30+Tp*0.70,6),3.2*U,(176,190,255))
    im=np.ascontiguousarray((im*(1-(np.exp(-((v-ty)/0.030)**2)*(np.abs(u-tx)<0.082)*(v<ty+0.01))[...,None]*0.62)).astype(np.float32))
    [root([(tx+s*0.084,ty+0.050),(tx+s*0.117,ty+0.004),(tx+s*0.119,ty-0.046),(tx+s*0.103,ty-0.078),(tx+s*0.112,ty-0.104),(tx+s*0.134,ty-0.098)],0.040,0.012,WD,2.8,1.2) for s in(-1,1)]
    for x in(-0.088,0.090,-0.050,0.052,0.0): root([(tx+x*0.95,ty+0.050),(tx+x*1.16,ty+0.080),(tx+x*1.55+0.004*rs.normal(),ty+0.098-abs(x)*0.10)],0.034,0.004,WD,2.6,1)
    side=np.r_[np.c_[np.linspace(-1,1,20)*a,np.zeros(20)],np.c_[np.linspace(1.08,-1.08,20)*a,0.066*H+0.012*H*np.sqrt(1-np.linspace(1,-1,20)**2)]]+(tx*W,ty*H); fp((side-side.mean(0))*1.05+side.mean(0),INK); fp(side,WD[1]); fp(np.r_[side[:6],side[-6:]],WD[2]); fp(np.r_[side[14:20],side[20:26]],WD[0])
    for x in np.linspace(-0.092,0.092,34)+rs.normal(size=34)*0.003: z=rs.uniform(0.010,0.036); l=rs.uniform(0.014,0.040); stroke(bez(((tx+x)*W,(ty+z)*H),((tx+x*1.03+0.002*rs.normal())*W,(ty+z+l*0.5)*H),((tx+x*1.06)*W,(ty+min(0.070,z+l))*H)),rs.uniform(1.8,4.6)*U,WD[0] if rs.random()<0.7 else WD[2])
    top=np.c_[np.cos(th)*a*1.03,np.sin(th)*a*0.27]+(tx*W,ty*H); fp((top-top.mean(0))*1.05+top.mean(0),INK); fp(top,(196,160,150)); [stroke(top.mean(0)+(top-top.mean(0))*z,2.2*U,(120,86,100)) for z in(0.80,0.55,0.30)]; [leaf((tx*W+rs.normal()*a*0.42,ty*H+rs.normal()*a*0.08),rs.uniform(-0.6,3.7),rs.uniform(26,42)*U,((206,98,44),(170,66,42),(232,146,62),(120,52,66))[rs.integers(4)],1.8*U) for _ in range(26)]
    def bed(x,y,s,n=60): # a nest of leaves with a hollow in the middle
        fp(np.c_[np.cos(th)*s*1.12,np.sin(th)*s*0.40]+(x*W,y*H+s*0.06),(10,8,20)); L=[(rs.uniform(0,6.28),rs.uniform(0.62,1.05)) for _ in range(n)]
        for a_,r_ in sorted(L,key=lambda z:math.sin(z[0])*z[1]): p=(x*W+math.cos(a_)*s*r_,y*H+math.sin(a_)*s*0.36*r_-s*0.10); leaf(p,a_+rs.normal()*0.9+1.2,rs.uniform(0.30,0.44)*s,((150,74,50),(118,52,50),(176,112,62),(84,48,72),(70,60,112))[rs.integers(5)],1.5*U)
        fp(np.c_[np.cos(th)*s*0.56,np.sin(th)*s*0.17]+(x*W,y*H-s*0.03),(22,15,32))
    for x,y,s in((0.165,0.640,0.070),(0.315,0.560,0.052),(0.840,0.650,0.072),(0.690,0.565,0.054),(0.085,0.775,0.088),(0.915,0.790,0.090),(0.270,0.735,0.060)): bed(x,y,s*W)
    for x,y,n,s in((0.215,0.505,3,17),(0.735,0.50,3,16),(0.035,0.66,4,25),(0.965,0.655,3,26),(0.375,0.465,2,11),(0.625,0.470,2,11),(0.80,0.735,2,19)): [shroom((x+(i-n/2)*0.018)*W,(y+0.010*(i%2)+rs.uniform(0,0.006))*H,U*s*rs.uniform(0.75,1.15)) for i in sorted(range(n),key=lambda i:i%2)]
    for i in range(9): a_=rs.normal()*0.35+0.15; c=np.array((0.655*W+rs.normal()*14*U,0.835*H+rs.normal()*8*U)); d_=np.array((math.cos(a_),math.sin(a_)*0.5))*rs.uniform(46,74)*U; stroke(np.linspace(c-d_,c+d_,8),13*U,INK); stroke(np.linspace(c-d_,c+d_,8),8.5*U,PALB[1]); stroke(np.linspace(c-d_*0.8,c+d_*0.8,8)-(0,2*U),2.4*U,PALB[2]) # sticks, for making friends out of
    b=np.array((0.765*W,0.850*H)); [stroke(b+np.c_[np.cos(z:=np.linspace(0,6.1,24)+i)*(15-1.2*i)*U,np.sin(z)*(9-0.6*i)*U],4.4*U,(30,22,40) if i==0 else ((214,188,140),(170,142,112))[i%2]) for i in range(6)]; stroke(bez(b+(10*U,6*U),b+(40*U,24*U),b+(70*U,4*U)),3.2*U,(214,188,140))
    root([(-0.06,-0.03),(0.03,0.14),(0.055,0.33),(0.015,0.52),(0.06,0.70),(-0.04,0.90)],0.130,0.085,DARK,4,1,2); root([(1.06,-0.03),(0.955,0.12),(0.975,0.30),(0.935,0.47),(0.985,0.66),(1.05,0.86)],0.120,0.080,DARK,4,1,2); root([(-0.04,0.02),(0.16,0.035),(0.33,-0.015),(0.52,0.025),(0.72,-0.01),(1.04,0.05)],0.085,0.070,DARK,4,1,2)
    im=np.ascontiguousarray(im.astype(np.float32)); a=(np.clip(shaft*1.25-0.12,0,1)*0.20*np.clip((v-HY)/0.09,0,1))[...,None]; im=im+(np.array((150,170,255),np.float32)-im*0.4)*a; vg=1-0.62*np.clip(np.hypot((u-0.5)/0.72,(v-0.46)/0.70)-0.42,0,1)[...,None]; im=im*vg+cv2.GaussianBlur(im,(0,0),16*K)*0.13
else: # the wall close up
    L=2.5+0.9*np.exp(-((u-0.42)/0.42)**2-((v-0.45)/0.40)**2)*1.6+0.30*noise(1.6,2.4,3)+0.16*noise(0.5,0.9,4)-1.6*np.clip(np.hypot(u-0.5,v-0.5)-0.40,0,1)*3; im=np.ascontiguousarray(bands(L-0.55))
    for _ in range(46):
        x,y=rs.uniform(0,1),rs.uniform(0,1)
        if 0.13<x<0.87 and 0.10<y<0.90: continue
        s=rs.uniform(16,44)*U; stone(x*W,y*H,s,s*rs.uniform(0.55,0.8))
    for _ in range(170): x,y=rs.uniform(0,1),rs.uniform(0,1); q=rs.uniform(0,6.28); l=rs.uniform(12,50)*U; stroke(bez((x*W,y*H),(x*W+math.cos(q)*l*0.5+rs.normal()*5*U,y*H+math.sin(q)*l*0.3),(x*W+math.cos(q)*l,y*H+math.sin(q)*l*0.6)),rs.uniform(1.4,3.4)*U,E[1] if rs.random()<0.6 else E[4])
    root([(-0.05,-0.02),(0.045,0.20),(0.02,0.45),(0.075,0.70),(0.02,1.05)],0.13,0.10,BRK,4,1,2); root([(1.05,-0.03),(0.965,0.22),(0.99,0.48),(0.94,0.76),(1.0,1.05)],0.12,0.10,BRK,4,1,2); info['rows']=[]
    for r_ in range(8): # the oldest rows are worn, the newest are sharp; the eighth is the one that has not been counted yet
        y=0.135+r_*0.098; old=1-r_/7; X_=[]
        for c in range(7):
            x=0.215+c*0.095+0.006*rs.normal(); X_.append([x,y+0.004*rs.normal()])
            if r_<7: k=0.30+0.70*(1-old); claw(x*W,X_[-1][1]*H,0.066*H*(1+0.08*rs.normal()),(7+6*(1-old))*U,-0.20,tuple(E[4]*(1-k)+np.array((244,238,255))*k),tuple(E[2]*(1-k)+np.array((20,13,34))*k))
        info['rows'].append(X_)
    vg=1-0.55*np.clip(np.hypot((u-0.5)/0.75,(v-0.5)/0.75)-0.45,0,1)[...,None]; im=im*vg+cv2.GaussianBlur(im.astype(np.float32),(0,0),12*K)*0.10
im=cv2.resize(im.clip(0,255).astype(np.float32),(W0,H0),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)[...,::-1]; cv2.imwrite(out,im); json.dump(info,open(out+'.json','w')); print(MODE,W0,H0,{k:len(v) for k,v in info.items()})
