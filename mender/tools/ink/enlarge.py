# Enlarges line art four times. enlarge.py in.png out.png [x0 y0 x1 y1]
import sys, numpy as np, ncnn, time
from PIL import Image
m=__file__.rsplit('/',1)[0]+'/esr/models/realesrgan-x4plus-anime'; n=ncnn.Net(); n.opt.num_threads=4; n.opt.use_fp16_packed=False; n.opt.use_fp16_storage=False; n.opt.use_fp16_arithmetic=False; n.opt.use_bf16_storage=False; n.load_param(m+'.param'); n.load_model(m+'.bin'); im=Image.open(sys.argv[1]).convert('RGB')
if len(sys.argv)>4: im=im.crop(tuple(map(int,sys.argv[3:7])))
I=np.asarray(im); H,W=I.shape[:2]; O=np.zeros((H*4,W*4,3),np.float32); T,P=160,12; t=time.time()
for y in range(0,H,T):
    for x in range(0,W,T):
        y0,x0,y1,x1=max(0,y-P),max(0,x-P),min(H,y+T+P),min(W,x+T+P); tile=I[y0:y1,x0:x1]
        if tile.min()==tile.max(): O[y*4:min(H,y+T)*4,x*4:min(W,x+T)*4]=tile[0,0].astype(np.float32)/255; continue # nothing drawn here
        e=n.create_extractor(); buf=np.ascontiguousarray(I[y0:y1,x0:x1].transpose(2,0,1).astype(np.float32)/255); mat=ncnn.Mat(buf).clone(); e.input('data',mat); _,o=e.extract("output"); o=np.array(o,copy=True).transpose(1,2,0); assert np.isfinite(o).all(); Y,X=min(H,y+T),min(W,x+T); O[y*4:Y*4,x*4:X*4]=o[(y-y0)*4:(Y-y0)*4,(x-x0)*4:(X-x0)*4]
Image.fromarray((O.clip(0,1)*255).astype(np.uint8)).save(sys.argv[2]); print(W,H,'->',W*4,H*4,round(time.time()-t),'s')
