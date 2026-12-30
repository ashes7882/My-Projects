"""Cuts an inked figure out of flat paper by its outline, for drawings that are as dark as the paper they are on. paper.py in.webp out.png [x0,y0,x1,y1 …]
Everything that looks like paper and is joined to the edge of the page is paper. The boxes say where else to look for it: the holes in things."""
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, label, minimum_filter as MN, maximum_filter as MX
I=np.asarray(Image.open(sys.argv[1]).convert('RGB'),np.float32)/255; H,W=I.shape[:2]; y,x=np.mgrid[:H,:W]; edge=np.r_[I[:30].reshape(-1,3),I[-30:].reshape(-1,3)]; bg=np.median(edge,0)
# the paper is not quite even: a slow tint, taken from what is certainly paper
near=np.linalg.norm(G(I,(1.2,1.2,0))-bg,axis=-1); sure=near<0.05; s=G(sure.astype(np.float32),60)+1e-4; B=np.dstack([G(I[...,k]*sure,60)/s for k in range(3)]); lum=I.mean(-1); d=np.linalg.norm(G(I,(0.8,0.8,0))-B,axis=-1); ch=I.max(-1)-I.min(-1)
like=(d<0.052)&(G(lum,0.8)>B.mean(-1)-0.040); warm=(x<W*0.40)&(y<H*0.66)&(G(lum,0.8)>B.mean(-1)-0.045)&(G(lum,1.0)<B.mean(-1)+0.16)&(G(ch,1.2)<0.16); like|=warm&(cv2.GaussianBlur(np.abs(cv2.Laplacian(lum,cv2.CV_32F)),(0,0),1.2)<0.020) # round shiny things the paper glows
l,n=label(like); rim=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]); out=np.isin(l,rim[rim>0]); sz=np.bincount(l.ravel())
for b in sys.argv[3:]: x0,y0,x1,y1=[int(v) for v in b.split(',')]; ids=np.unique(l[y0:y1,x0:x1]); out|=np.isin(l,[i for i in ids if i and sz[i]>90])&(x>=x0)&(x<x1)&(y>=y0)&(y<y1)
# between the paper and the ink: how much of each. The ink is black, so what is left over is how much paper shows
grow=MX(out,5); band=grow&~out; a=np.where(out,0,1).astype(np.float32); t=np.clip((B.mean(-1)-lum)/(B.mean(-1)-0.035),0,1); lit=ch>0.13; a=np.where(band,np.where(lit,1,np.clip(t*1.15,0,1)),a); a=np.where(MX(out,3)&~out&lit,0.6,a); a=np.clip(G(a,0.45),0,1)
l,n=label(a>0.06); sz=np.bincount(l.ravel()); sz[0]=0; a*=np.isin(l,np.flatnonzero(sz>1500)); F=I.copy(); m=(band&~lit)[...,None]; F=np.where(m,np.minimum(F,np.array((0.05,0.045,0.055),np.float32)),F); Image.fromarray((np.dstack([F,a]).clip(0,1)*255).astype(np.uint8)).save(sys.argv[2]); print('paper',bg.round(3),'kept',round(float(a.mean()),3))
