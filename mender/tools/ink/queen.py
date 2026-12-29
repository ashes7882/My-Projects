import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# The Cold Queen, from the approved drawing: cutout.py and queencut.py take her out of the painting, enlarge.py makes the close-ups sharp, and this puts the arm with the staff on a layer of its own, behind the veil, and bakes the joints.
# queen.py stand|bust|face   Writes rig/q<s|b|f>v-*.png. Every place below is in the pixels of the drawing (1365 wide); the game counts in 0.75 of that.
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, label, distance_transform_edt as DT
MODE=sys.argv[1]; K={'stand':1,'bust':2,'face':4}[MODE]; X0,Y0,WW,HH={1:(0,0,1024,1500),2:(45,0,765,750),4:(390,0,400,350)}[K]; D=W_+'nim/queen/'; OUT=W_+'nim/anime/rig/q'+MODE[0]+'v'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); Q=0.75
C=Image.open(D+'cut2.png'); W,H=WW*K,HH*K; crop=(X0/Q,Y0/Q,(X0+WW)/Q,(Y0+HH)/Q)
if K==1: P=np.asarray(C,np.float32)/255; P=np.dstack([P[...,:3]*P[...,3:],P[...,3]]); P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA); a=P[...,3]; F=P[...,:3]/np.maximum(a,1e-3)[...,None]
else:
    e=Image.new('RGB',(4080,3840)); e.paste(Image.open(D+'p0-4x.png').convert('RGB'),(0,0)); e.paste(Image.open(D+'p1-4x.png').convert('RGB').crop((0,120,4080,2000)),(0,1960)); ex,ey=60,40 # the enlarged part starts here
    F=np.asarray(e.transform((W,H),Image.AFFINE,((WW/Q*4)/W,0,(crop[0]-ex)*4,0,(HH/Q*4)/H,(crop[1]-ey)*4),Image.BICUBIC),np.float32)/255; a=np.asarray(C.getchannel('A').transform((W,H),Image.AFFINE,((WW/Q)/W,0,crop[0],0,(HH/Q)/H,crop[1]),Image.BICUBIC),np.float32)/255; a=G(a,0.5*K)
    f0=np.asarray(C.convert('RGB').transform((W,H),Image.AFFINE,((WW/Q)/W,0,crop[0],0,(HH/Q)/H,crop[1]),Image.BICUBIC),np.float32)/255; rim=(a<0.985)[...,None]; F=np.where(rim,F*a[...,None]**2+f0*(1-a[...,None]**2),F); a=np.where(a>0.86,sm(0.0,0.96,a),a) # no grey paper left in the edge, or in the veil
y,x=np.mgrid[0:H,0:W].astype(np.float32); x=(x/K+X0)/Q; y=(y/K+Y0)/Q
def poly(P,blur=0.8): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(P,float)*Q-(X0,Y0))*K*16).astype(np.int32)],1,cv2.LINE_8,4); return G(m.astype(np.float32),blur*K)
def save(n,A,box=None):
    if box: x0,y0,x1,y1=[int(round(v)) for v in ((box[0]-X0)*K,(box[1]-Y0)*K,(box[2]-X0)*K,(box[3]-Y0)*K)]; A=A[max(0,y0):y1,max(0,x0):x1]
    Image.fromarray((A.clip(0,1)*255).astype(np.uint8)).save(OUT+'-'+n+'.png'); return A.shape
A=np.dstack([F,a]).astype(np.float32); BD=A.copy(); BOX=(82,70,480,876)
if K<4: # the arm with the staff, and the sleeve that hangs from it: it turns at the shoulder, under the veil
    arm=poly([(50,80),(380,80),(430,520),(500,552),(556,544),(588,590),(602,614),(560,640),(536,668),(521,720),(516,900),(505,1000),(470,1175),(395,1175),(50,1175)],0.5); stub=poly([(540,540),(636,566),(640,640),(556,650)],1.0); FA=A.copy(); FA[...,3]*=np.clip(np.maximum(arm,stub),0,1); BD[...,3]*=1-np.clip(arm*1.04,0,1); w=(MX(arm,15*K if (15*K)%2 else 15*K+1)>0.3)*(x<546)*(y>541)*(y<1010); BD[...,3]*=1-np.clip(G(w.astype(np.float32),0.4*K),0,1); BD[...,3]*=np.hypot(x-608,y-1706)>19
    for M in(FA,BD): l,n=label(M[...,3]>0.05); s=np.bincount(l.ravel()); s[0]=0; M[...,3]*=np.isin(l,np.flatnonzero(s>900*K*K))
    print('arm',save('arm',FA,BOX)); staff=poly([(80,80),(230,80),(290,560),(380,880),(330,890),(240,600),(80,260)],3); g=np.clip((F.min(-1)-0.50)*3.0,0,1)*np.clip((F[...,2]-F[...,0])*7,0,1); g=np.clip(g+G(g,6*K)*0.9,0,1)*np.clip(G(a,2*K)*1.3,0,1)*staff; save('armglow',np.dstack([np.ones((H,W,3))*np.array((0.66,0.86,1.0)),g]).astype(np.float32),BOX)
save('body',BD)
# ---- joints: the veil, the hem and the other sleeve sway; the head turns and takes the crown with it; the face looks round
vl=poly([(640,250),(600,330),(490,520),(560,580),(560,800),(660,800),(660,640),(690,470),(690,280)],4)*sm(300,720,y)*sm(700,640,x)*0.55; vr=poly([(845,250),(890,300),(1040,590),(1010,660),(930,640),(925,800),(870,800),(880,640),(850,470)],4)*sm(300,700,y)*sm(850,900,x)*0.45; h=np.maximum(vl,vr)
hem=(poly([(400,1050),(640,1050),(660,1300),(620,1800),(380,1800)],6)+poly([(790,1050),(1090,1050),(1090,1800),(800,1800)],6))*sm(1050,1760,y)*0.62; sl=poly([(900,740),(1070,740),(1070,1240),(940,1240)],5)*sm(740,1210,y)*0.55; c=np.maximum(np.clip(hem,0,1),sl)
head=sm(470,425,y)*sm(600,650,x)*sm(925,880,x); head=np.maximum(head,(y<300)*1.0); face=np.sqrt(np.clip(1-((x-764)/86)**2-((y-330)/104)**2,0,1)); f8=lambda q:Image.fromarray((np.clip(G(q.astype(np.float32),3*K),0,1)*255).astype(np.uint8)).resize((W//(4*K),H//(4*K)),Image.BILINEAR); z=np.zeros((H,W),np.float32)
Image.merge('RGB',[f8(h),f8(c),f8(face)]).save(OUT+'-body-map.png'); Image.merge('RGB',[f8(G(head.astype(np.float32),7*K)),f8(z),f8(z)]).save(OUT+'-body-bone.png'); print(MODE,(W,H))
