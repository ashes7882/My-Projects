# The hunters' camp: a clearing with every shadow burnt out of it. Rows of lamps made of river ice and lightning, white tents, ice sawn into blocks, sledge tracks, and a small cage. camp.py den out.png [seed] [after]   after: the lamps have burst, the cage is open, and the night is only a night again
# Also writes out.png.json: where the lamps are, so that js/scene.js can make them flicker.
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0])
AFTER='after' in sys.argv; Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; G0=0.400; FAR,MID,NEAR=((74,86,140),(92,106,164),(142,160,214)),((40,48,96),(58,68,126),(120,140,204)),((16,19,46),(30,36,78),(96,116,184)); SIL,SIH,SID=(150,160,184),(228,236,248),(84,92,122)
g=np.exp(-((u-0.5)/0.42)**2-((v-G0)/0.17)**2); im=np.ascontiguousarray(mix((12,15,38),(150,176,232),np.clip(sm(0,G0,v)*0.30+g*(0.42 if AFTER else 0.78),0,1)).astype(np.float32))
for _ in range(260 if AFTER else 90): x_,y_=rs.uniform(0,1),rs.uniform(0,0.26); r_=rs.uniform(0.6,2.0)*U; fp(np.array((x_*W,y_*H))+np.c_[np.cos(q:=np.linspace(0,6.28,8)),np.sin(q)]*r_,(170,190,240))
for x in np.r_[np.linspace(-0.02,0.34,8),np.linspace(0.66,1.02,8)]+rs.normal(size=16)*0.012: tree(x,G0+0.004,rs.uniform(0.010,0.017),FAR,0,0,0,4)
mist(G0-0.02,0.08,(176,198,246),0.55)
for x in (-0.01,0.10,0.21,0.80,0.91,1.02): tree(x+rs.normal()*0.01,G0+rs.uniform(0.014,0.028),rs.uniform(0.020,0.030),MID,0,0,0,5)
mist(G0,0.05,(180,202,248),0.45)
# the ground: snow, trodden flat, with the light lying on it like paint
top_=G0+0.012+0.006*np.sin(u*9+1)+0.003*np.sin(u*31); gnd=np.clip((v-top_)*H/2+0.5,0,1)[...,None]; near=np.clip((v-G0)/(1-G0),0,1); nz=cv2.resize(G(rs.normal(size=(H//16+2,W//16+2)),(2.2,9)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz=(nz-nz.min())/np.ptp(nz); two=G(np.clip((nz-0.50)*50,0,1).astype(np.float32),1.6)[...,None]
lit=np.exp(-((u-0.5)/0.44)**2-((v-0.58)/0.24)**2)[...,None]; snow_=np.array((206,222,250),np.float32)*two+np.array((160,182,230),np.float32)*(1-two); snow_=snow_*(0.56+(0.22 if AFTER else 0.52)*lit)*(1-0.30*near[...,None]**2); im=np.ascontiguousarray((im*(1-gnd)+snow_*gnd).astype(np.float32))
def quad(P,c,w=3.0): P=np.array(P,float); C=P.mean(0); d=P-C; fp(C+d*(1+2.0*w*U/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1)),INK); fp(P,c)
def tent(x,y,w,h): # white canvas, silver poles, a pennant nobody would argue with
    a,b,c=np.array((x-w/2,y))*(W,H),np.array((x+w/2,y))*(W,H),np.array((x,y-h))*(W,H); m=np.array((x-w*0.10,y+0.008))*(W,H); d=np.array((x+w*0.62,y-0.012))*(W,H); quad([a,c,b],(214,224,246)); fp([c,b,(b+c)/2*0.98+a*0.02],(160,176,218)); quad([c,b,d,(d+c)/2+(0.04*W,-0.012*H)],(138,154,204),2.4); fp([m,c+(0,h*H*0.18),m+(w*0.22*W,-0.004*H)],(20,24,54)); stroke([c+(0,4*U),c-(0,26*U)],6*U,INK); stroke([c+(0,4*U),c-(0,24*U)],3*U,SIH); quad([c-(0,26*U),c-(-34*U,18*U),c-(0,10*U)],(232,238,250),2)
    for t in (0.25,0.5,0.75): stroke([c+(a-c)*t*0.2,a+(m-a)*t],1.6*U,(150,164,206))
tent(0.235,G0+0.040,0.20,0.120); tent(0.775,G0+0.044,0.22,0.130)
def lampost(x,y,s): # his lamps: a block of river ice on a silver stand, with somebody else's lightning in it
    c=np.array((x*W,y*H)); s*=U; q=np.linspace(0,2*math.pi,40)
    m=np.exp(-((Xp-c[0])/(150*s))**2-((Yp-c[1])/(34*s))**2)[...,None]*(0.0 if AFTER else 0.75); im[:]=im*(1-m)+np.array((240,247,255),np.float32)*m
    for sx in(-1,1): stroke([c-(0,46*s),c+(sx*30*s,6*s)],11*s,INK); stroke([c-(0,46*s),c+(sx*29*s,4*s)],6*s,SIL)
    stroke([c-(0,196*s),c+(0,4*s)],17*s,INK); stroke([c-(0,196*s),c],10*s,SIL); stroke([c-(2*s,190*s),c-(2*s,8*s)],3.6*s,SIH); [stroke([c-(13*s,h_*s),c-(-13*s,h_*s)],11*s,INK) or stroke([c-(11*s,h_*s),c-(-11*s,h_*s)],6*s,SIH) for h_ in(60,120,190)]
    b=c-(0,196*s); w,h=34*s,84*s
    if AFTER: # nothing left but the teeth of the glass, and a few pieces in the snow
        for a_,l_ in((-0.8,0.50),(-0.35,0.30),(0.1,0.42),(0.5,0.24)): fp(b+np.array([(a_*w-5*s,4*s),(a_*w-4*s,-l_*h-7*s),(a_*w+0.42*w+5*s,4*s)]),INK); fp(b+np.array([(a_*w,0),(a_*w,-l_*h),(a_*w+0.42*w,0)]),(196,220,250))
        for _ in range(7): e_=c+np.array((rs.normal()*60*s,rs.uniform(-4,16)*s)); r_=rs.uniform(5,12)*s; t_=rs.uniform(0,6); z=e_+np.array([(math.cos(t_+k_)*r_,math.sin(t_+k_)*r_*0.6) for k_ in(0,2.2,4.0)]); fp((z-e_)*1.5+e_,INK); fp(z,(206,228,252))
        return
    m=np.exp(-((Xp-b[0])/(120*s))**2-((Yp-(b[1]-h*0.55))/(120*s))**2)[...,None]*0.72; im[:]=im*(1-m)+np.array((214,232,255),np.float32)*m
    P=np.array([(-0.8*w,0),(-w,-h*0.86),(-0.55*w,-h),(0.55*w,-h),(w,-h*0.86),(0.8*w,0)])+b; fp((P-b)*(1.13,1.06)+b+(0,2*s),INK); fp(P,(150,190,246)); fp([P[0],P[1],P[2],b+(-0.3*w,0)],(206,228,255)); fp([b+(0.34*w,0),P[3],P[4],P[5]],(112,156,226)); fp(b+np.array([(-0.3*w,-2*s),(-0.42*w,-h*0.95),(0.38*w,-h*0.95),(0.3*w,-2*s)]),(228,241,255))
    z=np.array([(0,-h*0.96),(-0.18*w,-h*0.70),(0.16*w,-h*0.56),(-0.14*w,-h*0.36),(0.10*w,-h*0.22),(0,-2*s)])+b; stroke(z,15*s,(170,206,255)); stroke(z,8*s,(255,255,255)); T=np.array([(-1.06*w,-h*0.84),(-0.5*w,-h*1.08),(0,-h*1.36),(0.5*w,-h*1.08),(1.06*w,-h*0.84),(0.5*w,-h*0.98),(-0.5*w,-h*0.98)])+b; fp((T-b)*(1.10,1.03)+b,INK); fp(T,SIL); fp([T[0],T[1],T[2],T[6]],SIH); info['caps'].append([float(b[0]/W),float((b[1]-h*0.5)/H),float(26*s/W)])
def blocks(x,y,s,n): # the river, in pieces
    for i in range(n):
        r_=i//3; k=i%3; c=np.array((x*W+(k-1+0.5*(r_%2))*66*s*U,y*H-r_*48*s*U)); w,h,d=31*s*U,46*s*U,20*s*U; F=[c+(-w,0),c+(-w,-h),c+(w,-h),c+(w,0)]; tp=[c+(-w,-h),c+(-w+d,-h-d*0.62),c+(w+d,-h-d*0.62),c+(w,-h)]; sd=[c+(w,0),c+(w,-h),c+(w+d,-h-d*0.62),c+(w+d,-d*0.62)]; quad(F+[c+(w+d,-d*0.62),c+(w+d,-h-d*0.62),c+(-w+d,-h-d*0.62)] if 0 else F,(132,176,236),3); quad(tp,(224,240,255),2.4); quad(sd,(84,128,204),2.4); fp(F,(138,182,240)); fp([F[0],F[1],F[1]+(w*0.9,0),F[0]+(w*0.3,0)],(178,212,250)); stroke([c+(-w*0.5,-h*0.8),c+(w*0.2,-h*0.45),c+(-w*0.1,-h*0.15)],2.6*U,(236,247,255)); stroke([c+(w*0.4,-h*0.9),c+(w*0.62,-h*0.5)],2.2*U,(236,247,255))
for x,y,s in((0.395,0.436,0.34),(0.605,0.436,0.34),(0.330,0.462,0.46),(0.670,0.462,0.46)): lampost(x,y,s)
# the cage, and who is in it
c=np.array((0.5*W,0.472*H)); s=1.0*U; m=np.exp(-((Xp-c[0])/(120*s))**2-((Yp-c[1])/(22*s))**2)[...,None]*0.7; im=np.ascontiguousarray((im*(1-m)+np.array((40,48,96),np.float32)*m).astype(np.float32)); quad([c+(-62*s,0),c+(-62*s,-16*s),c+(62*s,-16*s),c+(62*s,0)],SIL); fp([c+(-60*s,-10*s),c+(-60*s,-15*s),c+(60*s,-15*s),c+(60*s,-10*s)],SIH)
if not AFTER: body_=np.array([(-30,-16),(-36,-40),(-26,-62),(-30,-88),(-16,-74),(2,-74),(16,-88),(14,-62),(24,-42),(30,-16)])*s+c; fp((body_-c-(0,-46*s))*1.10+c+(0,-46*s),INK); fp(body_,(38,28,66)); [(fp(c+np.array((ex,-56))*s+np.c_[np.cos(q:=np.linspace(0,6.28,12))*6*s,np.sin(q)*7*s],(255,164,52)),fp(c+np.array((ex+1.5,-55))*s+np.c_[np.cos(q)*2.2*s,np.sin(q)*4.4*s],(20,10,24))) for ex in(-15,4)]
for k in np.linspace(-1,1,7)[:4 if AFTER else 7]: t=math.sqrt(max(0,1-k*k*0.86)); a=c+(k*56*s,-14*s); b=c+(k*56*s,-(66+42*t)*s); stroke([a,b],8*s,INK); stroke([a,b],4.4*s,SIH if k<0 else SIL)
stroke(bez(c+(-60*s,-66*s),c+(-52*s,-124*s),c+(52*s,-124*s),c+(60*s,-66*s),n=24),13*s,INK); stroke(bez(c+(-59*s,-67*s),c+(-51*s,-122*s),c+(51*s,-122*s),c+(59*s,-67*s),n=24),7*s,SIH); quad([c+(-10*s,-110*s),c+(0,-134*s),c+(10*s,-110*s)],SIL,2.6); AFTER or quad([c+(28*s,-46*s),c+(28*s,-24*s),c+(48*s,-24*s),c+(48*s,-46*s)],SIH,2.6); AFTER or fp([c+(35*s,-39*s),c+(41*s,-39*s),c+(42*s,-29*s),c+(34*s,-29*s)],INK)
tree(0.045,G0+0.130,0.060,NEAR,2.3*U,0,0,6,0.02); tree(0.965,G0+0.135,0.062,NEAR,2.3*U,0,0,6,-0.02)
blocks(0.205,0.600,1.0,5); blocks(0.815,0.607,1.05,6); lampost(0.285,0.540,0.80); lampost(0.725,0.544,0.80)
for sx in(-1,1): # sledge tracks, running straight up to the cage
    for d_ in(0,0.020): P=bez((W*(0.5+sx*0.045+d_*sx),H*0.485),(W*(0.5+sx*(0.060+d_)),H*0.66),(W*(0.5+sx*(0.14+d_*2.4)),H*1.02),n=30); stroke(P,9*U,(120,142,204)); stroke(P+(2.4*U,1.5*U),3*U,(236,244,255))
for _ in range(120): # boot prints and paw prints
    y=rs.uniform(0.62,0.98); x=0.5+rs.normal()*0.22; k=(0.4+1.1*(y-0.5)/0.5)*U; a=np.linspace(0,6.28,12); c_=np.array((x*W,y*H)); fp(c_+np.c_[np.cos(a)*6.5*k,np.sin(a)*4.2*k],(118,140,204)); fp(c_+np.c_[np.cos(a)*4.6*k,np.sin(a)*2.6*k]+(0,1.4*k),(92,112,182)); [fp(c_+(j_*4*k,-7*k)+np.c_[np.cos(a)*1.9*k,np.sin(a)*1.5*k],(100,122,190)) for j_ in(-1.4,0,1.4)] if rs.random()<0.5 else None
lampost(0.110,0.815,1.45); lampost(0.900,0.825,1.5)
vg=1-0.34*np.clip(np.hypot((u-0.5)/0.72,(v-0.54)/0.70)-0.50,0,1); im=im*vg[...,None]*(np.array((0.66,0.72,0.98),np.float32) if AFTER else np.array((0.80,0.86,1.00),np.float32)); a=cv2.resize(im.clip(0,255).astype(np.uint8),(W0,H0),interpolation=cv2.INTER_AREA); from PIL import Image; Image.fromarray(a).save(out); json.dump(info,open(out+'.json','w')); print(json.dumps([[round(q,4) for q in c] for c in info['caps']]))
