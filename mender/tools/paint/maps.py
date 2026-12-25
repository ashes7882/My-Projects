# Which parts of each painting may move: red = hair, green = coat, blue = how much it rises with her breath.
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as edt, maximum_filter
import matplotlib.colors as mc
d=sys.argv[1]+'/'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def go(name,src,face,rface,hair_ok,coat_ok,breath,S=3,bg=None):
    A=np.asarray(Image.open(src).convert('RGBA'),np.float32)/255; H,W=A.shape[:2]; h=mc.rgb_to_hsv(A[...,:3]); hue,sat,val=h[...,0]*360,h[...,1],h[...,2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); al=A[...,3]
    fd=np.hypot((xx-face[0])/rface[0],(yy-face[1])/rface[1]); hair=((hue<27)|(hue>350))&(sat>0.62)&(val>0.14)&(al>0.3)&hair_ok(xx,yy); hair=G(hair.astype(np.float32),5)>0.45; loose=sm(1.0,2.6,fd)*sm(0,1,edt(hair)>0); hw=G(maximum_filter((hair*loose).astype(np.float32),int(H/120)|1),H/150)
    coat=(hue>27)&(hue<52)&(sat>0.5)&(al>0.3)&coat_ok(xx,yy); coat=G(coat.astype(np.float32),7)>0.4; cw=G(coat*np.clip(coat_ok.w(xx,yy),0,1).astype(np.float32),13); still=G((fd<1.15).astype(np.float32),8); hw*=1-still; cw*=1-still; br=np.clip(breath(xx,yy),0,1)
    m=np.dstack([hw,cw,br]); Image.fromarray((m*255).clip(0,255).astype(np.uint8)).resize((W//S,H//S),Image.BILINEAR).save(d+name+'-map.png'); v=A[...,:3]*0.35+np.dstack([hw,cw,br*0.4])*0.75; Image.fromarray((v.clip(0,1)*255).astype(np.uint8)).resize((int(W*700/H),700)).save(d+name+'-mapv.png'); print(name,(W,H))
class C:
    def __init__(s,f,w): s.f,s.w=f,w
    def __call__(s,x,y): return s.f(x,y)
go('stand',d+'stand.png',(418,150),(52,72),lambda x,y:(y<450)&~((y>255)&(x>250)&(x<560))&~((x<175)&(y>240)),C(lambda x,y:(y>420)&~((x>205)&(x<600)&(y>480)&(y<1000)),lambda x,y:sm(480,1100,y)),lambda x,y:sm(620,380,y))
go('face',d+'src/3.webp',(655,315),(150,215),lambda x,y:(y<1050)&~((x>470)&(y>500))&~((x>300)&(y>700))&~((x>250)&(y>830)),C(lambda x,y:(y>760),lambda x,y:sm(800,1500,y)*0.7),lambda x,y:sm(1250,760,y))
go('jar',d+'src/4.webp',(690,215),(105,130),lambda x,y:(y<530)&~((x>470)&(y>290))&~((x>395)&(y>430))&~((x<330)&(y>395))&(x>20),C(lambda x,y:((x<430)|(x>740))&~((x>780)&(y<640)&(x<1300))&~(x>1160),lambda x,y:np.maximum(sm(430,120,x),sm(600,860,y)*(x>740))),lambda x,y:sm(900,300,y)*0.6)
