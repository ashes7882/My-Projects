# Three outfits for Bram to choose from, dyed onto the drawing that is in the game. smithlooks.py
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import os, sys; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../art3d/nim3/'); o=lambda n:Image.open(R+n+'.webp').convert('RGBA'); w=o('bram'); w.alpha_composite(o('bramh'),(740,566)); w.alpha_composite(o('brama'),(118,290)); A=np.array(w).astype(np.float32); H=cv2.cvtColor(A[...,:3]/255,cv2.COLOR_RGB2HSV); h,s,v=H[...,0],H[...,1],H[...,2]; y,x=np.mgrid[:A.shape[0],:A.shape[1]]
def poly(P): m=np.zeros(h.shape,np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],1); return m.astype(bool)
hammer=poly([(870,790),(1000,790),(1000,1420),(740,1420),(740,1240),(860,1240)]); skin=poly([(556,410),(640,418),(618,528),(560,470)])|poly([(340,350),(470,340),(500,420),(430,520),(300,600),(280,480)])|poly([(715,390),(770,390),(850,640),(780,650),(700,520)])
scarf=((h<22)|(h>345))&(s>0.50)&poly([(440,290),(560,320),(700,300),(712,560),(640,575),(640,440),(560,440),(440,370)])
vest=poly([(400,330),(480,345),(560,440),(612,530),(650,430),(725,370),(735,470),(705,560),(712,635),(455,640),(430,520)])&~scarf&(v<0.44)&~((h<30)&(s>0.52)&(v>0.30))
apron=poly([(390,600),(690,606),(722,650),(748,730),(765,970),(575,1035),(385,970)])&~vest&(((h>8)&(h<48)&(v>0.16)))
pants=poly([(365,860),(730,860),(735,1160),(345,1165)])&~apron&(v<0.42)
M={'scarf':scarf,'vest':vest,'apron':apron,'pants':pants}
L=[('Ember Knight',{'vest':(354,.80,2.1),'scarf':(38,.86,1.25),'apron':(222,.22,.62),'pants':(350,.35,1.1)}),('Snow Wolf',{'vest':(212,.16,3.6),'scarf':(204,.78,.95),'apron':(214,.20,1.25),'pants':(220,.42,1.5)}),('Midnight Forge',{'vest':(268,.52,2.0),'scarf':(172,.80,.85),'apron':(236,.44,.72),'pants':(256,.40,1.3)})]
def wear(d):
    a=A.copy()
    for k,(hue,sat,val) in d.items():
        m=cv2.GaussianBlur(M[k].astype(np.float32),(5,5),0)[...,None]; b=cv2.cvtColor(np.dstack([np.full_like(h,hue),np.clip(sat*(.6+.4*s),0,1),np.clip(v*val,0,1)]).astype(np.float32),cv2.COLOR_HSV2RGB)*255; a[...,:3]=a[...,:3]*(1-m)+b*m
    return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
W,Hh=430,700; t=Image.new('RGB',(4*(W+10)+10,Hh+70),(20,17,28)); d=ImageDraw.Draw(t); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',26)
for i,(n,im) in enumerate([('Now',w)]+[('ABC'[j]+'  '+q,wear(c)) for j,(q,c) in enumerate(L)]):
    X=10+i*(W+10); d.rectangle((X,10,X+W,10+Hh),fill=(92,58,44)); b=im.crop((100,40,990,1480)); k=min((W-20)/b.width,(Hh-20)/b.height); b=b.resize((int(b.width*k),int(b.height*k)),Image.LANCZOS); t.paste(b,(X+(W-b.width)//2,10+Hh-10-b.height),b); d.text((X+W//2,Hh+42),n,fill=(255,236,200),anchor='mm',font=f)
t.save(sys.argv[1]); print(t.size)
