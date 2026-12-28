import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# The Huntmaster, from the approved drawing: out of the dark paper, the staff arm on its own layer (the coat hem is painted in behind the pole), a layer of what shines, and the joints.
# hunter.py stand|bust|face   stand: 1024x1536. bust: the belt and up, twice as sharp. face: four times. Writes rig/x<s|b|f>-*.png
import sys, json, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, label
MODE=sys.argv[1]; K={'stand':1,'bust':2,'face':4}[MODE]; X0,Y0,WW,HH={1:(0,0,1024,1536),2:(100,0,760,780),4:(380,0,330,270)}[K]; D=W_+'hunt/'; OUT=W_+'nim/anime/rig/x'+MODE[0]; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
im=Image.open(D+('hunt.png' if K==1 else 'hunt-4x.png')).convert('RGB'); im=im.crop(((X0-100)*4,Y0*4,(X0-100+WW)*4,(Y0+HH)*4)).resize((WW*K,HH*K),Image.LANCZOS) if K>1 else im
I=np.asarray(im,np.float32)/255; H,W=I.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(np.float32); x=x/K+X0; y=y/K+Y0
def poly(P,blur=0.8): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(P,float)-(X0,Y0))*K*16).astype(np.int32)],1,cv2.LINE_8,4); return G(m.astype(np.float32),blur*K)
def ink(P,w,col): # a drawn line, on a layer of its own
    m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.round((np.array(P,float)-(X0,Y0))*K*16).astype(np.int32)],False,255,max(1,int(round(w*K))),cv2.LINE_AA,4); return (m/255.0)[...,None],np.array(col,np.float32)
bg=np.array((46,46,48),np.float32)/255; Dg=np.linalg.norm(I-bg,axis=-1); lum=I@np.array((0.30,0.59,0.11),np.float32); blue=I[...,2]-I[...,0]
LAMP=[(208,18),(214,48),(222,62),(221,76),(236,92),(240,100),(276,118),(272,240),(252,250),(240,262),(176,262),(160,250),(152,246),(145,124),(182,100),(184,92),(200,76),(198,62),(205,48)]; lamp=poly(LAMP,0.6)
halo=(poly([(60,0),(360,0),(360,330),(60,330)],0.5)>0.5)&(lamp<0.4)&(lum<0.42)&(((y<262)&(Dg<0.34))|((Dg<0.16)&(lum>0.13))|(Dg<0.09)) # its glow on the paper; the game makes its own
flat=(G(Dg,0.7*K)<0.05)|halo; l,n=label(flat); edge=np.unique(np.r_[l[0],l[-1] if K==1 else l[0],l[:,0],l[:,-1] if K<4 else l[:,0]]); keep=np.isin(l,edge[edge>0]); sz=np.bincount(l.ravel()); tight=np.bincount(l.ravel(),weights=(Dg<0.022).ravel())/np.maximum(sz,1); sz[0]=0
ok=poly([(222,540),(410,470),(400,640),(330,900),(262,1110),(222,1000)],0.5)+poly([(420,0),(620,0),(620,150),(420,180)],0.5)+poly([(330,1240),(760,1240),(760,1536),(330,1536)],0.5)+poly([(150,250),(262,250),(262,320),(150,320)],0.5)>0.5; keep|=np.isin(l,[p for p in np.flatnonzero((sz>40*K*K)&(tight>0.6)) if (ok&(l==p)).sum()>0.6*sz[p]])
a=G(1-MX(keep,max(1,K-1)).astype(np.float32),0.55*K); a=np.clip(a*1.5-0.28,0,1); a=np.maximum(a*(lamp<0.02),lamp) if K<4 else a; a=np.where((lamp>0.02)&(lamp<0.98)&(y<246),lamp,a) if K<4 else a; l,n=label(a>0.05); sz=np.bincount(l.ravel()); sz[0]=0; a=np.where(np.isin(l,np.flatnonzero(sz>500*K*K)),a,0); A=np.dstack([I,a]).astype(np.float32)
def save(n,A,box=None):
    if box: x0,y0,x1,y1=[int(round(v)) for v in ((box[0]-X0)*K,(box[1]-Y0)*K,(box[2]-X0)*K,(box[3]-Y0)*K)]; A=A[max(0,y0):y1,max(0,x0):x1]
    Image.fromarray((A.clip(0,1)*255).astype(np.uint8)).save(OUT+'-'+n+'.png')
J={'elbow':[352,498]}
if K<4: # staff, glove and cuff
    arm=poly([(100,0),(320,0),(300,300),(252,340),(250,424),(262,438),(303,451),(309,498),(299,566),(262,552),(250,560),(241,566),(254,900),(269,1300),(271,1346),(283,1370),(283,1520),(238,1520),(236,1372),(240,1340),(222,900),(206,560),(150,480),(100,420)],0.7); FA=A.copy(); FA[...,3]*=arm; BD=A.copy(); pole=MX(arm,3*K); hem=poly([(276,1040),(262,1070),(250,1118),(238,1160),(224,1192),(212,1206),(232,1226),(276,1258)],0.6) if K==1 else np.zeros((H,W),np.float32)
    BD[...,3]*=1-np.clip(pole*1.05,0,1)
    if K==1:
        hole=((pole>0.02)&(x>232)&(x<290)&(y>1030)&(y<1270)).astype(np.uint8); fix=cv2.inpaint((I*255).astype(np.uint8),hole,9,cv2.INPAINT_TELEA).astype(np.float32)/255; tone=np.array((0.80,0.80,0.90),np.float32)*(1-0.0); fix=np.where((fix@np.array((0.3,0.59,0.11),np.float32)<0.45)[...,None],tone,fix); f=(hem*(pole>0.02))[...,None]; BD[...,:3]=BD[...,:3]*(1-f)+fix*f; BD[...,3]=np.maximum(BD[...,3],hem*(pole>0.02))
        for P in ([(230,1224),(252,1239),(276,1257)],[(268,1050),(258,1086),(246,1128),(234,1168)]): m,c=ink(P,4.6,(0.05,0.05,0.08)); m=m*(MX(pole,5)>0.02)[...,None]; BD[...,:3]=BD[...,:3]*(1-m)+c*m; BD[...,3]=np.maximum(BD[...,3],m[...,0])
    cuff=poly([(291,458),(345,446),(345,545),(299,554),(290,520)],1.0)*(pole>0.004); u=cuff[...,None]; BD[...,:3]=np.where(u>0.02,BD[...,:3]*(1-u)+np.array((0.82,0.82,0.90),np.float32)*u,BD[...,:3]); BD[...,3]=np.maximum(BD[...,3],cuff); box=(100,0,316,1520) if K==1 else (100,0,316,780); l,n=label(FA[...,3]>0.05); sz=np.bincount(l.ravel()); sz[0]=0; FA[...,3]*=(l==sz.argmax()); save('arm',FA,box); J['armbox']=[box[0],box[1],box[2]-box[0],box[3]-box[1]]
    core=np.clip((lum-0.52)*2.2,0,1)*np.clip(poly([(146,100),(276,100),(274,250),(150,252)],2)*1.1,0,1); g=np.clip(core+G(core,6*K)*0.6,0,1); GL=np.dstack([np.ones((H,W,3))*np.array((0.72,0.86,1.0)),g*lamp]).astype(np.float32); save('armglow',GL,box); l,n=label(BD[...,3]>0.05); sz=np.bincount(l.ravel()); sz[0]=0; BD[...,3]*=np.isin(l,np.flatnonzero(sz>900*K*K)); save('body',BD)
else: save('body',A)
# joints
hair=poly([(424,60),(450,10),(520,-8),(596,30),(612,80),(600,104),(576,96),(556,60),(500,46),(462,62),(452,100),(432,110)],4); h=G((hair>0.35).astype(np.float32),5*K)*sm(52,120,np.hypot(x-515,y-92))*0.34; fur=poly([(590,150),(700,150),(790,260),(840,420),(800,560),(740,690),(700,560),(690,420),(620,300)],8); h=np.maximum(h,G((fur>0.4).astype(np.float32),10*K)*(0.10+0.26*sm(160,640,y))); head=sm(178,150,y)*sm(420,436,x)*sm(640,606,x); face=np.sqrt(np.clip(1-((x-500)/62)**2-((y-98)/64)**2,0,1))
tail=poly([(330,640),(372,640),(350,1000),(370,1330),(200,1240),(260,1000)],14)+poly([(560,560),(690,560),(800,900),(980,1240),(830,1360),(700,1000),(600,800)],14)+poly([(352,900),(700,900),(760,1300),(352,1300)],10)*0.45; legs=poly([(420,1080),(540,1080),(530,1500),(340,1510),(430,1400)],6)+poly([(620,1080),(730,1080),(850,1500),(740,1520),(700,1300)],6); c=np.clip(tail,0,1)*sm(620,1290,y)*0.8*(1-0.95*np.clip(legs,0,1)); horn=poly([(530,540),(560,560),(700,600),(740,600),(730,690),(640,706),(560,640)],5); c=np.maximum(c,horn*sm(530,700,y)*0.16); jaw=np.exp(-(((x-497)/34)**2+((y-146)/20)**2)**1.7)*sm(126,134,y)
f8=lambda q:Image.fromarray((np.clip(G(q.astype(np.float32),3*K),0,1)*255).astype(np.uint8)).resize((W//(4*K),H//(4*K)),Image.BILINEAR); z=np.zeros((H,W),np.float32); Image.merge('RGB',[f8(h),f8(c),f8(face)]).save(OUT+'-body-map.png'); Image.merge('RGB',[f8(G(head.astype(np.float32),6*K)),f8(z),f8(jaw)]).save(OUT+'-body-bone.png'); json.dump(J,open(OUT+'.json','w')); print(MODE,(W,H),J)
