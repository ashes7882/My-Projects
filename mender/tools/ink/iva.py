import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# Iva, from the approved drawing: cutout.py and icehand.py take her out of the painting, enlarge.py makes the close-ups sharp, and this puts the forearm of ice on a layer of its own and bakes the joints. The ring of shards is not here: the game draws it, so it can turn.
# iva.py stand|bust|face   Writes rig/i<s|b|f>v-*.png. Every place below is in the pixels of the drawing (1365 wide); the game counts in 0.75 of that.
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, label
MODE=sys.argv[1]; K={'stand':1,'bust':2,'face':4}[MODE]; X0,Y0,WW,HH={1:(0,0,1024,1500),2:(165,0,810,750),4:(400,0,420,360)}[K]; D=W_+'nim/iva/'; OUT=W_+'nim/anime/rig/i'+MODE[0]+'v'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); Q=0.75
C=Image.open(D+'cut2.png'); W,H=WW*K,HH*K; crop=(X0/Q,Y0/Q,(X0+WW)/Q,(Y0+HH)/Q)
if K==1: P=np.asarray(C,np.float32)/255; P=np.dstack([P[...,:3]*P[...,3:],P[...,3]]); P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA); a=P[...,3]; F=P[...,:3]/np.maximum(a,1e-3)[...,None]
else:
    e=Image.new('RGB',(4320,3680)); e.paste(Image.open(D+'p0-4x.png').convert('RGB'),(0,0)); e.paste(Image.open(D+'p1-4x.png').convert('RGB').crop((0,80,4320,1920)),(0,1840)); ex,ey=220,80 # the enlarged part starts here
    F=np.asarray(e.transform((W,H),Image.AFFINE,((WW/Q*4)/W,0,(crop[0]-ex)*4,0,(HH/Q*4)/H,(crop[1]-ey)*4),Image.BICUBIC),np.float32)/255; a=np.asarray(C.getchannel('A').transform((W,H),Image.AFFINE,((WW/Q)/W,0,crop[0],0,(HH/Q)/H,crop[1]),Image.BICUBIC),np.float32)/255; a=G(a,0.5*K); a=sm(0.20,0.80,a)
    f0=np.asarray(C.convert('RGB').transform((W,H),Image.AFFINE,((WW/Q)/W,0,crop[0],0,(HH/Q)/H,crop[1]),Image.BICUBIC),np.float32)/255; rim=((a>0.02)&(a<0.98))[...,None]; F=np.where(rim,F*a[...,None]+f0*(1-a[...,None]),F) # no grey paper left in the edge
y,x=np.mgrid[0:H,0:W].astype(np.float32); x=(x/K+X0)/Q; y=(y/K+Y0)/Q
def poly(P,blur=0.8): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(P,float)*Q-(X0,Y0))*K*16).astype(np.int32)],1,cv2.LINE_8,4); return G(m.astype(np.float32),blur*K)
def save(n,A,box=None):
    if box: x0,y0,x1,y1=[int(round(v)) for v in ((box[0]-X0)*K,(box[1]-Y0)*K,(box[2]-X0)*K,(box[3]-Y0)*K)]; A=A[max(0,y0):y1,max(0,x0):x1]
    Image.fromarray((A.clip(0,1)*255).astype(np.uint8)).save(OUT+'-'+n+'.png')
A=np.dstack([F,a]).astype(np.float32); BD=A.copy(); BOX=(168,338,432,566)
if K<4: # the forearm of ice: it turns at the elbow, over the elbow itself
    arm=poly([(225,440),(420,440),(470,560),(541,634),(549,652),(562,690),(562,722),(572,752),(480,752),(380,640),(225,540)],0.5); FA=A.copy(); FA[...,3]*=arm; keep=poly([(512,625),(552,642),(572,752),(512,752)],2.0); BD[...,3]*=1-np.clip(arm*1.04,0,1)*(1-keep*(x>520)); w=(MX(arm,9)>0.3)*(x<512); BD[...,3]*=1-np.clip(G(w.astype(np.float32),0.4*K),0,1)
    l,n=label(BD[...,3]>0.05); s=np.bincount(l.ravel()); s[0]=0; BD[...,3]*=np.isin(l,np.flatnonzero(s>900*K*K)); save('arm',FA,BOX)
    g=np.clip((F.min(-1)-0.62)*3.2,0,1)*np.clip((F[...,2]-F[...,0])*9,0,1); g=np.clip(g+G(g,5*K)*0.7,0,1)*a*arm; save('armglow',np.dstack([np.ones((H,W,3))*np.array((0.62,0.88,1.0)),g]).astype(np.float32),BOX)
save('body',BD)
# ---- joints: the ponytail, the bow, the skirt of ice and the ribbon sway; the head turns; the face looks round
# (one smooth field for everything behind her: it reaches far past the hair, or the ends of it would tear)
t=np.clip(np.hypot((x-862)*0.86,(y-170)*1.0)/640,0,1); back=poly([(850,60),(1000,40),(1365,150),(1365,1010),(1035,1010),(1020,780),(985,690),(955,560),(940,490),(905,450),(884,424),(874,330),(868,230),(850,190)],3); from scipy.ndimage import distance_transform_edt as DT; far=np.clip(DT(back>0.5)/K/Q/46,0,1); far=far*far*(3-2*far); pony=back; bow=back*0
h=G((far*t**1.35*0.95).astype(np.float32),4*K); loose=poly([(630,380),(700,380),(680,520),(640,520)],4)*sm(400,510,y)*0.10; h=np.maximum(h,loose)
skull=poly([(690,250),(640,330),(640,430),(700,470),(740,410),(810,400),(850,430),(880,400),(890,300),(920,230),(930,120),(860,85),(780,90),(720,110),(650,220)],5); head=sm(432,392,y)*sm(600,640,x)*sm(960,900,x)*(skull>0.35); head=np.maximum(G(head.astype(np.float32),5*K),G((pony>0.4).astype(np.float32),5*K)*np.clip(1-t*1.5,0,1)*0.95)
skirt=poly([(460,900),(600,860),(860,860),(985,900),(990,1120),(880,1130),(600,1150),(460,1050)],6)*sm(850,1120,y)*0.50; rib=poly([(940,1040),(1365,1040),(1365,1560),(960,1560),(975,1300),(1000,1200),(950,1110)],4)*sm(1050,1430,y)*0.95; c=np.maximum(skirt,rib)
face=np.sqrt(np.clip(1-((x-742)/84)**2-((y-322)/104)**2,0,1)); f8=lambda q:Image.fromarray((np.clip(G(q.astype(np.float32),3*K),0,1)*255).astype(np.uint8)).resize((W//(4*K),H//(4*K)),Image.BILINEAR); z=np.zeros((H,W),np.float32)
Image.merge('RGB',[f8(h),f8(c),f8(face)]).save(OUT+'-body-map.png'); Image.merge('RGB',[f8(G(head.astype(np.float32),5*K)),f8(z),f8(z)]).save(OUT+'-body-bone.png'); print(MODE,(W,H))
