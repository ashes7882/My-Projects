import os; W=os.environ.get('WORK','work').rstrip('/')+'/'; REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
import os, sys, base64, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
pool=ThreadPoolExecutor(4); jobs=[]; plain=Image.Image.save
def save(self,to,*a,**k): # slow pictures are squeezed four at a time
    if str(to).endswith('.webp'): self.load(); jobs.append(pool.submit(plain,self.copy(),to,*a,**k))
    else: plain(self,to,*a,**k)
Image.Image.save=save
def done(): [j.result() for j in jobs]; jobs.clear()
r=W+'nim/anime/'; old=W+'nim/rig/'; m=REPO; d=m+'art3d/nim3/'
def book(): open(m+'js/kept/art.js','w').write('// Written by tools/paint: the moving art, carried inside the page.\nwindow.KEPT_ART = {\n'+''.join('  %r: "%s",\n'%(f[:-5],base64.b64encode(open(d+f,'rb').read()).decode()) for f in sorted(os.listdir(d)) if not f.replace('back','',1).replace('sit','',1).startswith(('lark','rowan','marisol')))+'};\n'); print(sum(os.path.getsize(d+f) for f in os.listdir(d))//1024,'KB',len(os.listdir(d)))
if 'mutt' in sys.argv: # chapter 2: only the new pieces, everything else stays as it is
    import json; k=0.62; J=json.load(open(r+'rig/m-body.json')); z=lambda v:[z(q) for q in v] if isinstance(v,list) else round(v*k,1)
    P={n:Image.open(r+'rig/m-%s.png'%n).convert('RGBA') for n in('wb','body','wa')}; P={n:a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS) for n,a in P.items()}; P['body'].save(d+'mutt.webp',quality=90,method=6); [Image.open(r+'rig/m-body%s.png'%q).save(d+'mutt%s.webp'%q,lossless=True) for q in('-map','-bone')]; B={}
    for n in('wa','wb'): x0,y0,x1,y1=P[n].getchannel('A').point(lambda v:255*(v>2)).getbbox(); x0,y0,x1,y1=max(0,x0-4),max(0,y0-4),min(P[n].width,x1+4),min(P[n].height,y1+4); P[n].crop((x0,y0,x1,y1)).save(d+'mut%s.webp'%n,quality=90,method=6); B[n]=[x0,y0,x1-x0,y1-y0]
    a=P['wb'].copy(); a.alpha_composite(P['body']); a.alpha_composite(P['wa']); from PIL import ImageDraw; D=ImageDraw.Draw(a); [D.ellipse((x-w*0.22+w*0.1,y-w*0.22,x+w*0.22+w*0.1,y+w*0.22),fill=(190,250,240,255)) for x,y,w,h in z(J['eyes'])]; a.save(m+'art3d/who/mutt.webp',quality=88,method=6)
    done(); book(); print({'w':a.width,'h':a.height,'boxes':B,**{q:z(J[q]) for q in('foot','mid','wa','wb','eyes')},'mouths':[[*z(v[:4]),round(v[4],2)] for v in J['mouths']]}); sys.exit()
if 'fade' in sys.argv: # chapter 2, stage 3: the Old Stag as glass and as it used to be, and a Nightfox that has nearly faded away
    import json; rd=lambda v,k:[rd(q,k) for q in v] if isinstance(v,list) else round(v*k,1); out_={}; k0=0.62; p0=json.load(open(r+'rig/g-stand0.json'))['px']*k0
    for src,dst,like in(('g-stand0','stag',0),('g-stand1','stagfull','stag'),('g-bow0','stagbow',0),('g-bow1','stagbowfull','stagbow'),('thinfox','thinfox',0)):
        k=0.6 if dst=='thinfox' else p0/json.load(open(r+'rig/%s.json'%src))['px']; a=Image.open(r+'rig/%s.png'%src); a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS).save(d+dst+'.webp',quality=90,method=6)
        if not like and dst!='thinfox': [Image.open(r+'rig/%s%s.png'%(src,q)).save(d+dst+q+'.webp',lossless=True) for q in('-map','-bone')]
        if dst!='thinfox': J=json.load(open(r+'rig/%s.json'%src)); out_[dst]={'w':round(J['w']*k),'h':round(J['h']*k),**{q:rd(v,k) for q,v in J.items() if q not in('w','h','px')}}
    a=Image.open(r+'rig/g-stand1.png'); a.resize((round(a.width*0.45),round(a.height*0.45)),Image.LANCZOS).save(m+'art3d/who/stag.webp',quality=88,method=6); Image.open(r+'rig/thinfox.png').save(m+'art3d/who/thin.webp',quality=88,method=6)
    Image.open(r+'pond-ink.png').convert('RGB').save(m+'art3d/room/pond.webp',quality=86,method=6); done(); book(); print(json.dumps(out_)); sys.exit()
if 'dusk' in sys.argv: # chapter 2, stage 6: Mother Dusk in four states, her head twice as sharp, and her hollow by night and on its first morning
    import json; k=0.72; F=0.55; rd=lambda v,q:[rd(z,q) for z in v] if isinstance(v,list) else round(v*q,1); X={}
    for n,o,like in(('sun','dusk',0),('hot','dusk2',1),('calm','duskc',0),('out','dusko',1)):
        a=Image.open(r+'rig/w-%s.png'%n); J=json.load(open(r+'rig/w-%s.json'%n)); a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS).save(d+o+'.webp',quality=88,method=6); a.resize((round(a.width*0.46),round(a.height*0.46)),Image.LANCZOS).save(m+'art3d/who/%s.webp'%o,quality=86,method=6)
        if like: continue
        [Image.open(r+'rig/w-%s%s.png'%(n,q)).save(d+o+q+'.webp',lossless=True) for q in('-map','-bone')]; A=np.asarray(a.getchannel('A')); sp=[[float(x),float(np.argmax(A[:,int(x)]>128))] for x in np.linspace(J['root'][0]+20,J['neck'][0]-30,9)]; X[o]={q:rd(v,k) for q,v in J.items() if q not in('eyes','px')}|{'spine':rd(sp,k),'eyes':[[*rd(e[:4],k),e[4]] for e in J['eyes']]}
    for n,o in(('sun','duskf'),('hot','dusk2f')):
        b=json.load(open(r+'rig/w-%s-h.json'%n)); J=json.load(open(r+'rig/w-%s.json'%n)); c=Image.open(r+'rig/w-%s-h4.png'%n).convert('RGB'); w,h=round(c.width*F),round(c.height*F); al=Image.open(r+'rig/w-%s-ha.png'%n).resize((w,h),Image.LANCZOS); c=c.resize((w,h),Image.LANCZOS); c.putalpha(al.point(lambda v:0 if v<90 else min(255,int((v-90)*1.7)))); c.save(d+o+'.webp',quality=86,method=6); q=4*F; at=lambda p:[round((p[0]-b[0])*q,1),round((p[1]-b[1])*q,1)]
        if n=='sun':
            for z in('-map','-bone'): e=Image.open(r+'rig/w-sun%s.png'%z); s_=e.width/J['w']; e.crop(tuple(round(v*s_) for v in b)).resize((w//5,h//5),Image.BILINEAR).save(d+'duskf%s.webp'%z,lossless=True)
            X['duskf']={'w':w,'h':h,'neck':at(J['neck']),'mouth':at(J['mouth']),'nose':at(J['nose']),'eyes':[[*at(e[:2]),round(e[2]*q,1),round(e[3]*q,1),e[4]] for e in J['eyes']]}
    for n in('hollow','hollowday'): Image.open(r+n+'-ink.png').convert('RGB').save(m+'art3d/room/%s.webp'%n,quality=86,method=6)
    json.dump({'eyes2':json.load(open(r+'hollow-ink.png.json'))['eyes2'],**X},open(r+'dusk-pack.json','w')); done(); book(); print(json.dumps(X)); sys.exit()
if 'hunt' in sys.argv: # chapter 2, stage 5: the Huntmaster (standing, belt and up, face), his hounds and his camp
    import json
    for m_,suf,q in(('s','',90),('b','b',88),('f','f',86)):
        Image.open(r+'rig/x%s-body.png'%m_).save(d+'hunt'+suf+'.webp',quality=q,method=6); [Image.open(r+'rig/x%s-body%s.png'%(m_,z)).save(d+'hunt'+suf+z+'.webp',lossless=True) for z in('-map','-bone')]
        if m_!='f': Image.open(r+'rig/x%s-arm.png'%m_).save(d+'hunt'+suf+'a.webp',quality=q,method=6); g=Image.open(r+'rig/x%s-armglow.png'%m_); g.resize((g.width//2,g.height//2),Image.LANCZOS).save(d+'hunt'+suf+'ag.webp',quality=80,method=6)
    w_=Image.open(r+'rig/xs-body.png'); w_.alpha_composite(Image.open(r+'rig/xs-arm.png'),(100,0)); w_.resize((683,1024),Image.LANCZOS).save(m+'art3d/who/hunt.webp',quality=88,method=6); w_.resize((683,1024),Image.LANCZOS).save(m+'art3d/who/hunt2.webp',quality=88,method=6)
    k=0.72; B={}
    for n in('body','head','tail','glow'): a=Image.open(r+'rig/i-%s.png'%n); a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); b=a.getchannel('A').point(lambda v:255*(v>2)).getbbox() if n in('head','tail') else (0,0,a.width,a.height); a.crop(b).save(d+{'body':'hound','head':'houndh','tail':'houndt','glow':'houndg'}[n]+'.webp',quality=90,method=6); B[n]=[b[0],b[1],b[2]-b[0],b[3]-b[1]]
    [Image.open(r+'rig/i-body%s.png'%z).save(d+'hound%s.webp'%z,lossless=True) for z in('-map','-bone')]; Image.open(r+'rig/i-whole.png').resize((706,461),Image.LANCZOS).save(m+'art3d/who/hound.webp',quality=88,method=6); J=json.load(open(r+'rig/i.json')); print(B,{q:[round(z*k,1) for z in v] if isinstance(v,list) else round(v*k) for q,v in J.items()})
    for n in('camp','campout'): Image.open(r+n+'-ink.png').convert('RGB').save(m+'art3d/room/%s.webp'%n,quality=86,method=6)
    done(); book(); sys.exit()
if 'girls' in sys.argv: # chapter 2, stage 4: Tess (lightning) and Neve (ice): standing, from the hips up, and the face; each with a layer of what glows
    import json
    for c,n in(('t','tess'),('v','neve')):
        for m_,suf,k,q in(('s','',1,90),('b','b',1,88),('f','f',1,86)):
            a=Image.open(r+'rig/%s%s-body.png'%(c,m_)); a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS).save(d+n+suf+'.webp',quality=q,method=6); [Image.open(r+'rig/%s%s-body%s.png'%(c,m_,z)).save(d+n+suf+z+'.webp',lossless=True) for z in('-map','-bone')]
            g=Image.open(r+'rig/%s%s-glow.png'%(c,m_)); f=0.5 if m_!='f' else 0.3; g.resize((round(g.width*f),round(g.height*f)),Image.LANCZOS).save(d+n+suf+'g.webp',quality=80,method=6)
            if m_!='f': b=Image.open(r+'rig/%s%s-arm.png'%(c,m_)); b.save(d+n+suf+'a.webp',quality=q,method=6); g=Image.open(r+'rig/%s%s-armglow.png'%(c,m_)); g.resize((g.width//2,g.height//2),Image.LANCZOS).save(d+n+suf+'ag.webp',quality=80,method=6)
        J=json.load(open(r+'rig/%ss.json'%c)); a=Image.open(r+'rig/%ss-body.png'%c); b=Image.open(r+'rig/%ss-arm.png'%c); w_=Image.new('RGBA',a.size); [w_.alpha_composite(*z) for z in([(a,),(b,tuple(J['armbox'][:2]))] if J['order']=='over' else [(b,tuple(J['armbox'][:2])),(a,)])]; w_.resize((683,1024),Image.LANCZOS).save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
    a=Image.open(r+'rig/vb-flake.png'); a.resize((260,260),Image.LANCZOS).save(d+'flake.webp',quality=90,method=6); Image.open(r+'frostpond-ink.png').convert('RGB').save(m+'art3d/room/frostpond.webp',quality=86,method=6); done(); book(); sys.exit()
if 'north' in sys.argv: # chapter 3, stages 1 and 2: Bram (standing, from the hips up, and the face), the walking coats, the village and the forge
    f=lambda n:Image.open(r+'rig/%s.png'%n).convert('RGBA'); sv=lambda a,n,q=88:a.save(d+n+'.webp',quality=q,method=6)
    for m_,suf,q in(('ms','',90),('mb','b',88),('mf','f',86)):
        sv(f(m_+'-body'),'bram'+suf,q); [Image.open(r+'rig/%s-body%s.png'%(m_,z)).save(d+'bram'+suf+z+'.webp',lossless=True) for z in('-map','-bone')]
        if suf!='f': sv(f(m_+'-arm'),'bram'+suf+'a',q); sv(f(m_+'-ham'),'bram'+suf+'h',q)
    g=f('ms-hamglow'); sv(g.resize((g.width//2,g.height//2),Image.LANCZOS),'bramhg',80); w_=f('ms-body'); w_.alpha_composite(f('ms-ham'),(740,566)); w_.alpha_composite(f('ms-arm'),(118,290)); w_.resize((683,1000),Image.LANCZOS).save(m+'art3d/who/bram.webp',quality=88,method=6)
    for s_,n in(('coat','coat'),('poat','post')):
        k=0.75; z_=lambda a:a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); sv(z_(f(s_+'-body')),n); [sv(z_(f(s_+'-'+z)),n+z) for z in('wa','wb')]; w_=Image.new('RGBA',(760,900)); w_.alpha_composite(f(s_+'-wb'),(450,384)); w_.alpha_composite(f(s_+'-body')); w_.alpha_composite(f(s_+'-wa'),(60,384)); z_(w_).save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
    [Image.open(r+'rig/coat-body%s.png'%z).save(d+'coat%s.webp'%z,lossless=True) for z in('-map','-bone')]; [Image.open(r+n+'-ink.png').convert('RGB').save(m+'art3d/room/%s.webp'%n,quality=86,method=6) for n in('village','forge')]; done(); book(); sys.exit()
if 'storm' in sys.argv: # chapter 3, stages 3 and 4: the draught, the Drift, the snowman it used to be, the sledge with the fire on it, and the blizzard
    f=lambda n:Image.open(r+'rig/st-%s.png'%n).convert('RGBA'); sv=lambda a,n:a.save(d+n+'.webp',quality=88,method=6); P={'drift':((27,107),(501,107)),'drift2':((87,163),(425,163))}
    for n in('draught','drift','drift2','snowman','snowman2','sled'):
        a=f(n); sv(a,n); (n!='snowman2') and [Image.open(r+'rig/st-%s%s.png'%(n,z)).save(d+n+z+'.webp',lossless=True) for z in('-map','-bone')]; w_=Image.new('RGBA',a.size)
        if n in P: [sv(f(n+'-'+z),n+z) for z in('wa','wb')]; [w_.alpha_composite(f(n+'-'+z),q) for z,q in zip(('wa','wb'),P[n])]
        w_.alpha_composite(a); w_.save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
    Image.open(r+'blizzard-ink.png').convert('RGB').save(m+'art3d/room/blizzard.webp',quality=86,method=6); done(); book(); sys.exit()
if 'road' in sys.argv: # chapter 3, stages 5 to 7: Iva (standing, from the hips up, and the face), the guards, the lancers, Mr Lund, the rooftops, and four places
    f=lambda n:Image.open(r+'rig/%s.png'%n).convert('RGBA'); sv=lambda a,n,q=88:a.save(d+n+'.webp',quality=q,method=6); half=lambda a:a.resize((a.width//2,a.height//2),Image.LANCZOS)
    for m_,suf,q in(('isv','',90),('ibv','b',88),('ifv','f',86)):
        sv(f(m_+'-body'),'iva'+suf,q); [Image.open(r+'rig/%s-body%s.png'%(m_,z)).save(d+'iva'+suf+z+'.webp',lossless=True) for z in('-map','-bone')]
        if suf!='f': sv(f(m_+'-arm'),'iva'+suf+'a',q); sv(half(f(m_+'-armglow')),'iva'+suf+'ag',80)
    w_=f('isv-body'); w_.alpha_composite(f('isv-arm'),(168,338)); w_.resize((683,1000),Image.LANCZOS).save(m+'art3d/who/iva.webp',quality=88,method=6)
    for n,wa,wb,over in(('guard',(30,0),(330,315),0),('lancer',(22,0),(334,315),1),('lund',0,0,0),('roofs',0,0,0)):
        a=f('rd-'+n); sv(a,n); (n!='lund') and [Image.open(r+'rig/rd-%s%s.png'%(n,z)).save(d+n+z+'.webp',lossless=True) for z in('-map','-bone')]; w_=Image.new('RGBA',(a.width+(60 if wa else 0),a.height)); wa and [sv(f('rd-'+n+'-'+z),n+z) for z in('wa','wb')]; wa and not over and w_.alpha_composite(f('rd-'+n+'-wb'),wb); w_.alpha_composite(a); wa and over and w_.alpha_composite(f('rd-'+n+'-wb'),wb); wa and w_.alpha_composite(f('rd-'+n+'-wa'),wa); w_.save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
    [Image.open(r+n+'-ink.png').convert('RGB').save(m+'art3d/room/%s.webp'%n,quality=86,method=6) for n in('iceroad','rink','villagelit','villagedark')]; done(); book(); sys.exit()
if 'palace' in sys.argv: # chapter 3, stages 8 to 10: the Cold Queen (standing, from the hips up, and the face), the hearth cat, Bram's father, Pip, and five places
    f=lambda n:Image.open(r+'rig/%s.png'%n).convert('RGBA'); sv=lambda a,n,q=88:a.save(d+n+'.webp',quality=q,method=6); half=lambda a:a.resize((a.width//2,a.height//2),Image.LANCZOS)
    for m_,suf,q in(('qsv','',90),('qbv','b',88),('qfv','f',86)):
        sv(f(m_+'-body'),'queen'+suf,q); [Image.open(r+'rig/%s-body%s.png'%(m_,z)).save(d+'queen'+suf+z+'.webp',lossless=True) for z in('-map','-bone')]
        if suf!='f': sv(f(m_+'-arm'),'queen'+suf+'a',q); sv(half(f(m_+'-armglow')),'queen'+suf+'ag',80)
    w_=Image.new('RGBA',(1024,1500)); w_.alpha_composite(f('qsv-arm'),(82,70)); w_.alpha_composite(f('qsv-body')); w_.resize((683,1000),Image.LANCZOS).save(m+'art3d/who/queen.webp',quality=88,method=6)
    for n in('cat','dad','pip'): a=f('fk-'+n); sv(a,n); [Image.open(r+'rig/fk-%s%s.png'%(n,z)).save(d+n+z+'.webp',lossless=True) for z in('-map','-bone')]; a.save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
    [Image.open(r+n+'-ink.png').convert('RGB').save(m+'art3d/room/%s.webp'%n,quality=86,method=6) for n in('forgecold','villageday','stairs','throne','thronelit')]; done(); book(); sys.exit()
if 'watch' in sys.argv: # chapter 4: Vera (standing, from the hips up, and the face) and her falcon
    f=lambda n:Image.open(r+'rig/%s.png'%n).convert('RGBA'); sv=lambda a,n,q=88:a.save(d+n+'.webp',quality=q,method=6)
    for m_,suf,q in(('vsv','',90),('vbv','b',86),('vfv','f',86)):
        for src,z in(('body',''),('hair','r')): sv(f(m_+'-'+src),'vera'+suf+z,q); [Image.open(r+'rig/%s-%s%s.png'%(m_,src,k)).save(d+'vera'+suf+z+k+'.webp',lossless=True) for k in('-map','-bone')]
        if suf!='f': sv(f(m_+'-arm'),'vera'+suf+'a',q); sv(f(m_+'-ham'),'vera'+suf+'h',q)
    c_=f('vbv-hair'); [c_.alpha_composite(f('vbv-'+n),at) for n,at in(('arm',(172,732)),('body',(0,0)),('ham',(1424,140)))]; sv(c_.resize((930,800),Image.LANCZOS),'verac',88) # all of her in one picture, for a card
    [sv(f('falcon'+z),'falcon'+z,86) for z in('','wa','wb')]; [Image.open(r+'rig/falcon%s.png'%z).save(d+'falcon'+z+'.webp',lossless=True) for z in('-map','-bone')]
    b_=Image.new('RGBA',(872,816)); [b_.alpha_composite(f('falcon'+z)) for z in('wb','','wa')]; b_.resize((654,612),Image.LANCZOS).save(m+'art3d/who/falcon.webp',quality=88,method=6)
    w_=f('vsv-hair'); w_.alpha_composite(f('vsv-arm'),(146,366)); [w_.alpha_composite(a,at) for a,at in((f('vsv-body'),(0,0)),(f('vsv-ham'),(772,70)),(b_.resize((436,408),Image.LANCZOS),(60,60)))]; w_.resize((683,1000),Image.LANCZOS).save(m+'art3d/who/vera.webp',quality=88,method=6)
    for n,wa,wb in(('peeper',(-15,60),(390,60)),('watch',(-58.5,337.5),(306,337.5)),('whistler',(-57,322.5),(244.5,322.5)),('tibb',(-58.5,337.5),(306,337.5))): # who lives there: a body, and two arms or two wings
        a=f('fl-'+n); sv(a,n); [Image.open(r+'rig/fl-%s%s.png'%(n,z)).save(d+n+z+'.webp',lossless=True) for z in('-map','-bone')]; [sv(f('fl-'+n+'-'+z),n+z) for z in('wa','wb')]; w_=Image.new('RGBA',(a.width+130,a.height)); at=lambda q:(round(q[0])+65,round(q[1])); w_.alpha_composite(f('fl-'+n+'-wb'),at(wb)); n=='peeper' and w_.alpha_composite(f('fl-'+n+'-wa'),at(wa)); w_.alpha_composite(a,(65,0)); n!='peeper' and w_.alpha_composite(f('fl-'+n+'-wa'),at(wa)); w_.save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
    [Image.open(r+n+'-ink.png').convert('RGB').save(m+'art3d/room/%s.webp'%n,quality=86,method=6) for n in('grass','tilling','bridge')]
    done(); book(); sys.exit()
if 'latch' in sys.argv: # chapter 4, stage 7: Mr Latch (standing, from the hips up, and the face)
    f=lambda n:Image.open(r+'rig/%s.png'%n).convert('RGBA'); sv=lambda a,n,q=88:a.save(d+n+'.webp',quality=q,method=6)
    for m_,suf,q in(('lsl','',90),('lbl','b',86),('lfl','f',86)): sv(f(m_+'-body'),'latch'+suf,q); [Image.open(r+'rig/%s-body%s.png'%(m_,z)).save(d+'latch'+suf+z+'.webp',lossless=True) for z in('-map','-bone')]; suf!='f' and sv(f(m_+'-arm'),'latch'+suf+'a',q)
    w_=f('lsl-body'); w_.alpha_composite(f('lsl-arm'),(110,50)); w_.resize((683,1000),Image.LANCZOS).save(m+'art3d/who/latch.webp',quality=88,method=6); done(); book(); sys.exit()
if 'tavern' in sys.argv: # the Early Bird: the room, what is outside it, the table in front, and a stool nobody is on. Places in 1200ths of the width, as js/tavern.js puts them back
    T=os.environ.get('WORK','work').rstrip('/')+'/tav/big/'; o=m+'art3d/room/tav-'; k=1.1; cut=lambda im,x,y,w,h: im.crop((round(x*k),round(y*k),round((x+w)*k),round((y+h)*k)))
    Image.open(T+'room-ink.png').save(o+'room.webp',quality=82,method=6); cut(Image.open(T+'table-ink.png'),372,960,460,480).save(o+'table.webp',quality=86,method=6); cut(Image.open(T+'stool-ink.png'),507,1173,186,231).save(o+'stool.webp',quality=86,method=6); cut(Image.open(T+'city-ink.png'),400,300,280,470).save(o+'city.webp',quality=84,method=6); done(); sys.exit()
if 'back' in sys.argv: # the heroes from behind (tools/ink/backs.py), for the fights with real depth
    for n in('nim','soot','vera','tess','neve','bram','iva', 'ruan'):
        if os.path.exists(r+'rig/back-%s.png'%n): Image.open(r+'rig/back-%s.png'%n).save(d+'back'+n+'.webp',quality=88,method=6); [Image.open(r+'rig/back-%s%s.png'%(n,z)).save(d+'back'+n+z+'.webp',lossless=True) for z in('-map','-bone')]
    done(); book(); sys.exit()
if 'walk' in sys.argv: # whoever can walk: a body, a leg in three pieces (and the same in shadow), two forearms, and what hangs in front
    for n in [n for n in('nim','tess','neve','bram','iva','vera') if os.path.exists(r+'rig/walk-%s.png'%n)]: f=lambda z:Image.open(r+'rig/walk-%s%s.png'%(n,z)); [f(z).save(d+'walk'+n+z+'.webp',quality=88,method=6) for z in('','o','t','s','f','t2','s2','f2','a','b') if os.path.exists(r+'rig/walk-%s%s.png'%(n,z)) and not(z=='o' and n in('iva','bram'))]; [f(z).save(d+'walk'+n+z+'.webp',lossless=True) for z in('-map','-bone')]
    k=0.56 # and whoever has been filmed walking (tools/ink/walkfilm.py): one picture for each frame of a stride, all of them cut to the same box
    for n in [n for n in('tess','neve','bram','iva','vera') if os.path.isdir(W+'nim/film/'+n)]:
        I=[Image.open(W+'nim/film/%s/%s'%(n,f)) for f in sorted(os.listdir(W+'nim/film/'+n))]; B=[i.getchannel('A').point(lambda v:255*(v>8)).getbbox() for i in I]; b=(min(q[0] for q in B)-2,min(q[1] for q in B)-2,max(q[2] for q in B)+2,max(q[3] for q in B)+2); s=(round((b[2]-b[0])*k),round((b[3]-b[1])*k)); print(n,'box',b,'size',s); [i.crop(b).resize(s,Image.LANCZOS).save(d+'film%s%02d.webp'%(n,j),quality=82,method=6) for j,i in enumerate(I)]
    done(); book(); sys.exit()
if 'sit' in sys.argv: # everybody on a stool, for the tavern
    f=lambda n:Image.open(r+'rig/sit-%s.png'%n)
    for n in('nim','tess','neve','bram','iva','vera'): f(n).save(d+'sit'+n+'.webp',quality=88,method=6); [f(n+z).save(d+'sit'+n+z+'.webp',lossless=True) for z in('-map','-bone')]
    f('ivac').save(d+'sitivac.webp',quality=90,method=6); done(); book(); sys.exit()
if 'underlamp' in sys.argv: # chapter 4: who lives at the foot of the tower. A body, and the parts that hang on it; over: which of them are in front of it
    f=lambda n:Image.open(r+'rig/ul-%s.png'%n).convert('RGBA'); sv=lambda a,n,q=88:a.save(d+n+'.webp',quality=q,method=6)
    for n,L,R9,under,over in(('shutter',0,0,(),()),('rook',75,75,(('wa',-73.5,105),('wb',304.5,105)),()),('catcher',65,145,(('wa',-58.5,322.5),('wb',291,52.5)),()),('starch',105,105,(('wa',-102,312),('wb',349.5,312)),()),('mangle',0,4,(),(('wh',371.2,213.8),)),('padlock',60,60,(('wa',-42,285),('wb',327,285)),()),('dot',0,0,(),())):
        a=f(n); sv(a,n); [Image.open(r+'rig/ul-%s%s.png'%(n,z)).save(d+n+z+'.webp',lossless=True) for z in('-map','-bone')]; [sv(f(n+'-'+z),n+z) for z in{'shutter':('wa','wb','gl')}.get(n,[q[0] for q in under+over])]
        w_=Image.new('RGBA',(a.width+L+R9,a.height)); [w_.alpha_composite(f(n+'-'+z),(max(0,round(x+L)),round(y)),(max(0,-round(x+L)),0)) for z,x,y in under]; w_.alpha_composite(a,(L,0)); [w_.alpha_composite(f(n+'-'+z),(round(x+L),round(y))) for z,x,y in over]
        if n=='shutter': k_=f('shutter-wa'); z9=k_.resize((round(k_.width*0.5),k_.height),Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT); w_.alpha_composite(z9,(203-z9.width+6,146)); k_=f('shutter-wb'); z9=k_.resize((round(k_.width*0.5),k_.height),Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT); w_.alpha_composite(z9,(412-6,146)) # wide open
        w_.save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
    [Image.open(r+n+'-ink.png').convert('RGB').save(m+'art3d/room/%s.webp'%n,quality=86,method=6) for n in('under','roofs','laundry','cells')]
    done(); book(); sys.exit()
if 'den' in sys.argv: # chapter 2, stage 2: King Smudge and the stick foxes
    import json; out_={}; rd=lambda v,k:[rd(q,k) for q in v] if isinstance(v,list) else round(v*k,1)
    def layers(k,main,over,js): # the main layer carries the joints; every other layer keeps only the part with ink on it
        J=json.load(open(r+'rig/%s.json'%js)); D={}
        for src,dst in [main]+over:
            a=Image.open(r+'rig/%s.png'%src).convert('RGBA'); a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); maps=os.path.exists(r+'rig/%s-map.png'%src)
            if maps: a.save(d+dst+'.webp',quality=90,method=6); [Image.open(r+'rig/%s%s.png'%(src,q)).save(d+dst+q+'.webp',lossless=True) for q in('-map','-bone')]
            else: x0,y0,x1,y1=a.getchannel('A').point(lambda v:255*(v>2)).getbbox(); x0,y0,x1,y1=max(0,x0-4),max(0,y0-4),min(a.width,x1+4),min(a.height,y1+4); a.crop((x0,y0,x1,y1)).save(d+dst+'.webp',quality=90,method=6); D[dst]=[x0,y0,x1-x0,y1-y0]
        return {'w':round(J['w']*k),'h':round(J['h']*k),'box':D,**{q:rd(v,k) for q,v in J.items() if q not in('w','h','px','eyes')},'eyes':[[*rd(e[:4],k),*[round(z,2) for z in e[4:]]] for e in J.get('eyes',[])]}
    P0=json.load(open(r+'rig/k-body.json'))['px']*0.8; K=lambda n:P0/json.load(open(r+'rig/%s.json'%n))['px']
    out_['smudge']=layers(0.8,('k-body','smudge'),[('k-tail','smtail'),('k-crown','smcrown'),('k-whole','crown')],'k-body'); out_['smleap']=layers(K('k-leap'),('k-leap','smleap'),[('k-lcrown','smlcrown')],'k-leap'); out_['smsad']=layers(K('k-sad'),('k-sad','smsad'),[],'k-sad'); out_['twig']=layers(0.62,('t-body','twig'),[('t-head','twhead'),('t-tail','twtail')],'t-body')
    def whole(ns,k,dst): a=Image.open(r+'rig/%s.png'%ns[0]).convert('RGBA'); [a.alpha_composite(Image.open(r+'rig/%s.png'%n).convert('RGBA')) for n in ns[1:]]; a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS).save(m+'art3d/who/%s.webp'%dst,quality=88,method=6)
    whole(['k-tail','k-body','k-crown'],0.55,'smudge'); whole(['t-tail','t-body','t-head'],0.55,'twig'); Image.open(r+'den-ink.png').convert('RGB').save(m+'art3d/room/den.webp',quality=86,method=6); Image.open(r+'scratch-ink.png').convert('RGB').resize((1080,1080),Image.LANCZOS).save(m+'art3d/room/scratch.webp',quality=84,method=6); done(); book(); print(json.dumps(out_)); sys.exit()
c=np.asarray(Image.open(r+'coin-4.png').convert('RGB'),np.float32)/255; al=np.asarray(Image.open(r+'rig/coin.png').resize((c.shape[1],c.shape[0]),Image.LANCZOS),np.float32)[...,3]/255; C=Image.fromarray((np.dstack([c,np.clip((al-0.3)/0.4,0,1)])*255).astype(np.uint8)); b=C.getbbox(); C=C.crop(b); C.resize((120,int(120*C.height/C.width))).save(r+'rig/gold0.png'); C.rotate(70,expand=True,resample=Image.BICUBIC).resize((120,120)).save(r+'rig/gold1.png')
new=['body','arm','coin','sleeve','jar']+['jar%d'%i for i in range(6)]+['face','steal','bag','throw','tjar','wrist','leap','cast','gold0','gold1','whole','fib','whopper','pruett','phat','stranger','shand','soot','sootail','sjar','spounce','sglow','sface','hush','hwa','hwb','lbody','lhead','cold','bail','baila','bailk','lbust','lbusth']; keep=[]
def fit(src,dst,k): # the brush pictures are drawn bigger than the game needs
    a=Image.open(r+'rig/%s.png'%src); a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS).save(r+'rig/%s.png'%dst); [Image.open(r+'rig/%s%s.png'%(src,m_)).save(r+'rig/%s%s.png'%(dst,m_)) for m_ in('-map','-bone')]
for a_,b_,k in(('s-body','soot',0.8),('s-tail','sootail',0.8),('s-pounce','spounce',0.8),('s-glow','sglow',0.75),('s-face','sface',0.8),('h-body','hush',0.55),('h-wa','hwa',0.55),('h-wb','hwb',0.55),('l-body','lbody',0.62),('l-head','lhead',0.62),('w-body','cold',0.6),('b-bailb','bail',0.62),('b-baila','baila',0.62),('b-bailk','bailk',0.62),('z-lampb','lbust',0.72),('z-lamph','lbusth',0.72)): fit(a_,b_,k)
[os.remove(r+'rig/%s%s.png'%(n,m_)) for n in('hwa','hwb','lhead','baila','bailk','lbusth') for m_ in('-map','-bone')]
for n in('hwa','hwb','baila','bailk'): # a layer that rides on another keeps only the part with ink on it
    a=Image.open(r+'rig/%s.png'%n).convert('RGBA'); x0,y0,x1,y1=a.getchannel('A').point(lambda v:255*(v>2)).getbbox(); x0,y0,x1,y1=max(0,x0-4),max(0,y0-4),min(a.width,x1+4),min(a.height,y1+4); a.crop((x0,y0,x1,y1)).save(r+'rig/%s.png'%n); print('box',n,[x0,y0,x1-x0,y1-y0])
Image.open(r+'soot-jar.png').resize((131,231),Image.LANCZOS).save(r+'rig/sjar.png')
for f in os.listdir(d): os.remove(d+f)
for n,src in [(n,r+'rig/') for n in new]+[(n,old) for n in keep]:
    Image.open(src+n+'.png').save(d+n+'.webp',quality=90,method=6)
    if os.path.exists(src+n+'-map.png'): [Image.open(src+n+k+'.png').save(d+n+k+'.webp',lossless=True) for k in('-map','-bone')]
Image.open(r+'rig/whole.png').resize((683,1024),Image.LANCZOS).save(m+'art3d/who/nim.webp',quality=88,method=6)
done(); book()

for n in('fib','whopper','pruett','stranger'):
    a=Image.open(r+'rig/%s.png'%n)
    if n=='pruett': h=Image.open(r+'rig/phat.png'); a.alpha_composite(h,(350,4))
    if n=='stranger': h=Image.open(r+'rig/shand.png'); a.alpha_composite(h,(736,340))
    k=min(1,900/max(a.size)); a.resize((int(a.width*k),int(a.height*k)),Image.LANCZOS).save(m+'art3d/who/%s.webp'%n,quality=88,method=6)
a=Image.open(r+'rig/s-tail.png'); a.alpha_composite(Image.open(r+'rig/s-body.png')); j=Image.open(r+'rig/sjar.png'); a.alpha_composite(j,(746-65,900)); a.resize((round(a.width*0.68),round(a.height*0.68)),Image.LANCZOS).save(m+'art3d/who/soot.webp',quality=88,method=6)
a=Image.open(r+'rig/h-wb.png'); a.alpha_composite(Image.open(r+'rig/h-body.png')); a.alpha_composite(Image.open(r+'rig/h-wa.png')); a.resize((round(a.width*0.5),round(a.height*0.5)),Image.LANCZOS).save(m+'art3d/who/hush.webp',quality=88,method=6)
a=Image.open(r+'loft-ink.png').convert('RGB'); a.resize((1200,1440),Image.LANCZOS).save(m+'art3d/room/loft.webp',quality=86,method=6)
def still(n,k,parts,dst): # plain pictures of the lamp people, for pages that cannot draw the live fire
    a=Image.new('RGBA',Image.open(r+'rig/%s.png'%parts[0]).size); b=Image.open(r+n).convert('RGBA'); a=b; a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS).save(m+'art3d/who/%s.webp'%dst,quality=88,method=6)
still('lampa.png',0.38,['l-body'],'lamp'); w=Image.open(r+'rig/w-body.png').convert('RGBA'); g=Image.new('RGBA',w.size); import json; from PIL import ImageDraw; J=json.load(open(r+'rig/w-body.json')); D=ImageDraw.Draw(g); P=[tuple(p) for p in J['pane']]; D.polygon([P[4],P[5],P[0],P[1],P[7],P[6],P[11],P[10]],fill=(20,44,110,255)); x,y=J['face']; D.ellipse((x-95,y-60,x+95,y+130),fill=(70,130,240,255)); D.ellipse((x-62,y-10,x+62,y+115),fill=(190,220,255,255)); g.alpha_composite(w); g.resize((round(w.width*0.62),round(w.height*0.62)),Image.LANCZOS).save(m+'art3d/who/cold.webp',quality=88,method=6)
a=Image.open(r+'rig/b-baila.png').convert('RGBA'); [a.alpha_composite(Image.open(r+'rig/b-bail%s.png'%c_).convert('RGBA')) for c_ in 'bk']; a.resize((round(a.width*0.55),round(a.height*0.55)),Image.LANCZOS).save(m+'art3d/who/bail.webp',quality=88,method=6)
a=Image.open(r+'vault-ink.png').convert('RGB'); a.resize((1200,1440),Image.LANCZOS).save(m+'art3d/room/vault.webp',quality=86,method=6)
a=Image.open(r+'gallery-ink.png').convert('RGB'); a.resize((1200,1440),Image.LANCZOS).save(m+'art3d/room/gallery.webp',quality=86,method=6)
done()
# stage 5: the emptied hall, the first morning, and the city cut out of its sky, by night and by day
Image.open(r+'gallery2-ink.png').convert('RGB').resize((1200,1440),Image.LANCZOS).save(m+'art3d/room/gallery2.webp',quality=86,method=6)
Image.open(r+'hockday-ink.png').convert('RGB').resize((1200,2280),Image.LANCZOS).save(m+'art3d/room/morning.webp',quality=86,method=6)
for n,a in(('citynight',Image.open(m+'art3d/room/hock.webp').convert('RGB')),('cityday',Image.open(r+'hockday-ink.png').convert('RGB').resize((1200,2280),Image.LANCZOS))): a.putalpha(Image.open(r+'hockday-solid.png').convert('L').resize((1200,2280),Image.LANCZOS)); a.save(m+'art3d/room/%s.webp'%n,quality=84,method=6)
done()
