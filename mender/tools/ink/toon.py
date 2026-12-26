import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
# Redraws a painted figure in ink: flat tones, bold outlines, then the line-art enlarger to clean the lines. toon.py in out [scale]
import sys, subprocess, os, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter
r=W+'nim/'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def toon(im,k=1.0,levels=5.5,tag='t'):
    I=np.asarray(im.convert('RGBA')); a=I[...,3].astype(np.float32)/255; B=cv2.cvtColor(I[...,:3],cv2.COLOR_RGB2BGR); S=B
    for _ in range(4): S=cv2.bilateralFilter(S,9,32,7)
    S=cv2.pyrMeanShiftFiltering(S,7,20); L=cv2.cvtColor(S,cv2.COLOR_BGR2LAB).astype(np.float32); l=L[...,0]/255; q=np.floor(l*levels); f=l*levels-q; t=(q+sm(0.36,0.52,f))/levels; t=np.clip(0.85*t+0.15*l,0,1); t=np.clip((t-0.09)*1.25,0,1)
    L[...,0]=t*255; L[...,1:]=128+(L[...,1:]-128)*1.38; C=cv2.cvtColor(np.clip(L,0,255).astype(np.uint8),cv2.COLOR_LAB2RGB).astype(np.float32)/255
    g=cv2.cvtColor(cv2.bilateralFilter(B,7,26,5),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; g=np.sqrt(np.clip(g,0,1)); d=G(g,1.15*k)-0.975*G(g,2.4*k); ink=1-sm(-0.030,0.002,d); gx=G(g,1.3*k); e=np.hypot(cv2.Sobel(gx,cv2.CV_32F,1,0),cv2.Sobel(gx,cv2.CV_32F,0,1)); ink=np.maximum(ink,sm(0.20,0.42,e)*0.85)
    n,lab,st,_=cv2.connectedComponentsWithStats((ink>0.35).astype(np.uint8),connectivity=8); ok=np.maximum(st[:,2],st[:,3])>=9*k; ok[0]=False; ink=ink*ok[lab]
    inner=cv2.erode((a>0.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(5*k)|1,)*2)); ink=np.maximum(ink,(a>0.5)*(1-G(inner.astype(np.float32),0.7))); ink=ink.clip(0,1)
    C=C*(1-0.94*ink[...,None])+np.array((0.05,0.03,0.05))*0.94*ink[...,None]; bg=np.array((0.80,0.80,0.80)); C=C*a[...,None]+bg*(1-a[...,None])
    t1,t2=r+'anime/%s-a.png'%tag,r+'anime/%s-b.png'%tag; H,W=a.shape; Image.fromarray((C.clip(0,1)*255).astype(np.uint8)).resize((W//2,H//2),Image.LANCZOS).save(t1); subprocess.run([r+'up/bin/python',r+'enlarge.py',t1,t2],check=True); O=Image.open(t2).resize((W,H),Image.LANCZOS); return Image.fromarray(np.dstack([np.asarray(O),(a*255).astype(np.uint8)]))
if __name__=='__main__': toon(Image.open(sys.argv[1]),float(sys.argv[3]) if len(sys.argv)>3 else 1.0,tag=os.path.basename(sys.argv[2])).save(sys.argv[2])
