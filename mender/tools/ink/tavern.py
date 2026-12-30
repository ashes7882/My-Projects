# The Early Bird: the tavern on the home page. In a city without mornings that was somebody's idea of a joke. tavern.py outdir
# Written in layers, back to front, so that heroes can be put between them: back (the glass in the window is left out, and js/tavern.js puts the sky there), bar, seat1, seat2, table1, table2. All of them share one size, 1200 x 1480; every layer but the first is cropped, and its place is printed.
import sys, math, os, json, numpy as np, cv2
from PIL import Image
out=sys.argv[1]; K=2; W0,H0=1200,1480; W,H=W0*K,H0*K; rs=np.random.default_rng(11); INK=(36,20,34); PLACE={}
im=None; A=None; HOLE=None
def new(bg=None): global im,A; im=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.uint8); bg is not None and (im.__setitem__(slice(None),bg),A.fill(255))
def fp(P,c,a=1.0):
    q=[np.round(np.asarray(P,float)*K*8).astype(np.int32)]
    if a<1: m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,q,255,cv2.LINE_AA,3); t=(m.astype(np.float32)/255*a)[...,None]; im[:]=im*(1-t)+np.array(c,np.float32)*t; return
    cv2.fillPoly(im,q,tuple(map(float,c)),cv2.LINE_AA,3); cv2.fillPoly(A,q,255,cv2.LINE_AA,3)
def grow(P,w): P=np.asarray(P,float); a=cv2.contourArea(P.astype(np.float32),True); n=len(P); e=np.roll(P,-1,0)-P; e/=np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-6); nr=np.c_[e[:,1],-e[:,0]]*(1 if a>0 else -1); m=nr+np.roll(nr,1,0); m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),0.45); return P+m*w
def inked(P,c,w=3.2): fp(grow(P,w),INK); fp(P,c)
def line(P,w,c):
    P=np.asarray(P,float); g=np.gradient(P,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); m=np.c_[-g[:,1],g[:,0]]*w/2; fp(np.r_[P+m,(P-m)[::-1]],c)
def rect(x0,y0,x1,y1): return np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)
def rr(x0,y0,x1,y1,r): return np.array([(X+r*math.cos(a+t),Y+r*math.sin(a+t)) for X,Y,a in((x1-r,y1-r,0),(x0+r,y1-r,math.pi/2),(x0+r,y0+r,math.pi),(x1-r,y0+r,math.pi*1.5)) for t in np.linspace(0,math.pi/2,9)],float)
def ell(x,y,rx,ry=None,n=60,a0=0,a1=2*math.pi): t=np.linspace(a0,a1,n); return np.c_[x+np.cos(t)*rx,y+np.sin(t)*(ry or rx)]
def shade(c,k): return tuple(np.clip(np.array(c,float)*k,0,255))
def glow(x,y,r,c,a): Y,X=np.mgrid[0:H,0:W].astype(np.float32)/K; t=np.clip(1-np.hypot(X-x,Y-y)/r,0,1)**2*a; im[:]=im*(1-t[...,None])+np.array(c,np.float32)*t[...,None]
CREAM=(250,236,208); PLAST=(248,226,186); WOOD=(168,92,62); DARK=(112,58,52); TEAL=(44,128,128); BRICK=(208,92,66); FLOOR=(226,154,102); BANDS=((104,66,150),(226,78,64),(244,142,52),(252,202,78)); GOLD=(236,178,76)
def save(n):
    a=A.copy()
    if n=='back': a[HOLE>0]=(255-HOLE[HOLE>0]); x0,y0,x1,y1=0,0,W,H
    else: ys,xs=np.where(a>0); x0,y0,x1,y1=max(0,xs.min()//K*K-K*2),max(0,ys.min()//K*K-K*2),min(W,xs.max()+K*3),min(H,ys.max()+K*3); x1-=(x1-x0)%K; y1-=(y1-y0)%K
    al=a[y0:y1,x0:x1].astype(np.float32)/255; rgb=im[y0:y1,x0:x1]; P=np.dstack([rgb*al[...,None],al]); P=cv2.resize(P,((x1-x0)//K,(y1-y0)//K),interpolation=cv2.INTER_AREA); al=P[...,3:]; c=np.where(al>0.003,P[...,:3]/np.maximum(al,0.003),0); Image.fromarray(np.dstack([c.clip(0,255),al[...,0]*255]).astype(np.uint8)).save(os.path.join(out,'tav-%s.png'%n)); PLACE[n]=[int(v) for v in(x0//K,y0//K,(x1-x0)//K,(y1-y0)//K)]
def jar(x,y,s,lit=True): # fireflies, practically free
    inked(rr(x-15*s,y-40*s,x+15*s,y,6*s),(255,226,140) if lit else (190,216,214),2.6); fp(rr(x-10*s,y-34*s,x-5*s,y-8*s,2*s),(255,250,226)); inked(rr(x-12*s,y-49*s,x+12*s,y-39*s,3*s),GOLD,2.4)
    if lit: [fp(ell(x+dx*s,y+dy*s,3.4*s),(255,255,240)) for dx,dy in((3,-28),(-2,-16),(7,-12))]
def bottle(x,y,s,c): inked(np.r_[rr(x-11*s,y-44*s,x+11*s,y,5*s)],c,2.6); inked(rect(x-4*s,y-64*s,x+4*s,y-42*s),c,2.4); inked(rect(x-6*s,y-70*s,x+6*s,y-62*s),(250,226,180),2); fp(rect(x-7*s,y-30*s,x+7*s,y-12*s),CREAM); fp(rr(x-8*s,y-42*s,x-5*s,y-33*s,1.4*s),shade(c,1.45))
def mug(x,y,s,c=(120,72,60)): line(ell(x+19*s,y-18*s,11*s,11*s,24,-1.5,1.6),6*s,INK); line(ell(x+19*s,y-18*s,11*s,11*s,24,-1.5,1.6),2.4*s,GOLD); inked(rr(x-18*s,y-38*s,x+18*s,y,5*s),c,2.8); [fp(rect(x-18*s,y-q*s,x+18*s,y-(q-4)*s),GOLD) for q in(30,10)]; inked(np.r_[ell(x-10*s,y-40*s,10*s,8*s,20),],CREAM,2); fp(ell(x+2*s,y-43*s,13*s,9*s),CREAM); fp(ell(x+12*s,y-39*s,8*s,6*s),CREAM)
# ---------------------------------------------------------------- the room
new(PLAST); yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; im[:]=im*(1.03-0.10*yy); F=790
for _ in range(46): x,y=rs.uniform(0,W0),rs.uniform(180,600); r=rs.uniform(20,60); fp(ell(x,y,r,r*0.35),(252,236,204),0.5) # old plaster
fp(rect(0,618,W0,F),TEAL); fp(rect(0,618,W0,634),INK); fp(rect(0,612,W0,628),(244,214,160)); [inked(rr(x+10,652,x+82,770,6),shade(TEAL,1.13),2.2) for x in range(-20,1240,98)]; fp(rect(0,F-14,W0,F),shade(TEAL,0.62))
# ceiling
fp(rect(0,0,W0,168),DARK); [inked(np.array([(600+(x-600)*1.0,150),(600+(x+34-600)*1.0,150),(600+(x+34-600)*1.75,-10),(600+(x-600)*1.75,-10)],float),WOOD,3) for x in range(20,1200,190)]; inked(rect(-10,146,W0+10,196),WOOD,3.6); fp(rect(-10,150,W0+10,160),shade(WOOD,1.25)); [line(np.array([(x,176),(x+rs.uniform(40,120),177)]),2.4,shade(WOOD,0.7)) for x in range(20,1180,90)]
for x in(478,838): inked(rect(x-20,196,x+20,F),WOOD,3.4); fp(rect(x-20,196,x-9,F),shade(WOOD,1.22)); [line(np.array([(x+rs.uniform(-3,12),y),(x+rs.uniform(-3,12),y+rs.uniform(30,80))]),2.2,shade(WOOD,0.7)) for y in range(220,760,110)]
for x,k in((478,1),(478,-1),(838,1),(838,-1)): inked(np.array([(x+k*20,250),(x+k*78,196),(x+k*56,196),(x+k*20,228)],float),WOOD,3)
# behind the bar
inked(rect(34,262,440,618),DARK,3.6); [inked(rect(26,y,448,y+15),shade(WOOD,1.1),2.8) for y in(362,466,570)]; inked(np.array([(20,262),(454,262),(436,236),(38,236)],float),WOOD,3)
C=((66,120,96),(196,72,62),(72,96,160),(214,142,62),(128,78,140))
for r,y in enumerate((362,466,570)):
    x=62
    while x<424:
        k=rs.random(); s=rs.uniform(0.9,1.12)
        if k<0.36: jar(x,y,1.15*s); glow(x,y-22,46,(255,214,120),0.28)
        elif k<0.80: bottle(x,y,1.0*s,C[rs.integers(5)])
        else: mug(x,y,0.9)
        x+=rs.uniform(38,52)
# the window, with a town in it
wx,wy,wr=655,330,140; arch=np.r_[[(wx-wr,600)],ell(wx,wy,wr,wr,40,math.pi,2*math.pi),[(wx+wr,600)]]; inked(grow(arch,22),CREAM,3.6); fp(grow(arch,8),(226,196,150)); fp(grow(arch,3.4),INK); fp(arch,(0,0,0)); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(arch*K*8).astype(np.int32)],255,cv2.LINE_AA,3); HOLE=m.copy()
def keep(P,c): # something outside: painted, and no longer a hole
    k=np.zeros((H,W),np.uint8); cv2.fillPoly(k,[np.round(np.asarray(P,float)*K*8).astype(np.int32)],255,cv2.LINE_AA,3); k=np.minimum(k,m); t=(k.astype(np.float32)/255)[...,None]; im[:]=im*(1-t)+np.array(c,np.float32)*t; HOLE[:]=np.minimum(HOLE,255-k)
for z,(y,c) in enumerate(((520,(120,108,178)),(556,(86,76,146)))):
    x=wx-wr-20
    while x<wx+wr+20: w=rs.uniform(34,58); h=rs.uniform(26,66); keep([(x,610),(x,y-h*0.4),(x+w*0.5,y-h),(x+w,y-h*0.4),(x+w,610)],c); rs.random()<0.6 and keep(rect(x+w*0.66,y-h*1.1,x+w*0.84,y-h*0.2),c); [keep(rect(x+w*a,y-h*0.2+b,x+w*a+7,y-h*0.2+b+10),(255,218,130)) for a in(0.25,0.6) for b in(4,26) if rs.random()<0.55]; x+=w*0.9
[keep(rect(wx-4+d,wy-wr-4,wx+4+d,604),CREAM) for d in(-48,48)]; keep(rect(wx-wr,wy-4,wx+wr,wy+5),CREAM); keep(rect(wx-wr,466,wx+wr,474),CREAM)
inked(rr(wx-wr-50,598,wx+wr+50,626,8),WOOD,3.2); fp(rect(wx-wr-46,601,wx+wr+46,609),shade(WOOD,1.25)); [inked(rr(x,628,x+104,684,18),c,3) for x,c in((wx-168,(226,92,72)),(wx-54,(250,206,96)),(wx+60,(226,92,72)))]; inked(rect(wx-wr-36,684,wx+wr+36,F),shade(WOOD,0.92),3.2); [inked(rr(wx-wr-20+q*108,704,wx-wr+72+q*108,776,5),shade(WOOD,1.1),2.2) for q in range(3)]
for x,k in((wx-wr-28,-1),(wx+wr+28,1)): P=np.array([(x-k*34,206),(x+k*26,206),(x+k*30,410),(x+k*12,470),(x+k*24,592),(x-k*14,592),(x-k*18,470),(x-k*2,380)],float); inked(P,(226,92,72),3); [line(np.array([(x+k*q,214),(x+k*(q+6),380),(x+k*(q*0.3),466)]),3,(176,56,60)) for q in(-14,2,16)]; inked(rr(x-20,458,x+22,476,6),GOLD,2.4)
inked(rect(wx-wr-70,196,wx+wr+70,212),shade(WOOD,0.8),2.6)
# the fire
inked(rect(884,196,1210,F),BRICK,3.6)
for r in range(18):
    y=204+r*33
    for q in range(-1,7): x=890+q*58+(r%2)*29; P=rect(max(888,x+2),y+2,min(1206,x+55),y+29); P[1,0]>P[0,0]+4 and fp(P,shade(BRICK,rs.uniform(0.94,1.16)))
inked(np.r_[[(938,F+4)],ell(1048,610,110,92,30,math.pi,2*math.pi),[(1158,F+4)]],(232,196,150),3.6); [line(np.array([(1048+math.cos(a)*112,610+math.sin(a)*94),(1048+math.cos(a)*136,610+math.sin(a)*116)]),3,INK) for a in np.linspace(math.pi+0.05,2*math.pi-0.05,11)]; inked(np.r_[[(956,F+2)],ell(1048,618,92,78,30,math.pi,2*math.pi),[(1140,F+2)]],(58,26,40),3); fp(np.r_[[(972,F)],ell(1048,660,76,84,30,math.pi,2*math.pi),[(1124,F)]],(110,38,44)); glow(1048,740,150,(255,150,60),0.55)
[inked(rr(1048+dx-46,F-22+dy,1048+dx+46,F-2+dy,9),(122,70,54),2.8) for dx,dy in((-18,0),(24,-1),(2,-18))]; inked(rect(866,440,1220,474),WOOD,3.8); fp(rect(866,443,1220,452),shade(WOOD,1.28)); [inked(np.array([(x-16,474),(x+16,474),(x+10,512),(x-10,512)],float),shade(WOOD,0.86),3) for x in(904,1192)]; inked(rect(900,F-6,1220,F+22),(150,140,150),3.2)
inked(rect(958,238,1138,372),GOLD,3.4); inked(rect(970,250,1126,360),(255,214,140),2.4); [fp(ell(1048,360,r,r*0.92,40,math.pi,2*math.pi),c) for r,c in((74,BANDS[1]),(56,BANDS[2]),(38,BANDS[3]))]; fp(rect(972,342,1124,358),(86,120,150)); [fp(rect(972,344+q*5,1124,346+q*5),(255,226,150)) for q in(0,1,2)] # somebody remembers what it looked like
for x,h in((914,44),(934,30),(1176,38)): inked(rr(x-7,440-h,x+7,440,3),CREAM,2.4); fp(ell(x,440-h-9,5,10),(255,206,96)); glow(x,430-h,34,(255,214,120),0.4)
inked(rr(1146,404,1168,440,4),(72,96,160),2.4)
# the floor
fp(rect(0,F,W0,H0),FLOOR); vx,vy=620,430; n=15
for i in range(-n,n+1):
    a=(vx+i*62,F); b=(vx+(a[0]-vx)*(H0-vy)/(F-vy),H0); c=(vx+(i+1)*62,F); d=(vx+(c[0]-vx)*(H0-vy)/(F-vy),H0); fp([a,c,d,b],shade(FLOOR,rs.uniform(0.92,1.05))); line(np.array([a,b]),2.6,(168,98,70)); t=rs.uniform(0.15,0.9)**1.4; y=F+(H0-F)*t; k=(y-vy)/(F-vy); line(np.array([(vx+(a[0]-vx)*k,y),(vx+(c[0]-vx)*k,y)]),3,(168,98,70))
fp(rect(0,F,W0,F+9),(150,84,62)); fp(np.array([(900,F+22),(1220,F+22),(1220,F+120),(840,F+120)],float),(255,190,100),0.16); glow(1048,900,300,(255,196,110),0.30)
for r,c in((1.0,INK),(0.985,BANDS[0]),(0.80,BANDS[1]),(0.62,BANDS[2]),(0.44,BANDS[3]),(0.24,CREAM)): fp(ell(640,1010,330*r,98*r),c)
[line(np.array([(640+math.cos(a)*326,1010+math.sin(a)*97),(640+math.cos(a)*350,1010+math.sin(a)*106)]),4,CREAM) for a in np.linspace(0,2*math.pi,64)]
# lamps from the beams, and the board over the window
for x,y,s in((300,150,1.5),(850,150,1.7),(1120,110,1.3)): line(np.array([(x,y-160),(x,y+62*s)]),3.4,INK); jar(x,y+112*s,1.5*s*0.9); glow(x,y+80*s,120,(255,220,130),0.42)
save('back')
# ---------------------------------------------------------------- the bar
new(); inked(rect(-20,668,448,908),shade(TEAL,0.94),4); fp(rect(-20,676,448,692),shade(TEAL,0.66)); [(inked(rr(x,716,x+98,880,8),CREAM,2.8),fp(rr(x+9,725,x+89,871,5),(244,222,184)),[fp(ell(x+49,840,r,r,30,math.pi,2*math.pi),c) for r,c in((32,BANDS[1]),(23,BANDS[2]),(14,BANDS[3]))]) for x in(-14,102,218,334)]; inked(np.array([(448,668),(486,652),(486,884),(448,908)],float),shade(TEAL,0.62),3.6)
inked(np.array([(-20,634),(466,634),(500,618),(-20,618)],float),shade(WOOD,1.28),3.6); inked(np.array([(-20,634),(466,634),(500,618),(500,646),(466,672),(-20,672)],float),WOOD,3.4); fp(rect(-20,637,464,645),shade(WOOD,1.3)); line(np.array([(-20,894),(446,894),(484,874)]),13,INK); line(np.array([(-20,894),(446,894),(484,874)]),7,GOLD)
mug(60,630,1.15); mug(116,632,1.0,(72,96,160)); jar(410,630,1.5); inked(rr(312,618,384,630,5),CREAM,2.6); inked(np.r_[ell(348,618,32,34,30,math.pi,2*math.pi)],(214,236,236),2.6); fp(ell(348,612,22,18,24,math.pi,2*math.pi),(226,92,72)); fp(ell(348,584,4,4),INK)
for x in(96,232,368): [line(np.array(q,float),12,INK) or line(np.array(q,float),6.5,shade(WOOD,0.9)) for q in(((x-22,866),(x-38,1000)),((x+22,866),(x+38,1000)),((x-31,944),(x+31,944)))]; inked(ell(x,858,42,15),(226,92,72),3.2); fp(ell(x-3,854,32,9),(244,130,100))
save('bar')
# ---------------------------------------------------------------- where people sit, and what they sit at
def settle(x,y,w,h,c): # a high-backed bench
    inked(np.r_[rr(x-w/2,y-h,x+w/2,y+40,30)],WOOD,4); fp(rr(x-w/2+8,y-h+7,x+w/2-8,y-h+20,6),shade(WOOD,1.25)); inked(rr(x-w/2+22,y-h+28,x+w/2-22,y+30,20),c,3.4); [fp(ell(x+q*w*0.22,y-h*0.55+r*h*0.24,5,5),shade(c,0.62)) for q in(-1,0,1) for r in(0,1,2)]; [inked(ell(x+k*w/2,y-h+6,13,13),GOLD,3) for k in(-1,1)]
new(); settle(292,1190,380,250,(66,120,150)); save('seat1'); new(); settle(934,1140,330,220,(226,92,72)); save('seat2')
def table(x,y,rx,ry,h,c0,c1):
    n=11; B=[]
    for i in range(n+1): a=math.pi*i/n; B.append((x+math.cos(a)*rx*1.05,y+h*(0.88+0.12*math.sin(a))+ry*math.sin(a)*0.5))
    hem=[]; [hem.extend([(B[i][0]*(1-t)+B[i+1][0]*t,B[i][1]*(1-t)+B[i+1][1]*t+17*math.sin(t*math.pi)) for t in np.linspace(0,1,7)[:-1]]) for i in range(n)]; hem.append(B[-1])
    P=np.r_[ell(x,y,rx,ry,40,math.pi,0),hem]; inked(P,c0,4); 
    for i in range(1,n): a=math.pi*i/n; fp(np.array([(x+math.cos(a)*rx,y+math.sin(a)*ry),(x+math.cos(a-0.07)*rx,y+math.sin(a-0.07)*ry),(B[i][0]+9,B[i][1]),(B[i][0]-5,B[i][1])]),c1)
    for j,bc in enumerate(BANDS[1:][::-1]): q=[((x+math.cos(math.pi*i/60)*rx)*(1-t)+((x+math.cos(math.pi*i/60)*rx*1.05))*t,(y+math.sin(math.pi*i/60)*ry)*(1-t)+(y+h*(0.88+0.12*math.sin(math.pi*i/60))+ry*math.sin(math.pi*i/60)*0.5)*t) for i in range(1,60) for t in(0.60+0.095*j,)]; line(np.array(q)*(0.985,1)+(x*0.015,0),h*0.062,bc)
    inked(ell(x,y,rx,ry),c0,4); fp(ell(x,y-3,rx*0.965,ry*0.93),shade(c0,1.03))
new(); table(292,1204,248,60,232,CREAM,(226,204,168)); jar(196,1196,2.0); glow(196,1156,1,(255,214,120),0); mug(420,1214,1.3)
for k in range(5): a=-0.5+k*0.24; c=np.array((306,1236.0)); R=lambda p:c+np.array((p[0]*math.cos(a)-p[1]*math.sin(a),(p[0]*math.sin(a)+p[1]*math.cos(a))*0.62)); inked(np.array([R(p) for p in((-15,-62),(15,-62),(15,-14),(-15,-14))]),((255,250,236),(226,78,64),(255,250,236),(104,66,150),(252,202,78))[k],2.4)
for k in range(4): inked(ell(366+(k%2)*3,1240-k*7,17,7),GOLD,2.2); fp(ell(366+(k%2)*3,1238.5-k*7,11,4),shade(GOLD,1.2))
save('table1')
new(); table(934,1156,214,52,196,(214,236,232),(172,206,206)); inked(ell(850,1160,42,12),CREAM,2.8); inked(np.array([(822,1128),(878,1128),(868,1158),(832,1158)],float),CREAM,2.8); fp(ell(850,1128,26,6),(122,72,60)); line(ell(882,1142,10,10,20,-1.4,1.5),5,INK); inked(ell(1010,1170,48,14),CREAM,2.8); inked(np.array([(980,1164),(1040,1158),(1036,1120),(982,1128)],float),(250,214,150),2.8); fp(np.array([(982,1128),(1036,1120),(1036,1131),(982,1139)],float),(255,250,236)); fp(np.array([(981,1146),(1037,1140),(1037,1147),(981,1153)],float),(226,92,72)); inked(ell(1006,1116,8,8),(226,60,64),2.4)
save('table2'); print(json.dumps(PLACE))
