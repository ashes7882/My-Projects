"""Iva's cut-out, finished by hand: her fingers of ice are too clear for the model, so they are cut along their dark outline, and the scraps of paper between her boots go.
    python icehand.py in.webp cut.png cut2.png"""
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, label, binary_closing, binary_fill_holes
I=np.asarray(Image.open(sys.argv[1]).convert('RGB'),np.float32)/255; C=np.asarray(Image.open(sys.argv[2]),np.float32)/255; a=C[...,3].copy(); F=C[...,:3].copy(); H,W=a.shape; y,x=np.mgrid[:H,:W]
bg=np.median(I[:40].reshape(-1,3),0); d=np.linalg.norm(I-bg,axis=-1); L=I@np.array((.3,.59,.11)); lb=bg@np.array((.3,.59,.11))
def poly(P,b=0.8): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],1); return G(m.astype(np.float32),b)
z=(slice(440,780),slice(210,600)); ink=(L<lb-0.075); ink=binary_closing(ink,iterations=2); free=~ink[z]&(d[z]<0.40); free&=~((L[z]>0.62)); l,n=label(free); e=np.unique(np.r_[l[0],l[:,0],l[-1]]); out=np.isin(l,e[e>0]); s=np.bincount(l.ravel()); solid=~out
solid=binary_fill_holes(solid); l,n=label(solid); s=np.bincount(l.ravel()); s[0]=0; solid=l==s.argmax(); from scipy.ndimage import binary_opening; solid=binary_opening(solid,iterations=1)
hand=poly([(236,502),(255,480),(300,470),(312,466),(330,474),(340,488),(346,480),(344,462),(362,462),(392,492),(424,520),(440,560),(560,640),(560,760),(490,745),(390,615),(300,560),(240,520)],0.6)
an=np.zeros((H,W),np.float32); an[z]=G(solid.astype(np.float32),0.55); an*=np.clip(hand*1.0,0,1); k=np.clip((505-x)/30,0,1)*(x>200)*(y>440)*(y<760); a=a*(1-k)+an*k; F=np.where((k>0.02)[...,None],I*k[...,None]+F*(1-k[...,None]),F); edge=(k>0.02)&(an<0.97)&(an>0.01); near=cv2.erode((I*255).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32)/255; F=np.where(edge[...,None],near,F)
a*=np.hypot(x-397,y-514)>7 # a crumb by the wrist
boots=poly([(600,1420),(960,1420),(960,1960),(600,1960)],0.4)>0.5; flat=(G(d,0.6)<0.045)&boots; l,n=label(flat); s=np.bincount(l.ravel()); s[0]=0; a*=1-np.clip(G(MX(np.isin(l,np.flatnonzero(s>60)),3).astype(np.float32),0.6)*1.3,0,1)
# paper that shows between the strands of her hair
hair=poly([(845,180),(900,180),(960,330),(1100,430),(1285,560),(1285,840),(1000,840),(960,560),(905,440),(868,430),(862,330)],0.4)+poly([(630,300),(705,330),(712,470),(700,520),(655,520),(630,470)],0.4)>0.5; ch=I.max(-1)-I.min(-1); flat=(G(d,0.5)<0.075)&(G(ch,0.5)<0.04)&hair; l,n=label(flat); s=np.bincount(l.ravel()); s[0]=0; pk=np.isin(l,np.flatnonzero(s>22)); grow=MX(pk,5)&(d<0.16)&(ch<0.07); a*=1-np.clip(G((pk|grow).astype(np.float32),0.5)*1.25,0,1)
Z=np.zeros((2000,1365,4),np.float32); Z[:,:W]=np.dstack([F,a]).clip(0,1); Image.fromarray((Z*255).astype(np.uint8)).save(sys.argv[3]) # as wide as Bram's
