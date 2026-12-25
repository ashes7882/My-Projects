import sys; ROOT = sys.argv[1].rstrip('/')
# Lifts Nim out of the dark attack pictures. The model finds the figure; bright strands beyond it are kept by how far they stand out from the night.
import sys, numpy as np
from PIL import Image
from rembg import remove, new_session
from scipy.ndimage import gaussian_filter as G, binary_dilation, binary_erosion, label
s=new_session('isnet-general-use'); d=ROOT+'/'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
for n,name,near in ((5,'steal',38),(4,'jar',30),(3,'face',30)):
    im=Image.open(d+'src/%d.webp'%n).convert('RGB'); m=np.asarray(remove(im,session=s,only_mask=True),np.float32)/255; I=np.asarray(im,np.float32)/255; H,W=m.shape
    bgm=binary_erosion(m<0.05,iterations=8); w=G(bgm.astype(np.float32),50)+1e-5; B=np.stack([G(I[...,c]*bgm,50)/w for c in range(3)],-1); D=np.linalg.norm(np.maximum(I-B,0),axis=-1); warm=I[...,0]-B[...,0]
    solid=m>0.6; zone=binary_dilation(solid,iterations=near); key=sm(0.05,0.22,G(D,0.6))*zone; a=np.maximum(m,key); core=binary_erosion(m>0.85,iterations=5); a=np.where(core,1,a); a=np.where(m<0.04,np.where(zone,key,0),a)
    F=np.clip((I-(1-a[...,None])*B)/np.maximum(a,0.15)[...,None],0,1); F=np.where((a>0.97)[...,None],I,F); np.save(d+name+'-m.npy',m.astype(np.float16)); Image.fromarray((np.dstack([F,a]).clip(0,1)*255).astype(np.uint8)).save(d+name+'.png'); print(name,W,H,flush=True)
def on(p,c): a=np.asarray(Image.open(d+p+'.png'),np.float32)/255; return Image.fromarray(((a[...,:3]*a[...,3:]+np.array(c)*(1-a[...,3:]))*255).astype(np.uint8))
o=Image.new('RGB',(1500,860)); a=on('steal',(.25,.45,.6)).resize((750,421)); o.paste(a,(0,0)); o.paste(on('jar',(.25,.45,.6)).resize((750,421)),(0,430)); o.paste(on('face',(.25,.45,.6)).resize((645,856)),(800,0)); o.save(d+'mv.png')
