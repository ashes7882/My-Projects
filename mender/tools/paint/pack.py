import sys; ROOT = sys.argv[1].rstrip('/')
import os
from PIL import Image
s=ROOT+'/';d=ROOT+'/../../../art3d/nim3/';w=ROOT+'/../../../art3d/who/'; os.makedirs(d,exist_ok=True); tot=0
Q={'body':88,'arm':90,'coin':90,'sleeve':90,'jar':90,'steal':88,'throw':88,'face':88,'bag':90,'gold0':90,'gold1':90,'gold2':90,'leap':84,'cast':84,'fib':90,'whopper':90,'pruett':88,'phat':90,'stranger':88,'shand':90}
for n,q in Q.items():
    Image.open(s+'rig/'+n+'.png').save(d+n+'.webp',quality=q,method=6)
    if os.path.exists(s+'rig/'+n+'-map.png'): [Image.open(s+'rig/'+n+k+'.png').save(d+n+k+'.webp',lossless=True) for k in('-map','-bone')]
im=Image.open(s+'stand.png'); im.save(d+'whole.webp',quality=86,method=6); im.resize((540,1015),Image.LANCZOS).save(w+'nim.webp',quality=86,method=6)
for n,k,at in(('pruett','phat',(350,4)),('stranger','shand',(736,340))): im=Image.open(s+'rig/'+n+'.png'); im.alpha_composite(Image.open(s+'rig/'+k+'.png'),at); im.resize((im.width*5//8,im.height*5//8),Image.LANCZOS).save(w+n+'.webp',quality=86,method=6)
for n in('fib','whopper'): Image.open(s+'rig/'+n+'.png').save(w+n+'.webp',quality=88,method=6)
print(sum(os.path.getsize(d+f) for f in os.listdir(d))//1024,'KB in',len(os.listdir(d)),'files')

import base64
open(d+'../../js/kept/art.js','w').write('// Written by tools/paint/pack.py: the moving art, carried inside the page.\nwindow.KEPT_ART = {\n'+''.join('  %r: "%s",\n'%(f[:-5],base64.b64encode(open(d+f,'rb').read()).decode()) for f in sorted(os.listdir(d)) if f!='whole.webp')+'};\n')
