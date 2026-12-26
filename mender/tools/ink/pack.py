import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
import os, base64, numpy as np
from PIL import Image
r=W+'nim/anime/'; old=W+'nim/rig/'; m=REPO; d=m+'art3d/nim3/'
c=np.asarray(Image.open(r+'coin-4.png').convert('RGB'),np.float32)/255; al=np.asarray(Image.open(r+'rig/coin.png').resize((c.shape[1],c.shape[0]),Image.LANCZOS),np.float32)[...,3]/255; C=Image.fromarray((np.dstack([c,np.clip((al-0.3)/0.4,0,1)])*255).astype(np.uint8)); b=C.getbbox(); C=C.crop(b); C.resize((120,int(120*C.height/C.width))).save(r+'rig/gold0.png'); C.rotate(70,expand=True,resample=Image.BICUBIC).resize((120,120)).save(r+'rig/gold1.png')
new=['body','arm','coin','sleeve','jar']+['jar%d'%i for i in range(6)]+['face','steal','bag','throw','tjar','wrist','leap','cast','gold0','gold1','whole','fib','whopper','pruett','phat','stranger','shand']; keep=[]
for f in os.listdir(d): os.remove(d+f)
for n,src in [(n,r+'rig/') for n in new]+[(n,old) for n in keep]:
    Image.open(src+n+'.png').save(d+n+'.webp',quality=90,method=6)
    if os.path.exists(src+n+'-map.png'): [Image.open(src+n+k+'.png').save(d+n+k+'.webp',lossless=True) for k in('-map','-bone')]
Image.open(r+'rig/whole.png').resize((683,1024),Image.LANCZOS).save(m+'art3d/who/nim.webp',quality=88,method=6)
open(m+'js/kept/art.js','w').write('// Written by tools/paint: the moving art, carried inside the page.\nwindow.KEPT_ART = {\n'+''.join('  %r: "%s",\n'%(f[:-5],base64.b64encode(open(d+f,'rb').read()).decode()) for f in sorted(os.listdir(d)) if f!='whole.webp')+'};\n'); print(sum(os.path.getsize(d+f) for f in os.listdir(d))//1024,'KB',len(os.listdir(d)))

for n in('fib','whopper','pruett','stranger'):
    a=Image.open(r+'rig/%s.png'%n)
    if n=='pruett': h=Image.open(r+'rig/phat.png'); a.alpha_composite(h,(350,4))
    if n=='stranger': h=Image.open(r+'rig/shand.png'); a.alpha_composite(h,(736,340))
    k=min(1,900/max(a.size)); a.resize((int(a.width*k),int(a.height*k)),Image.LANCZOS).save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
