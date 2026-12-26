import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
# Her raised hand and cuff, close up, for the moment the sun mark burns in. From src/stand.webp enlarged four times:
# enlarge.py src/stand.webp arm4.png 110 0 480 540
import numpy as np
from attacks import cut, poly, save, out, sm, G, hsv, unfringe, crumbs, maximum_filter, d
W_,H_=1110,1620; A=unfringe(cut(d+'arm4.png',(W_,H_))); sh=A.shape[:2]; y,x=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32); H,Sa,V=hsv(A)
coin=[(700,50),(880,50),(880,250),(740,296),(664,290),(655,286),(640,279),(615,269),(592,263),(583,256),(588,236),(601,216),(608,207),(617,193),(626,174),(660,146),(690,110)]
A[...,3]*=1-np.clip(poly(sh,[(a*0.75,b*0.75) for a,b in coin],0.7),0,1); hole=(Sa<0.16)&(V>0.60)&(x<520)&(y>100)&(y<420); hole=maximum_filter((G(hole.astype(np.float32),0.6)>0.5).astype(np.float32),3); A[...,3]*=1-np.clip(G(hole,0.6),0,1) # paper showing between the fingers
from scipy.ndimage import label
l,n=label(A[...,3]>0.30); z=np.bincount(l.ravel()); z[0]=0; A[...,3]*=np.clip(G(maximum_filter((l==z.argmax()).astype(np.float32),3),0.5)*1.2,0,1) # one piece: no specks
save('wrist',A)
red=((H<24)|(H>346))&(Sa>0.55)&(V>0.36)&(x>680)&(y<930); hair=G(maximum_filter((G(red.astype(np.float32),4)>0.35).astype(np.float32),15),7)*sm(1060,730,x)
arm=np.clip(poly(sh,[(0,0),(640,0),(640,870),(530,930),(450,1035),(440,1330),(0,1330)],10),0,1)*sm(1310,1010,y); z=x*0
out('wrist',sh,[hair,z,z,z,arm,z]); print(sh,'alpha at the edges',[round(float(e.max()),2) for e in(A[0,:,3],A[:,0,3],A[-1,:,3],A[:,-1,3])])
