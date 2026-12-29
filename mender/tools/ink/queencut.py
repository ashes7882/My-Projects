"""The Cold Queen's cut-out, finished: her coat and sleeves are darker than the paper, so they come back by colour; everything pale (roses, staff, veil) keeps the edge the matting found.
    python queencut.py in.webp cut.png cut2.png"""
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, label, binary_closing, binary_fill_holes
I=np.asarray(Image.open(sys.argv[1]).convert('RGB'),np.float32)/255; C=np.asarray(Image.open(sys.argv[2]),np.float32)/255; a=C[...,3].copy(); F=C[...,:3].copy(); H,W=a.shape; y,x=np.mgrid[:H,:W]
bg=np.median(np.concatenate([I[:60].reshape(-1,3),I[:,:60].reshape(-1,3)]),0); d=np.linalg.norm(I-bg,axis=-1); L=I@np.array((.3,.59,.11),np.float32); lb=float(bg@np.array((.3,.59,.11)))
def poly(P,b=0.8): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],1); return G(m.astype(np.float32),b)
flat=G(d,0.7)<0.045; l,n=label(flat); e=np.unique(np.r_[l[0],l[:,0],l[-1],l[:,-1]]); out=np.isin(l,e[e>0])
dark=(G(L,0.5)<lb-0.075)&~out; l,n=label(dark); s=np.bincount(l.ravel()); s[0]=0; dark=np.isin(l,np.flatnonzero(s>260)); dark=binary_closing(dark,iterations=2); hole=binary_fill_holes(dark)&~dark; l,n=label(hole); s=np.bincount(l.ravel()); s[0]=0; dark|=np.isin(l,np.flatnonzero((s<9000)&(s>0)))
top=y>420; dark&=top # the crown is not cloth: its gaps are real
core=(poly([(650,640),(880,640),(905,900),(960,1300),(1035,1640),(900,1730),(780,1730),(600,1730),(590,1560),(620,1200),(655,1000),(700,860)],1)>0.5)&~out
sleeve=((poly([(398,625),(470,560),(560,560),(604,612),(545,652),(516,760),(512,900),(494,1010),(442,1152),(424,1080),(396,920),(388,780)],0.5)+poly([(330,492),(440,560),(500,546),(552,538),(590,580),(610,612),(560,640),(400,640),(330,606)],0.5)+poly([(905,650),(960,640),(1036,730),(1046,1000),(1000,1210),(960,1080),(925,830)],0.5))>0.5)&~out; core|=sleeve; clear=out&(np.minimum(MX(~out,9),1)<0.5); a*=1-G(clear.astype(np.float32),1.2) # no haze where there is only paper
leg=(poly([(640,1040),(780,1040),(790,1480),(900,1880),(760,1960),(680,1920),(660,1500)],1)>0.5)&~out; full=G((dark|core|leg).astype(np.float32),0.55); k=np.clip(full,0,1); na=np.maximum(a,k); F=np.where((k>a+0.02)[...,None],I,F); a=na
l,n=label(a>0.05); s=np.bincount(l.ravel()); s[0]=0; a*=np.isin(l,np.flatnonzero(s>500)); Z=np.zeros((2000,1365,4),np.float32); Z[:,:W]=np.dstack([F,a]).clip(0,1); Image.fromarray((Z*255).astype(np.uint8)).save(sys.argv[3])
