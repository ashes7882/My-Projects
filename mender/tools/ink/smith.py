import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# Bram, from the approved drawing: cutout.py takes him out of the painting, enlarge.py makes the close-ups sharp, and this puts the raised hand and the hammer on layers of their own and bakes the joints.
# smith.py stand|bust|face   Writes rig/m<s|b|f>-*.png. Every place below is in the pixels of the drawing (1365 wide); the game counts in 0.75 of that.
import sys, json, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, label
MODE=sys.argv[1]; K={'stand':1,'bust':2,'face':4}[MODE]; X0,Y0,WW,HH={1:(0,0,1024,1500),2:(90,0,880,800),4:(390,0,400,350)}[K]; D=W_+'nim/bram/'; OUT=W_+'nim/anime/rig/m'+MODE[0]; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); Q=0.75
C=Image.open(D+'cut.png'); W,H=WW*K,HH*K; crop=(X0/Q,Y0/Q,(X0+WW)/Q,(Y0+HH)/Q)
if K==1: P=np.asarray(C,np.float32)/255; P=np.dstack([P[...,:3]*P[...,3:],P[...,3]]); P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA); a=P[...,3]; F=P[...,:3]/np.maximum(a,1e-3)[...,None]
else:
    e=Image.open(D+'cut-4x.png').convert('RGB'); ex,ey=100,60 # the enlarged part starts here
    F=np.asarray(e.transform((W,H),Image.AFFINE,((WW/Q*4)/W,0,(crop[0]-ex)*4,0,(HH/Q*4)/H,(crop[1]-ey)*4),Image.BICUBIC),np.float32)/255; a=np.asarray(C.getchannel('A').transform((W,H),Image.AFFINE,((WW/Q)/W,0,crop[0],0,(HH/Q)/H,crop[1]),Image.BICUBIC),np.float32)/255; a=G(a,0.5*K); a=sm(0.20,0.80,a)
y,x=np.mgrid[0:H,0:W].astype(np.float32); x=(x/K+X0)/Q; y=(y/K+Y0)/Q; k=K*Q
def poly(P,blur=0.8): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(P,float)*Q-(X0,Y0))*K*16).astype(np.int32)],1,cv2.LINE_8,4); return G(m.astype(np.float32),blur*K)
def blob(cx,cy,rx,ry,r=0): c,s=np.cos(r),np.sin(r); u=((x-cx)*c+(y-cy)*s)/rx; v=(-(x-cx)*s+(y-cy)*c)/ry; return np.clip((1-np.hypot(u,v))*min(rx,ry)*k/1.6+0.5,0,1)
def save(n,A,box=None):
    if box: x0,y0,x1,y1=[int(round(v)) for v in ((box[0]-X0)*K,(box[1]-Y0)*K,(box[2]-X0)*K,(box[3]-Y0)*K)]; A=A[max(0,y0):y1,max(0,x0):x1]
    Image.fromarray((A.clip(0,1)*255).astype(np.uint8)).save(OUT+'-'+n+'.png')
a=a*(1-poly([(1100,1846),(1150,1838),(1190,1862),(1290,1868),(1290,1910),(1060,1910),(1060,1852)],0.4)) if K==1 else a # the painted shadow under the hammer
if K==1: strap=poly([(437,1828),(478,1810),(492,1794),(490,1816),(470,1826),(444,1838)],0.5); a=np.maximum(a,strap*0.96)
A=np.dstack([F,a]).astype(np.float32); BD=A.copy(); big=lambda A,least=600: (lambda l:A.__setitem__((Ellipsis,3),A[...,3]*np.isin(l,np.flatnonzero((lambda s:np.where(np.arange(len(s))==0,0,s))(np.bincount(l.ravel()))>least*K*K))))(label(A[...,3]>0.05)[0])
def grow(st): # bare skin under the wrappings, grown out of the arm beside it
    skin=(BD[...,3]>0.97)&(MX(st,3)>0)&(BD[...,0]-BD[...,2]>0.16)&(BD[...,0]>0.55); near=MX((st>0.01).astype(np.uint8),6*K+1)>0; hole=((st>0.01)|near)&~skin; b=(np.clip(BD[...,:3],0,1)*255).astype(np.uint8); tone=np.median(b[skin],0) if skin.any() else np.array((205,130,95)); b=np.where((near&~skin)[...,None],tone.astype(np.uint8),b); f=G(b.astype(np.float32),(3*K,3*K,0))/255; n_=(st*(1-BD[...,3]))[...,None]; BD[...,:3]=BD[...,:3]*(1-n_)+f*n_; BD[...,3]=np.maximum(BD[...,3],st)
if K<4:
    # the raised hand: it turns at the frayed end of its wrappings, over the bare elbow
    arm=poly([(150,390),(330,390),(352,480),(376,542),(431,592),(456,628),(467,652),(467,690),(442,706),(415,716),(374,723),(342,706),(316,660),(286,612),(226,566),(150,480)],0.5); FA=A.copy(); FA[...,3]*=arm; big(FA); BD[...,3]*=1-np.clip(arm*1.04,0,1); wipe=(MX(arm,9*K+1 if (9*K)%2==0 else 9*K)>0.3)*(x<455)*(y<690)+(MX(arm,5)>0.3)*(x<372); BD[...,3]*=1-np.clip(G(wipe.astype(np.float32),0.4*K),0,1)
    grow(blob(436,676,54,47,0.5)); save('arm',FA,(118,290,372,552))
    # the other forearm, with the hammer in its hand
    ham=poly([(1112,762),(1082,766),(1050,782),(1026,790),(1014,812),(1010,840),(1006,880),(1040,905),(1100,960),(1120,1040),(1080,1640),(984,1660),(984,1757),(1046,1810),(1062,1850),(1062,1900),(1330,1900),(1330,880),(1180,800)],0.5); FH=A.copy(); FH[...,3]*=ham; big(FH); BD[...,3]*=1-np.clip(ham*1.04,0,1); w2=(MX(ham,5)>0.3)*(x>1020); BD[...,3]*=1-np.clip(G(w2.astype(np.float32),0.4*K),0,1)
    grow(blob(1048,806,50,40,0.6)); save('ham',FH,(740,566,970,1410 if K==1 else 800)); big(BD)
    if K==1: # the hot end of the hammer, to glow by itself
        g=np.clip((F[...,0]-F[...,2]-0.42)*3,0,1)*poly([(1170,1690),(1290,1690),(1290,1870),(1160,1870)],2); g=np.clip(g+G(g,7)*0.8,0,1); save('hamglow',np.dstack([np.ones((H,W,3))*np.array((1.0,0.62,0.22)),g*np.clip(G(a,2)*1.2,0,1)*np.clip(G(ham,2),0,1)]).astype(np.float32),(740,566,970,1410))
save('body',BD)
# ---- joints: hair and loose cloth sway, the head turns, the face looks round
hz=poly([(590,60),(980,60),(980,240),(940,330),(916,440),(850,460),(842,380),(836,300),(826,232),(800,196),(742,166),(706,204),(676,262),(674,372),(650,402),(596,340)],4); h=G((hz>0.35).astype(np.float32),6*K)*sm(84,236,np.hypot(x-768,y-236))*0.44; head=sm(446,408,y)*sm(575,610,x)*sm(985,950,x); head=np.maximum(head*(1-poly([(560,470),(700,398),(730,440),(840,440),(880,400),(960,470)],3)),(hz>0.4)*1.0)
tail=poly([(862,585),(962,560),(962,775),(862,775)],5)*sm(590,765,y)*0.55; hem=poly([(500,1080),(1012,1080),(1012,1260),(900,1330),(770,1385),(640,1310),(500,1300)],5)*sm(1070,1330,y)*0.50; rope=poly([(694,985),(746,985),(746,1185),(694,1185)],4)*sm(985,1170,y)*0.42; c=np.maximum(np.maximum(tail,hem),rope)
face=np.sqrt(np.clip(1-((x-752)/98)**2-((y-318)/128)**2,0,1)); f8=lambda q:Image.fromarray((np.clip(G(q.astype(np.float32),3*K),0,1)*255).astype(np.uint8)).resize((W//(4*K),H//(4*K)),Image.BILINEAR); z=np.zeros((H,W),np.float32)
Image.merge('RGB',[f8(h),f8(c),f8(face)]).save(OUT+'-body-map.png'); Image.merge('RGB',[f8(G(head.astype(np.float32),6*K)),f8(z),f8(z)]).save(OUT+'-body-bone.png'); print(MODE,(W,H))
