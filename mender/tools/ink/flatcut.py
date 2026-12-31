import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
"""A figure off a plain grey background: flatcut.py tess|neve|bram|iva   nim/walk/<who>.webp -> <who>-out.png
Everything that is the grey of the background and hangs together with the edge of the picture goes, and so do the gaps between arms, legs and hair (`holes`). What is left of the grey at the edge of the ink, and in a glow, is taken out of the colour ("colour to alpha"), so that nothing pale stays round the figure.
"""
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, label, distance_transform_edt as DT, binary_dilation as BD
N=sys.argv[1]; D=W_+'nim/walk/'; I=np.asarray(Image.open(D+N+'.webp').convert('RGB'),np.float32)/255; H,W=I.shape[:2]; y,x=np.mgrid[:H,:W]
Q={'tess':dict(glow=[(985,260,1300,620),(465,900,680,1100),(850,925,975,1095)]),'neve':dict(glow=[(370,1720,620,1900),(870,1830,1150,1940),(440,830,560,950),(930,820,1080,950)]),'bram':dict(glow=[]),'iva':dict(glow=[(310,450,720,810)])}[N]
e=np.r_[I[:40].reshape(-1,3),I[-40:].reshape(-1,3)]; bg=np.median(e,0); near=np.linalg.norm(G(I,(1.2,1.2,0))-bg,axis=-1)<0.06; s=G(near.astype(np.float32),70)+1e-4; B=np.dstack([G(I[...,k]*near,70)/s for k in range(3)])
dif=np.linalg.norm(G(I,(0.7,0.7,0))-B,axis=-1); paper=dif<0.050; l,n=label(paper); sz=np.bincount(l.ravel()); rim=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]); out=np.isin(l,rim[rim>0]); hole=np.zeros_like(out)
for i in np.flatnonzero(sz>260): # shut in: is it as flat as the background is?
    if i==0: continue
    m=l==i
    if out[m].any(): continue
    flat=I[m].std(0).max(); far=np.linalg.norm(I[m].mean(0)-B[m].mean(0)); yy,xx=np.nonzero(m); ok=flat<0.022 and far<0.022; hole|=m if ok else False
out|=hole; up=np.max(np.where(I>B,(I-B)/np.maximum(1-B,1e-3),(B-I)/np.maximum(B,1e-3)),-1).clip(0,1); a=np.ones((H,W),np.float32); a[out]=0; band=BD(out,iterations=3)&~out; a[band]=np.clip(up[band]*1.12,0,1); g=np.zeros_like(out)
for x0,y0,x1,y1 in Q['glow']: # light on the background, from the outside in, as far as the ink
    box=(x>=x0)&(x<x1)&(y>=y0)&(y<y1); soft=(I.max(-1)>0.62)&box; ls,_=label(soft|out); t=np.unique(ls[out&box]); g|=np.isin(ls,t[t>0])&box&~out&(I.max(-1)>0.62)&(up<0.80)&((I[...,2]>I[...,0]+0.02) if N in('iva','neve') else (I[...,0]>I[...,2]+0.02))
a[g]=np.minimum(a[g],up[g]); F=np.where((a>0.02)[...,None],(I-B*(1-a[...,None]))/np.maximum(a,0.02)[...,None],0).clip(0,1); l,n=label(a>0.06); sz=np.bincount(l.ravel()); sz[0]=0; a*=np.isin(l,np.flatnonzero(sz>max(2000,0))) if N!='tess' else np.isin(l,np.flatnonzero((sz>120))); a[1840:,1340:]=0
Image.fromarray((np.dstack([F,a])*255).astype(np.uint8)).save(D+N+'-out.png'); print(N,'out',(a>0.5).sum())
