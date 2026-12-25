import sys; ROOT = sys.argv[1].rstrip('/')
# Finishes the beasts (golden eyes and threads, a little glow) and bakes their maps, as rig.py does for Nim.
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
b=ROOT+'/beast/'; o=ROOT+'/rig/'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def grade(n):
    A=np.asarray(Image.open(b+n+'-f.png').convert('RGBA'),np.float32)/255; r,g,bl=A[...,0],A[...,1],A[...,2]; e=sm(0.7,0.9,r)*sm(0.12,0.25,r-bl)*sm(0.02,0.12,r-g)*A[...,3]; L=np.clip((g-0.35)/0.4,0,1)[...,None]; gold=np.array((1,0.42,0.05))*(1-L)+np.array((1,0.80,0.30))*L; C=A[...,:3]*(1-e[...,None])+gold*e[...,None]
    maw=sm(0.35,0.5,r)*(g<0.3)*(bl<0.2)*A[...,3]; yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]
    if maw.sum()>300: cx,cy=(maw*xx).sum()/maw.sum(),(maw*yy).sum()/maw.sum(); d=np.hypot((xx-cx)/60,(yy-cy)/22); C=C*(1-0.75*(maw*np.clip(1.15-d,0,1))[...,None])
    gl=np.stack([G(e*c,5)+0.6*G(e*c,14) for c in (1,0.45,0.08)],-1); C=1-(1-C)*(1-np.clip(gl*0.75,0,0.9)*A[...,3:]); al=np.maximum(A[...,3],np.clip(gl[...,0]*0.35,0,0.5)); C=np.where(A[...,3:]>0.05,C,np.array((1,0.5,0.1))); return np.dstack([C,al]).clip(0,1)
def put(n,A,h,c,f,hd,lb): Image.fromarray((A*255).astype(np.uint8)).save(o+n+'.png'); H,W=A.shape[:2]; q=lambda a:Image.fromarray((np.clip(G(a.astype(np.float32),3),0,1)*255).astype(np.uint8)).resize((W//2,H//2),Image.BILINEAR); Image.merge('RGB',[q(h),q(c),q(f)]).save(o+n+'-map.png'); Image.merge('RGB',[q(hd),q(lb),q(h*0)]).save(o+n+'-bone.png'); print(n,W,H)
A=grade('fibfox'); H,W=A.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(np.float32); P=np.array([(135,335),(92,285),(72,225),(75,150),(110,85),(165,45),(225,22)],float); best=np.full((H,W),1e9); U=np.zeros((H,W))
for i in range(len(P)-1): a,c=P[i],P[i+1]; t=np.clip(((x-a[0])*(c-a)[0]+(y-a[1])*(c-a)[1])/((c-a)@(c-a)),0,1); D=np.hypot(x-a[0]-t*(c-a)[0],y-a[1]-t*(c-a)[1]); U=np.where(D<best,(i+t)/(len(P)-1),U); best=np.minimum(best,D)
tail=(1-sm(80,100,best))*(1-sm(222,244,x))*(1-sm(300,350,y)*sm(110,150,x)); lb=tail*sm(0.0,0.3,U); ear=sm(185,70,y)*(x>222); hd=(1-sm(0.86,1.25,np.hypot((x-370)/150,(y-205)/165)))*sm(218,250,x); put('fib',A,np.maximum(tail*U*0.85,ear*0.22)+0.05,x*0,np.sqrt(np.clip(1-((x-390)/85)**2-((y-250)/75)**2,0,1)),hd,lb)
A=grade('whopbeast'); H,W=A.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(np.float32); hd=np.maximum((1-sm(0.72,1.3,np.hypot((x-335)/125,(y-190)/135)))*sm(215,275,x),((x>168)&(x<292)&(y<150)&(y<60+(x-168)*0.9)).astype(np.float32)); jaw=sm(240,260,y)*sm(300,326,x)*sm(424,410,x)*(1-sm(284,304,y)); loose=np.maximum(sm(165,10,x)*(y<160),sm(452,528,x)*(y<262)); put('whopper',A,loose+0.09,x*0,np.sqrt(np.clip(1-((x-345)/80)**2-((y-200)/70)**2,0,1)),hd,jaw)
