import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# A winter coat with nobody in it. The snow got in, and did the buttons up. coat.py coat|post   coat: a blue parka. post: the postman's red one, with his bag still on. Writes rig/<c|p>oat-body.png, -wa, -wb (the sleeves) and the joints.
import sys, math, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G
WHO=sys.argv[1]; K=3; W0,H0=760,900; W,H=W0*K,H0*K; OUT=W_+'nim/anime/rig/'+('c' if WHO=='coat' else 'p')+'oat'; rs=np.random.default_rng(5); INK=np.array((0.05,0.035,0.09),np.float32); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); Xp/=K; Yp/=K
C={'coat':((66,104,178),(38,62,128),(116,164,226)),'post':((186,58,66),(118,32,58),(238,112,92))}[WHO]; C=[np.array(c,np.float32)/255 for c in C]; FUR=[np.array(c,np.float32)/255 for c in ((222,232,250),(150,170,218),(255,255,255))]; SNOW=[np.array(c,np.float32)/255 for c in ((206,224,252),(136,164,222),(250,253,255))]; GOLD=[np.array(c,np.float32)/255 for c in ((240,196,96),(170,112,48),(255,240,180))]; HIDE=[np.array(c,np.float32)/255 for c in ((142,92,62),(92,54,46),(198,144,98))]
def curve(P,n=10,closed=True): # a smooth line through the points
    P=np.array(P,float); N=len(P); g=lambda i:P[i%N] if closed else P[min(max(i,0),N-1)]; o=[]
    for i in range(N if closed else N-1):
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,n,endpoint=False): o.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.array(o if closed else o+[P[-1]])
def mask(P,blur=0): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.asarray(P)*K*8).astype(np.int32)],255,cv2.LINE_AA,3); m=m.astype(np.float32)/255; return G(m,blur*K) if blur else m
class L: # one layer
    def __init__(s): s.c=np.zeros((H,W,3),np.float32); s.a=np.zeros((H,W),np.float32)
    def put(s,m,c): m3=m[...,None]; a=m+s.a*(1-m); s.c=np.where(a[...,None]>1e-4,(np.asarray(c,np.float32)*m3+s.c*(s.a*(1-m))[...,None])/np.maximum(a,1e-4)[...,None],s.c); s.a=a
    def ink(s,P,w=4.6): # outline, thicker underneath
        Q=np.asarray(P); m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.round(Q*K*8).astype(np.int32)],True,255,int(w*K),cv2.LINE_AA,3); s.put(m.astype(np.float32)/255,INK); d=np.zeros((H,W),np.uint8); cv2.polylines(d,[np.round((Q+(0.6,1.3))*K*8).astype(np.int32)],True,255,int(w*0.9*K),cv2.LINE_AA,3); s.put(d.astype(np.float32)/255,INK)
    def shape(s,P,pal,w=4.6,light=(-0.55,-0.83),rim=9,dark=26): # flat colour, a shadow on the side away from the light, an edge of light
        m=mask(P); s.ink(P,w); s.put(m,pal[0]); sh=lambda k:np.roll(np.roll(m,int(round(light[1]*k*K)),0),int(round(light[0]*k*K)),1); d=np.clip(m-sh(dark),0,1)*m; s.put(d,pal[1]); r=np.clip(m-sh(-rim),0,1)*m; s.put(r*0.92,pal[2]); return m
    def line(s,P,w,c,inside=None):
        Q=np.asarray(P,float); g=np.gradient(Q,axis=0); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); n=np.c_[-g[:,1],g[:,0]]*(np.sin(np.linspace(0.08,0.94,len(Q))*math.pi)**0.7)[:,None]*w/2; m=mask(np.r_[Q+n,(Q-n)[::-1]]); s.put(m if inside is None else m*inside,c)
    def save(s,n,box=None): A=np.dstack([s.c,s.a]); A=cv2.resize(np.dstack([A[...,:3]*A[...,3:],A[...,3]]),(W0,H0),interpolation=cv2.INTER_AREA); A=np.dstack([A[...,:3]/np.maximum(A[...,3:],1e-3),A[...,3]]).clip(0,1); A=A[box[1]:box[1]+box[3],box[0]:box[0]+box[2]] if box else A; Image.fromarray((A*255).astype(np.uint8)).save(OUT+'-'+n+'.png')
def fluffy(cx,cy,rx,ry,n,l,a0=0,a1=2*math.pi,seed=1): # a tufted ring or edge
    r=np.random.default_rng(seed); o=[]
    for i in range(n): a=a0+(a1-a0)*i/n; b=a0+(a1-a0)*(i+0.5)/n; k=1+r.uniform(-0.05,0.05); o+=[(cx+math.cos(a)*rx,cy+math.sin(a)*ry),(cx+math.cos(b)*(rx+l*k*r.uniform(0.7,1.25)),cy+math.sin(b)*(ry+l*k*r.uniform(0.7,1.25)))]
    return o
def trim(s,P0,P1,h,n,seed=2): # a band of fur from one point to the other
    r=np.random.default_rng(seed); a,b=np.array(P0,float),np.array(P1,float); d=(b-a); m=np.array((-d[1],d[0]))/np.linalg.norm(d); up_=[a+d*t-m*h*(0.5+(0.30 if i%2 else 0.0)*r.uniform(0.5,1.4))+m*0 for i,t in enumerate(np.linspace(0,1,n))]; dn=[a+d*t+m*h*(0.5+(0.42 if i%2 else 0.0)*r.uniform(0.5,1.5)) for i,t in enumerate(np.linspace(0,1,n))]; P=curve(up_+dn[::-1],6); q=s.shape(P,FUR,4.2,rim=5,dark=13)
    for i in range(n): t=r.uniform(0.04,0.96); p=a+d*t+m*h*r.uniform(-0.3,0.35); s.line(curve([p,p+m*h*0.28+d*0.006],6,False),2.6,FUR[1]*0.9,q)
cx=380
# ---- the body
B=L()
heap=curve([(150,850),(186,808),(262,790),(330,798),(404,782),(480,796),(560,792),(612,826),(630,856),(560,872),(380,880),(220,874)],8); B.shape(heap,SNOW,4.6,rim=8,dark=20)
hang=[(196,812),(202,640),(232,500),(262,392),(320,356),(440,356),(498,392),(528,500),(558,640),(566,812),(470,826),(380,820),(290,828)]; body=curve(hang,8); bm=B.shape(body,C,5.4,rim=12,dark=54)
for y,k in((470,0.93),(566,0.98),(664,1.0),(756,1.0)): # quilted: seams, each puffing out below
    x0,x1=cx-(118+(y-392)*0.17)*k,cx+(118+(y-392)*0.17)*k; P=curve([(x0-10,y-8),(cx-60,y+10),(cx,y+13),(cx+70,y+10),(x1+10,y-8)],10,False); B.line(P,6.5,INK,bm); B.line(P+(0,9),7,C[2],bm*(Xp<cx+20)); [B.line(curve([(q,y+2),(q+r_*3,y+22)],6,False),3,C[1]*0.7,bm) for q,r_ in((x0+38,1),(cx-54,-1),(cx+62,1),(x1-40,-1))]
flap=mask(curve([(cx+2,360),(cx+34,362),(cx+42,560),(cx+46,820),(cx+4,822),(cx+4,600)],8)); B.put(flap*bm,C[1]*0.86); B.line(curve([(cx+2,366),(cx+4,600),(cx+4,820)],10,False),7,INK,bm); B.line(curve([(cx+40,390),(cx+44,600),(cx+48,816)],10,False),4,INK,bm)
th=np.linspace(0,2*math.pi,24,endpoint=False)
for i,y in enumerate((430,522,618,712)): c=np.array((cx+20+i,y)); B.shape(c+np.c_[np.cos(th)*13.5,np.sin(th)*13.5],GOLD,4,rim=4,dark=8); [B.line([c+(j*4-1,-3),c+(j*4+1,3)],3.4,INK) for j in(-1,1)]
for sx in(-1,1): # pockets, with snow in them
    p=curve([(cx+sx*72,640),(cx+sx*146,632),(cx+sx*154,716),(cx+sx*112,732),(cx+sx*76,722)],7); B.shape(curve([(cx+sx*76,644),(cx+sx*90,618),(cx+sx*112,626),(cx+sx*128,612),(cx+sx*146,636)],7),SNOW,3.6,rim=4,dark=8); B.shape(p,(C[0]*0.92,C[1],C[2]),4.2,rim=6,dark=18)
if WHO=='coat': # somebody small once stitched a rabbit on it
    q=np.array((cx-112,680)); [B.shape(q+np.array(P_),(FUR[0],FUR[1],FUR[2]),2.6,rim=2,dark=5) for P_ in (np.c_[np.cos(th)*4.4-6,np.sin(th)*13-20],np.c_[np.cos(th)*4.4+5,np.sin(th)*13-21],np.c_[np.cos(th)*13,np.sin(th)*12])]; [B.put(mask(q+(k*4.6,-1)+np.c_[np.cos(th)*1.9,np.sin(th)*2.2]),INK) for k in(-1,1)]
trim(B,(190,818),(572,818),36,30,3)
# the scarf, wound round nothing
if WHO=='coat': SC=[np.array(c,np.float32)/255 for c in((232,168,76),(172,96,58),(255,214,130))]
else: SC=[np.array(c,np.float32)/255 for c in((72,84,128),(42,48,88),(126,146,196))]
tl=curve([(300,404),(342,410),(352,520),(362,596),(334,606),(322,598),(306,608),(292,598),(294,510)],7); q=B.shape(tl,SC,4.6,rim=7,dark=15); [B.line(curve([(292,y),(326,y+7),(360,y-2)],6,False),7,SC[1],q) for y in(470,520,568)]
wr=curve([(248,372),(300,344),(380,336),(462,344),(514,372),(506,412),(440,434),(380,440),(316,434),(254,412)],8); q=B.shape(wr,SC,5,rim=8,dark=20); [B.line(curve([(x0,358+abs(x0-cx)*0.06),(x0+dx,396),(x0+dx*0.4,436)],7,False),5,INK,q) for x0,dx in((300,20),(372,10),(452,-18))]
if WHO=='post': # his bag, and some letters nobody has answered
    st=curve([(470,372),(490,380),(338,640),(300,664),(296,640)],8); B.shape(st,HIDE,4.2,rim=5,dark=9); [B.shape(np.array(P_,float),(FUR[0],FUR[1],FUR[2]),3.2,rim=3,dark=7) for P_ in([(196,650),(206,596),(262,604),(254,660)],[(236,646),(262,590),(312,612),(288,664)])]; bg_=curve([(172,650),(330,656),(338,760),(316,784),(190,778),(170,756)],8); B.shape(bg_,HIDE,5,rim=8,dark=24); fl=curve([(168,646),(334,652),(330,700),(252,734),(174,694)],8); B.shape(fl,(HIDE[2]*0.86,HIDE[0],HIDE[2]),4.6,rim=6,dark=14); B.shape(np.array((252,716))+np.c_[np.cos(th)*12,np.sin(th)*12],GOLD,3.6,rim=3,dark=7)
# ---- the hood, and what looks out of it
hood=curve([(222,306),(226,200),(270,118),(340,78),(420,76),(494,116),(538,200),(542,306),(500,372),(440,392),(330,392),(264,372)],8); hm=B.shape(hood,C,5.4,rim=12,dark=40); [B.line(curve(P_,8,False),5,INK,hm) for P_ in([(300,96),(262,170),(252,250)],[(466,92),(506,168),(518,250)])]
ring=curve(fluffy(372,252,124,132,26,24,seed=4),5); q=B.shape(ring,FUR,5,rim=8,dark=22); r_=np.random.default_rng(9)
for i in range(46): a=r_.uniform(0,6.28); p=np.array((372+math.cos(a)*118,252+math.sin(a)*126)); d=np.array((math.cos(a),math.sin(a))); B.line(curve([p,p+d*r_.uniform(10,22)+(r_.normal()*3,0)],6,False),3.2,FUR[1]*(0.85 if i%2 else 1.0),q)
dark=curve(fluffy(370,256,100,106,22,9,seed=6),5); B.ink(dark,3.6); dm=mask(dark); d=np.hypot((Xp-370)/100,(Yp-256)/106); B.put(dm,(np.array((0.045,0.05,0.16),np.float32)*(1-sm(0.2,1.05,d))[...,None]+np.array((0.13,0.17,0.40),np.float32)*sm(0.2,1.05,d)[...,None]))
for a,b,r0 in((292,336,15),(330,350,20),(376,352,22),(420,346,18),(446,326,13)): B.shape(np.array((a,b))+np.c_[np.cos(th)*r0*1.25,np.sin(th)*r0],SNOW,3.4,rim=4,dark=9) # the snow it is full of
# ---- the sleeves
def sleeve(sx):
    s=L(); f=lambda P:[(cx+sx*(x-cx),y) for x,y in P]; mitt=curve(f([(610,664),(588,690),(584,724),(604,752),(640,760),(668,742),(676,708),(664,676),(640,660)]),8); s.shape(mitt,SNOW,5,rim=8,dark=18); thumb=curve(f([(592,684),(566,690),(556,710),(568,726),(592,720)]),8); s.shape(thumb,SNOW,4.4,rim=5,dark=10); [s.line(curve(f([(620+k*20,748),(622+k*19,730)]),6,False),4,INK) for k in(0,1)]
    arm=curve(f([(478,404),(516,402),(562,444),(604,520),(640,604),(668,656),(620,684),(576,690),(560,640),(520,560),(478,484)]),8); m=s.shape(arm,C,5.2,rim=11,dark=28)
    for a,b,c_ in(((492,500),(540,474),(580,460)),((528,582),(576,556),(620,540))): P=curve(f([a,b,c_]),8,False); s.line(P,6,INK,m); s.line(P+(sx*3,8),6,C[2] if sx<0 else C[0]*1.12,m)
    trim(s,f([(566,690)])[0],f([(676,652)])[0],34,12,7+sx) if sx>0 else trim(s,f([(676,652)])[0],f([(566,690)])[0],34,12,7+sx); return s
B.save('body'); box={-1:(60,384,250,392),1:(450,384,250,392)}
sleeve(-1).save('wa',box[-1]); sleeve(1).save('wb',box[1])
hem=sm(560,840,Yp)*0.55; tail=mask(curve([(286,440),(366,440),(376,620),(280,620)],6),4)*sm(440,600,Yp)*0.8; c=np.maximum(hem*(1-mask(heap,2)*sm(830,860,Yp)),tail); h=mask(ring,3)*0.12; head=sm(420,350,Yp); face=np.sqrt(np.clip(1-((Xp-372)/150)**2-((Yp-250)/160)**2,0,1)); f8=lambda q:Image.fromarray((np.clip(G(np.ascontiguousarray(q).astype(np.float32),4*K),0,1)*255).astype(np.uint8)).resize((W0//4,H0//4),Image.BILINEAR); z=np.zeros((H,W),np.float32)
Image.merge('RGB',[f8(h),f8(c),f8(face)]).save(OUT+'-body-map.png'); Image.merge('RGB',[f8(head),f8(z),f8(z)]).save(OUT+'-body-bone.png'); T=Image.new('RGBA',(W0,H0),(88,110,160,255)); o=lambda n:Image.open(OUT+'-'+n+'.png').convert('RGBA'); T.alpha_composite(o('wb'),box[1][:2]); T.alpha_composite(o('body')); T.alpha_composite(o('wa'),box[-1][:2]); T.convert('RGB').save(OUT+'-look.png'); print(WHO,box)
