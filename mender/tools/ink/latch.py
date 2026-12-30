import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# Mr Latch, from the approved drawing: paper.py takes him out of the painting along his outline, enlarge.py makes the close-ups sharp, and this takes him apart and bakes the joints.
# latch.py stand|bust|face   Writes rig/l<s|b|f>l-*.png. Every place below is in the pixels of the drawing (1354 wide); the game counts in 0.75 of that.
# Layers: the rest of him (body), and in front of it the raised arm with the great key (arm, turns at the shoulder). There is nothing behind his glasses, so he does not blink.
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, label, distance_transform_edt as DT
MODE=sys.argv[1]; K={'stand':1,'bust':2,'face':4}[MODE]; X0,Y0,WW,HH={'stand':(0,0,1024,1500),'bust':(100,0,930,800),'face':(440,0,400,384)}[MODE]; D=W_+'nim/latch/'; OUT=W_+'nim/anime/rig/l'+MODE[0]+'l'; Q=0.75; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); W,H=WW*K,HH*K; crop=(X0/Q,Y0/Q); C=Image.open(D+'cut.png'); u8=lambda A:(np.clip(A,0,1)*255).astype(np.uint8)
if K==1: P=np.asarray(C,np.float32)/255; P=np.dstack([P[...,:3]*P[...,3:],P[...,3]]); M=np.float32([[Q,0,0],[0,Q,0]]); P=cv2.warpAffine(cv2.GaussianBlur(P,(0,0),0.35),M,(W,H),flags=cv2.INTER_AREA); a=P[...,3]; F=P[...,:3]/np.maximum(a,1e-3)[...,None]
else:
    e=Image.new('RGB',(5416,(1160-40)*4)); [e.paste(Image.open(D+'p%d-4x.png'%i).convert('RGB').crop((0,0 if not i else 60,5416,1600)),(0,(yq-40)*4+(0 if not i else 60))) for i,yq in enumerate((40,400,760))]; T=(4/(Q*K),0,crop[0]*4,0,4/(Q*K),(crop[1]-40)*4); F=np.asarray(e.transform((W,H),Image.AFFINE,T,Image.BICUBIC),np.float32)/255; t=(1/(Q*K),0,crop[0],0,1/(Q*K),crop[1]); a=np.asarray(C.getchannel('A').transform((W,H),Image.AFFINE,t,Image.BICUBIC),np.float32)/255; a=sm(0.22,0.78,G(a,0.5*K)); f0=np.asarray(C.convert('RGB').transform((W,H),Image.AFFINE,t,Image.BICUBIC),np.float32)/255; rim=((a>0.02)&(a<0.985))[...,None]; F=np.where(rim,np.minimum(F*a[...,None]+f0*(1-a[...,None]),f0+0.1),F)
y,x=np.mgrid[0:H,0:W].astype(np.float32); x=(x/K+X0)/Q; y=(y/K+Y0)/Q
def poly(P,blur=0.45): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(P,float)*Q-(X0,Y0))*K*16).astype(np.int32)],1,cv2.LINE_8,4); return G(m.astype(np.float32),blur*K) if blur else m.astype(np.float32)
def save(n,A,box=None):
    if box: x0,y0,x1,y1=[int(round(v)) for v in((box[0]-X0)*K,(box[1]-Y0)*K,(box[2]-X0)*K,(box[3]-Y0)*K)]; Z=np.zeros((y1-y0,x1-x0,4),np.float32); a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x1),min(H,y1); Z[b0-y0:b1-y0,a0-x0:a1-x0]=A[b0:b1,a0:a1]; A=Z
    Image.fromarray(u8(A)).save(OUT+'-'+n+'.png')
def spread(A,where,px): # let a layer run on under the one in front of it, so that nothing shows when they move apart
    solid=A[...,3]>0.9; d,(iy,ix)=DT(~solid,return_indices=True); m=(d<px*K)&(where>0.5); A[...,:3]=np.where((A[...,3:]<0.9)&(d[...,None]<px*K+2),A[iy,ix,:3],A[...,:3]); A[...,3]=np.maximum(A[...,3],G(m.astype(np.float32),0.4*K)*(where>0.5))
A=np.dstack([F,a]).astype(np.float32); seam=[(700,404),(708,424),(712,450),(711,480),(706,515),(698,545),(690,574),(684,590)] # where the sleeve is sewn on
arm=poly([(120,40),(330,40),(420,330),(560,400),(690,396)]+seam+[(640,580),(500,560),(440,520),(560,1300),(120,1300)])
FA=A.copy(); FA[...,3]*=arm; BD=A.copy(); BD[...,3]*=1-np.clip(arm*1.04,0,1)
l,n=label(BD[...,3]>0.05); s=np.bincount(l.ravel()); s[0]=0; BD[...,3]*=np.isin(l,np.flatnonzero(s>900*K*K))
under=poly([(700,412),(660,424),(640,470),(644,540),(676,566),(700,560),(720,480)],0); under=np.maximum(under,((x-705)**2+(y-469)**2<70**2)&(x<712))*(A[...,3]>0.6); spread(BD,under,76); BD[...,:3]=np.where((under>0.5)[...,None]&(x<704)[...,None],BD[...,:3]*0.62,BD[...,:3]) # the coat goes on under the sleeve, in its own shade
top=poly([(690,398),(716,410),(738,440),(738,500),(716,560),(684,590)],0); spread(FA,top*(A[...,3]>0.6),20); FA[...,3]*=1-np.clip((x-712)/16,0,1)*(x>640) # and the sleeve a little way over the coat
if K<4: save('arm',FA,(110,50,550,950 if K==1 else 800))
save('body',BD if K<4 else A); f8=lambda q:Image.fromarray(u8(G(q.astype(np.float32),3*K))).resize((W//(4*K),H//(4*K)),Image.BILINEAR); z=np.zeros((H,W),np.float32)
tails=poly([(560,1250),(690,980),(735,1000),(700,1300),(660,1700),(530,1620)],10)*np.clip((y-1040)/560,0,1)**1.2+poly([(930,960),(1020,950),(1235,1500),(1190,1640),(1060,1710),(990,1400)],10)*np.clip((y-1040)/560,0,1)**1.2; ring=poly([(615,985),(730,985),(730,1105),(615,1105)],5)*np.clip((y-960)/130,0,1)*0.9; cloth=np.clip(tails+ring,0,1)
skull=poly([(745,428),(745,140),(965,140),(965,428),(912,420),(858,432),(806,420)],4)*sm(440,398,y); face=np.sqrt(np.clip(1-((x-852)/82)**2-((y-318)/118)**2,0,1)); Image.merge('RGB',[f8(z),f8(cloth),f8(face)]).save(OUT+'-body-map.png'); Image.merge('RGB',[f8(skull),f8(z),f8(z)]).save(OUT+'-body-bone.png'); print(MODE,(W,H))
