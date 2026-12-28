import os; W_=os.environ.get('WORK','work').rstrip('/')+'/'
# A beast that has nearly faded away: the finished picture turned to glass, with pale light along its outline. thin.py <rig name> <new name>. The joints stay the same.
import sys, shutil, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter
src,dst=sys.argv[1:3]; D=W_+'nim/anime/rig/'; A=np.asarray(Image.open(D+src+'.png').convert('RGBA'),np.float32)/255; C,a=A[...,:3].copy(),A[...,3].copy(); H,W=a.shape; px=H/42; GHOST=np.array((0.70,0.88,1.0)); Y,X=np.mgrid[0:H,0:W]; lum=C.max(-1); inner=G((a>0.5).astype(np.float32),px*0.5); rim=np.clip((maximum_filter(a,3)-inner)*2.6,0,1)*(a>0.2); warm=np.clip((C[...,0]-C[...,2])*3-0.3,0,1)*np.clip(lum*2-0.5,0,1) # its eyes and embers are the last things to go
glow=np.clip(G(warm,px*0.5)*1.4,0,1); keep=np.clip(glow+0.10,0,1); g=(C*0.62+GHOST*0.38); o=C*keep[...,None]+g*(1-keep[...,None]); af=a*(keep+(0.10+0.34*np.clip(lum-0.08,0,1))*(1-keep)); r=rim*(1-glow); o=o*(1-r[...,None])+np.minimum(GHOST*1.1,1)*r[...,None]; af=np.maximum(af,r*0.70)
Image.fromarray((np.dstack([o,af]).clip(0,1)*255).astype(np.uint8)).save(D+dst+'.png'); [shutil.copy(D+src+q+'.png',D+dst+q+'.png') for q in('-map','-bone')]; print(dst,(W,H))
