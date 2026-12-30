import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# A hero in the middle of a step, taken apart so that the step can go on: walk.py nim   Needs `sit.py walk-nim` (the figure without its paper) and walk_<who>.py, which says where everything is.
# Out come: the body with both legs taken off and whatever was behind them painted in; one leg in three pieces (thigh, boot, foot), and the same again in shadow for the far side; two forearms; and what hangs in front of the legs.
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as DT
N=sys.argv[1]; D=W_+'nim/walk/'; OUT=W_+'nim/anime/rig/walk-'+N; P0=np.asarray(Image.open(D+N+'-out.png').convert('RGBA'),np.float32)/255; F,a=P0[...,:3].copy(),P0[...,3].copy(); H,W=a.shape; y,x=np.mgrid[:H,:W].astype(np.float32); INK=np.float32((0.055,0.030,0.035)); sm=lambda p,q,v:(lambda t:t*t*(3-2*t))(np.clip((v-p)/(q-p),0,1))
def poly(P,blur=0): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(P,float)*16).astype(np.int32)],1,cv2.LINE_AA if 0 else cv2.LINE_8,4); return G(m.astype(np.float32),blur) if blur else m.astype(np.float32)
def line(P,w,col=INK,closed=False): m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.round(np.array(P,float)*16).astype(np.int32)],closed,255,int(w),cv2.LINE_AA,4); return m.astype(np.float32)/255
def over(A,col,m): A[...,:3]=A[...,:3]*(1-m[...,None])+np.float32(col)*m[...,None]; A[...,3]=np.maximum(A[...,3],m); return A # a stroke or a patch on top
def spline(P,n=12): P=[np.array(p,float) for p in P]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; return [tuple(0.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(-P[i-1]+3*P[i]-3*P[i+1]+P[i+2])*t**3)) for i in range(1,len(P)-2) for t in [k/n for k in range(n)]]+[tuple(P[-2])]
def lift(m): return np.dstack([F,a*m]).astype(np.float32) # a piece of the picture
def fillin(mask): # the hole takes the colours round it, softly
    I=(F.clip(0,1)*255).astype(np.uint8); k=4; s=cv2.resize(I,(W//k,H//k),interpolation=cv2.INTER_AREA); q=cv2.resize(mask.astype(np.uint8),(W//k,H//k),interpolation=cv2.INTER_NEAREST); q=cv2.dilate(q,np.ones((3,3),np.uint8)); return cv2.resize(cv2.inpaint(s,q,5,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
def save(n,A,box=None,dark=None):
    A=A.copy(); 
    if dark is not None: A[...,:3]*=np.float32(dark)
    x0,y0,x1,y1=box or (0,0,W,H); x0,y0,x1,y1=[int(v)//2*2 for v in(x0,y0,x1,y1)]; q=A[y0:y1,x0:x1]; P=np.dstack([q[...,:3]*q[...,3:],q[...,3]]).astype(np.float32); P=cv2.resize(cv2.GaussianBlur(P,(0,0),0.45),((x1-x0)//2,(y1-y0)//2),interpolation=cv2.INTER_AREA); P[...,:3]/=np.maximum(P[...,3:],1e-3); Image.fromarray((P.clip(0,1)*255).astype(np.uint8)).save(OUT+n+'.png'); print(n or 'body',[v/2 for v in(x0,y0,x1-x0,y1-y0)])
def maps(hair,cloth,face,skull,limb,jaw=None): f8=lambda m:Image.fromarray((G(np.clip(m,0,1).astype(np.float32),3)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR); Z=np.zeros((H,W),np.float32); fx,fy,rx,ry=face; Image.merge('RGB',[f8(hair),f8(cloth),f8(np.sqrt(np.clip(1-((x-fx)/rx)**2-((y-fy)/ry)**2,0,1)))]).save(OUT+'-map.png'); Image.merge('RGB',[f8(skull),f8(limb),f8(Z if jaw is None else jaw)]).save(OUT+'-bone.png')
exec(open(os.path.dirname(os.path.abspath(__file__))+'/walk_%s.py'%N).read())
