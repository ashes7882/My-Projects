"""Cuts a drawn person out of a painted background. Run beside m/isnet-anime.onnx (from the rembg project's releases, Apache-2.0); needs onnxruntime and pymatting.
    python cutout.py bram.webp cut.png
The model says what is the figure (once on the whole picture, once in overlapping squares for the fine edges), the matting says how sharp, and the colour of the background is taken off the edge."""
import numpy as np, onnxruntime as ort, cv2, sys, time
from scipy.ndimage import minimum_filter as MN, maximum_filter as MX, label
from pymatting import estimate_alpha_cf, estimate_foreground_ml
from PIL import Image
o=ort.SessionOptions(); o.intra_op_num_threads=2; s=ort.InferenceSession('m/isnet-anime.onnx',o,providers=['CPUExecutionProvider'])
def run(im): # im: RGB, any size
    w,h=im.size; k=1024/max(w,h); a=im.resize((round(w*k),round(h*k)),Image.LANCZOS); c=Image.new('RGB',(1024,1024),(128,128,128)); c.paste(a,((1024-a.width)//2,(1024-a.height)//2)); x=(np.asarray(c,np.float32)/255-np.array([.485,.456,.406],np.float32)).transpose(2,0,1)[None]
    y=s.run(None,{s.get_inputs()[0].name:x.astype(np.float32)})[0][0,0]; y=(y-y.min())/(y.max()-y.min()+1e-6); y=y[(1024-a.height)//2:(1024-a.height)//2+a.height,(1024-a.width)//2:(1024-a.width)//2+a.width]; return cv2.resize(y,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
im=Image.open(sys.argv[1]).convert('RGB'); m=run(im); Image.fromarray((m*255).astype(np.uint8)).save('mask0.png')
# again in overlapping squares, for the fine edges
W,H=im.size; acc=np.zeros((H,W),np.float32); wt=np.zeros((H,W),np.float32); N=760
for y0 in range(0,H-N+1,(H-N)//3):
    for x0 in (0,(W-N)//2,W-N):
        t=run(im.crop((x0,y0,x0+N,y0+N))); g=np.outer(np.hanning(N)+.02,np.hanning(N)+.02).astype(np.float32); acc[y0:y0+N,x0:x0+N]+=t*g; wt[y0:y0+N,x0:x0+N]+=g
m2=acc/np.maximum(wt,1e-6); Image.fromarray((m2.clip(0,1)*255).astype(np.uint8)).save('mask1.png')
I=np.asarray(im,np.float64)/255; H,W=I.shape[:2]; y,x=np.mgrid[:H,:W]; a=np.asarray(Image.open('mask0.png'),float)/255; b=np.asarray(Image.open('mask1.png'),float)/255
w=np.clip((1180-y)/120,0,1)*np.clip((1120-x)/60+(y<1000)*2,0,1); m=a*(1-w)+b*w
tri=np.full((H,W),0.5); tri[MN(m,7)>0.93]=1; tri[MX(m,9)<0.06]=0
alpha=np.zeros((H,W)); t0=time.time()
for y0,y1 in ((0,760),(700,1420),(1360,H)): # in three bands, to stay light
    A=estimate_alpha_cf(I[y0:y1],tri[y0:y1],laplacian_kwargs={'epsilon':1e-5}); k=np.ones(y1-y0); 
    if y0: k[:60]=np.linspace(0,1,60)
    alpha[y0:y1]=alpha[y0:y1]*(1-k[:,None])+A*k[:,None]; print(y0,round(time.time()-t0))
# the cut-out model knows what is Bram, the matting knows how sharp: keep the second within reach of the first
alpha=np.minimum(alpha,np.clip(MX(m,5)*1.6,0,1)); alpha=np.maximum(alpha,np.clip((MN(m,5)-0.5)*2,0,1)); alpha=np.clip((alpha-0.06)/0.86,0,1)
l,n=label(alpha>0.05); sz=np.bincount(l.ravel()); sz[0]=0; alpha*=np.isin(l,np.flatnonzero(sz>400)); F=estimate_foreground_ml(I,alpha)
o=np.dstack([F,alpha]).clip(0,1); Image.fromarray((o*255).astype(np.uint8)).save(sys.argv[2])
