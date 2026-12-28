import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# The Lamp Hound: a hunting dog cut out of ice, in a silver collar, with a stolen spark shut inside it. Drawn facet by facet. Writes rig/i-{body,head,tail,glow}.png and i.json
import json, math, numpy as np, cv2
from PIL import Image
from scipy.spatial import Delaunay
from scipy.ndimage import gaussian_filter as G
Q=2; W,H=980,640; OUT=W_+'nim/anime/rig/i-'; rs=np.random.default_rng(4); INK=(10,14,34)
PAL=[(36,66,132),(62,108,184),(104,158,224),(150,200,244),(196,228,252),(238,249,255)]
def layer(): return np.zeros((H*Q,W*Q,4),np.float32)
def P(a): return np.round(np.array(a,float)*Q*16).astype(np.int32)
def put(L,m,c,al=1.0,at=(0,0)): h,w=m.shape; V=L[at[1]:at[1]+h,at[0]:at[0]+w]; m=(m.astype(np.float32)/255*al)[...,None]; c=np.array(c,np.float32)/255; a=V[...,3:]; o=m+a*(1-m); V[...,:3]=np.where(o>0,(c*m+V[...,:3]*a*(1-m))/np.maximum(o,1e-6),0); V[...,3:]=o
def spot(p,pad): q=np.array(p,float)*Q; x0,y0=np.maximum(np.floor(q.min(0)-pad*Q),0).astype(int); x1,y1=np.minimum(np.ceil(q.max(0)+pad*Q),(W*Q,H*Q)).astype(int); return (x0,y0),(max(1,y1-y0),max(1,x1-x0)),lambda z:np.round((np.array(z,float)*Q-(x0,y0))*16).astype(np.int32)
def fill(L,p,c,al=1.0): at,sh,k=spot(p,3); m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[k(p)],255,cv2.LINE_AA,4); put(L,m,c,al,at)
def line(L,p,w,c,al=1.0,shut=False): at,sh,k=spot(p,w+3); m=np.zeros(sh,np.uint8); cv2.polylines(m,[k(p)],shut,255,max(1,int(round(w*Q))),cv2.LINE_AA,4); put(L,m,c,al,at)
def inside(pt,p): return cv2.pointPolygonTest(np.array(p,np.float32),(float(pt[0]),float(pt[1])),True)
def crystal(L,p,inner=(),tone=0.0,n=6,out=9,seed=0,top=(-0.45,-0.9)): # a shape made of flat faces, lit from above and a little from behind
    r=np.random.default_rng(seed); p=np.array(p,float); line(L,p,out*2,INK,1,True); fill(L,p,PAL[2]); B=[]; m_=len(p)
    for i in range(m_):
        a,b=p[i],p[(i+1)%m_]; k=max(1,int(np.hypot(*(b-a))/85)); B+=[a+(b-a)*j/k for j in range(k)]
    lo,hi=p.min(0),p.max(0); I=[np.array(q,float) for q in inner]; t=0
    while len(I)<n+len(inner) and t<400: q=lo+r.random(2)*(hi-lo); t+=1; I+= [q] if inside(q,p)>16 and all(np.hypot(*(q-z))>44 for z in I) else []
    V=np.array(B+I); c0=p.mean(0); sz=(hi-lo)/2
    for a,b,c in Delaunay(V).simplices:
        T=V[[a,b,c]]; g=T.mean(0)
        if inside(g,p)<0.5: continue
        d=(g-c0)/sz; v=0.56+0.36*(d[0]*top[0]+d[1]*top[1])+r.normal()*0.17+tone; k=float(np.clip(v,0,0.999))*5; i=int(k); f=k-i; col=np.array(PAL[i])*(1-f)+np.array(PAL[min(5,i+1)])*f
        at,sh,q_=spot(T,4); m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[q_(T)],255,cv2.LINE_AA,4); clip=np.zeros_like(m); cv2.fillPoly(clip,[q_(p)],255,cv2.LINE_AA,4); put(L,np.minimum(m,clip),col,1,at); e=np.zeros_like(m); cv2.polylines(e,[q_(T)],True,255,int(1.5*Q),cv2.LINE_AA,4); put(L,np.minimum(e,clip),(246,252,255),0.55,at)
def shard(L,b,t,w,tone=0.1,seed=0): # one spike of ice from its foot b to its point t
    b,t=np.array(b,float),np.array(t,float); d=t-b; l=np.hypot(*d); d/=l; nrm=np.array((-d[1],d[0])); p=[b+nrm*w,b+d*l*0.55+nrm*w*0.86,t,b+d*l*0.45-nrm*w*0.8,b-nrm*w]; line(L,p,12,INK,1,True); fill(L,p,PAL[3]); fill(L,[p[0],p[1],p[2],b],PAL[5]); fill(L,[b,p[2],p[3],p[4]],PAL[1 if tone<0 else 2]); line(L,[b,p[2]],1.6,(255,255,255),0.8)
def spark(L,p,w): # the lightning inside
    m=np.zeros(L.shape[:2],np.uint8); cv2.polylines(m,[P(p)],False,255,int(w*Q),cv2.LINE_AA,4); g=np.clip(G(m.astype(np.float32),9*Q)*2.4,0,255); put(L,g,(150,200,255),0.75); put(L,m,(255,255,255)); return g/255+m/255.0
def silver(L,p): line(L,p,11,INK,1,True); fill(L,p,(150,158,176)); c=np.array(p,float).mean(0); q=[(np.array(z)-c)*0.62+c+(-1,-3) for z in p]; fill(L,q,(226,232,242))
# ---- stalking: far legs, mane, body, near legs
B=layer()
crystal(B,[(516,300),(596,330),(596,420),(566,500),(560,556),(588,580),(602,602),(516,602),(516,556),(522,490),(532,410),(500,350)],tone=-0.36,n=2,seed=3); crystal(B,[(246,300),(344,320),(376,390),(338,440),(304,482),(318,530),(350,578),(382,588),(390,603),(300,603),(286,562),(256,500),(268,448),(284,400),(236,360)],tone=-0.36,n=2,seed=5)
for b,t,w in(((352,216),(292,176),11),((404,208),(336,150),13),((456,194),(382,118),15),((508,176),(430,86),17),((558,160),(484,56),19),((606,150),(540,34),20),((652,152),(594,46),19),((690,160),(646,70),17)): shard(B,b,t,w,seed=1)
body=[(735,182),(680,156),(604,142),(520,168),(430,196),(330,214),(240,202),(172,224),(150,270),(170,340),(280,352),(340,318),(430,354),(520,392),(604,406),(662,352),(722,330),(762,280)]; crystal(B,body,inner=[(640,250),(540,280),(440,270),(340,265),(250,265)],n=9,seed=11)
crystal(B,[(170,226),(268,204),(334,268),(334,338),(288,396),(240,436),(196,484),(204,524),(232,570),(264,584),(272,603),(180,603),(168,566),(142,500),(152,452),(172,408),(150,330),(148,268)],inner=[(236,300)],tone=0.04,n=4,seed=7); crystal(B,[(536,246),(558,204),(602,180),(648,200),(682,296),(654,376),(648,440),(666,504),(692,552),(732,578),(742,602),(652,603),(638,572),(612,510),(588,430),(552,362),(530,288)],inner=[(606,290)],tone=0.06,n=4,seed=8)
for p in([(604,494),(664,480),(674,508),(616,524)],[(150,522),(204,512),(216,538),(164,550)],[(516,500),(570,496),(568,524),(512,526)],[(256,508),(312,500),(322,526),(270,536)]): silver(B,p)
for cx,cy in((716,594),(246,595),(580,594),(364,595)): # claws
    for k in(-1,0,1): fill(B,[(cx+k*15,cy-7),(cx+k*15+12,cy-5),(cx+k*15+22,cy+12)],INK); fill(B,[(cx+k*15+3,cy-5),(cx+k*15+10,cy-4),(cx+k*15+18,cy+7)],(240,248,255))
S1=[(706,236),(664,262),(640,226),(596,268),(560,236),(506,286),(466,248),(410,292),(370,252),(318,284),(276,250),(214,270)]; g1=spark(B,S1,5.6); g1=np.maximum(g1,spark(B,[(596,268),(626,318),(604,352),(622,410),(618,452)],4.2)); g1=np.maximum(g1,spark(B,[(276,250),(256,310),(270,346),(222,404),(196,430)],4))
silver(B,[(684,152),(722,166),(752,292),(734,336),(700,318),(672,204)]); fill(B,[(716,322),(748,314),(764,352),(742,382),(718,360)],INK); fill(B,[(723,328),(743,322),(755,350),(741,370),(725,354)],(226,242,255)) # the collar, and the drop on it
# ---- the head: long, low, and all teeth
N=layer(); shard(N,(750,176),(668,96),17); crystal(N,[(778,320),(806,310),(850,330),(906,334),(924,346),(888,366),(830,368),(774,348)],tone=-0.22,n=0,seed=21)
crystal(N,[(714,200),(740,162),(786,166),(828,192),(854,220),(914,246),(952,276),(950,300),(916,308),(860,300),(808,308),(780,334),(736,322),(712,262)],inner=[(780,230),(760,280),(880,268)],n=3,seed=22); shard(N,(778,168),(700,68),18)
for x_,l in((932,20),(908,26),(882,18),(858,15)): fill(N,[(x_-9,302),(x_+8,300),(x_-3,302+l+8)],INK); fill(N,[(x_-6,302),(x_+5,301),(x_-2,302+l)],(250,253,255))
for x_,l in((898,18),(870,14),(846,12)): fill(N,[(x_-7,340),(x_+7,341),(x_+1,340-l-5)],INK); fill(N,[(x_-5,340),(x_+5,341),(x_+1,340-l)],(250,253,255))
eye=[(800,212),(844,232),(812,241)]; line(N,eye,8,INK,1,True); fill(N,eye,(255,255,255)); line(N,[(786,192),(852,226)],10,INK); fill(N,[(934,262),(954,274),(950,290),(928,280)],INK); g2=spark(N,[(722,236),(752,214),(764,250),(790,236),(800,262),(830,256)],4)
T=layer() # the tail: a whip of splinters, held low
for b,t,w in(((176,240),(104,286),17),((120,272),(58,344),15),((72,326),(30,414),12),((38,396),(22,486),9)): shard(T,b,t,w)
def down(L): a=cv2.resize(L,(W,H),interpolation=cv2.INTER_AREA); return a
for n,L in(('body',B),('head',N),('tail',T)): Image.fromarray((down(L).clip(0,1)*255).astype(np.uint8)).save(OUT+n+'.png')
z=np.zeros((H//4,W//4,3),np.uint8); Image.fromarray(z).save(OUT+'body-map.png'); Image.fromarray(z).save(OUT+'body-bone.png'); g=cv2.resize(np.clip(g1,0,1).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); Image.fromarray((np.dstack([np.ones((H,W,3))*np.array((0.72,0.88,1.0)),g*0.9]).clip(0,1)*255).astype(np.uint8)).save(OUT+'glow.png')
w=Image.fromarray((down(T).clip(0,1)*255).astype(np.uint8)); [w.alpha_composite(Image.open(OUT+n+'.png')) for n in('body','head')]; w.save(OUT+'whole.png'); json.dump({'w':W,'h':H,'foot':[440,602],'neck':[716,240],'root':[180,240],'eye':[818,228],'chest':[560,280]},open(OUT[:-1]+'.json','w')); print('hound done')
