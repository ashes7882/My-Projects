# Part of tavern3d.py: what is in the room. x runs along the back wall, y comes towards you (negative), z is up.
WX,WS,WR,SPR=1.26,1.10,0.68,2.16 # the window: middle, sill, half width, where the arch begins
FX=3.16 # the middle of the fireplace
def group(name,objs): GR[name]=GR.get(name,[])+objs
GR={}
SUN=[[[-25.0,-14.0],[-10.6,-27.4],[11.3,-13.2],[11.3,-10.9],[-4.1,1.9],[-19.9,3.6],[-20.0,3.5]],[[51.0,-1.9],[49.9,4.8],[48.3,9.9],[47.7,9.7],[22.3,-12.3],[22.6,-14.7],[36.2,-37.4],[40.6,-33.1],[44.6,-27.7],[47.7,-21.7],[49.8,-15.3],[50.9,-8.6]],[[5.1,49.4],[0.2,50.3],[-6.5,50.4],[-6.7,50.4],[-21.3,20.8],[-21.0,15.0],[-5.3,12.0],[8.4,26.9]],[[-41.5,-29.6],[-39.9,-32.9],[-36.1,-38.5],[-31.4,-43.3],[-26.1,-47.4],[-20.1,-50.6],[-13.8,-52.8],[-12.1,-53.1],[-13.3,-35.4],[-26.5,-20.8]],[[19.1,-20.2],[-4.2,-32.1],[-3.2,-49.8],[1.7,-50.8],[8.5,-51.0],[15.2,-50.2],[21.7,-48.4],[27.8,-45.5],[28.3,-45.2]],[[-12.0,50.1],[-18.5,49.1],[-24.9,47.2],[-31.0,44.2],[-36.5,40.3],[-41.0,36.0],[-26.5,20.4]],[[46.5,18.0],[46.3,19.3],[44.4,25.8],[41.4,31.9],[37.6,37.4],[32.9,42.3],[27.5,46.4],[21.6,49.5],[15.2,51.8],[13.4,52.1],[16.7,29.5],[45.9,17.9]],[[-43.8,29.2],[-44.1,28.8],[-47.3,22.9],[-49.6,16.5],[-50.9,9.9],[-50.9,9.4],[-26.2,10.0],[-26.1,10.1],[-27.3,15.7]],[[16.0,23.0],[3.6,7.0],[19.0,-5.8],[46.1,14.0]],[[-51.9,4.3],[-52.5,-2.0],[-52.1,-8.7],[-50.6,-15.3],[-48.1,-21.6],[-46.6,-24.2],[-32.3,-14.1],[-27.2,3.3]]] # the stolen sun in ten pieces, as in js/art.js
def floor():
    h=Heap('floor',0.006); y=0.25
    x=-0.6
    while x<7.6:
        w=R.uniform(0.17,0.25); y=0.2-R.uniform(0,1.6)
        h.box((x+w/2,0.1+(y-0.1)/2,-0.02),(w-0.008,abs(y-0.3),0.04),'floor',jit=0.0015,long=1)
        while y>-11:
            L=R.uniform(1.3,2.9); h.box((x+w/2,y-L/2,-0.02+R.uniform(-0.003,0.003)),(w-0.008,L-0.008,0.04),'floor',jit=0.0015,long=1); y-=L
        x+=w
    h.box((3.5,-5,-0.07),(9,13,0.04),'soot'); return [h.done()]
def walls():
    o=[]; b=bpy.data.meshes.new('w'); bm=bmesh.new(); prof=[(WX-WR,WS),(WX+WR,WS),(WX+WR,SPR)]+[(WX+WR*math.cos(a),SPR+WR*math.sin(a)) for a in [pi*i/24 for i in range(1,24)]]+[(WX-WR,SPR)]
    # the wall round the hole: strips from the outline of the window to the edges of the wall
    X0,X1,Z0,Z1=-0.1,7.0,0,4.3; ring=[bm.verts.new((x,0,z)) for x,z in prof]; back=[bm.verts.new((x,0.34,z)) for x,z in prof]; n=len(prof)
    def out(x,z): # where the ray from the middle of the window leaves the wall
        cx,cz=WX,1.9; dx,dz=x-cx,z-cz; t=min([(X1-cx)/dx if dx>1e-6 else 9e9,(X0-cx)/dx if dx<-1e-6 else 9e9,(Z1-cz)/dz if dz>1e-6 else 9e9,(Z0-cz)/dz if dz<-1e-6 else 9e9]); return cx+dx*t,cz+dz*t
    far=[bm.verts.new((q[0],0,q[1])) for q in [out(*p) for p in prof]]
    corners={}
    for i in range(n):
        j=(i+1)%n; bm.faces.new((ring[i],ring[j],far[j],far[i])); bm.faces.new((ring[j],ring[i],back[i],back[j])); a,c=far[i].co,far[j].co
        if abs(a.x-c.x)>1e-4 and abs(a.z-c.z)>1e-4: k=bm.verts.new((X0 if min(a.x,c.x)<X0+1e-3 else X1,0,Z0 if min(a.z,c.z)<Z0+1e-3 else Z1)); bm.faces.new((far[i],far[j],k))
    bm.to_mesh(b); bm.free(); b.materials.append(M['plaster']); ob=bpy.data.objects.new('wall',b); sc.collection.objects.link(ob); o.append(ob)
    h=Heap('left',0); h.box((-0.05,-3.5,2.1),(0.1,7.4,4.4),'plaster'); o.append(h.done())
    t=Heap('timber',0.014)
    for x in(0.07,): t.box((x,-0.06,1.9),(0.17,0.15,3.9),'beam',jit=0.008)
    t.box((2.28,-0.05,1.9),(0.17,0.13,3.9),'beam',jit=0.008); t.box((0.36,-0.045,2.05),(0.13,0.11,3.6),'beam',jit=0.008) if 0 else None
    for x0,x1 in((0.12,2.22),): t.box(((x0+x1)/2,-0.05,3.06),(x1-x0,0.13,0.15),'beam',jit=0.008)
    t.box((1.2,-0.05,0.98),(2.3,0.14,0.10),'beam',jit=0.006)
    for s_,x in((1,0.30),(-1,2.08)): t.box((x,-0.05,3.30),(0.10,0.11,0.62),'beam',rot=ry(s_*0.72),jit=0.006)
    for i in range(12): x=0.20+i*0.175; t.box((x+0.08,-0.028,0.50),(0.160,0.045,0.86),'panel',jit=0.002,long=2)
    t.box((1.2,-0.06,0.06),(2.3,0.06,0.12),'panel')
    # the left wall: a timber frame, and planks low down
    for y in(-1.18,-2.42,-3.7): t.box((0.05,y,1.9),(0.12,0.16,3.9),'beam',jit=0.008)
    t.box((0.05,-2.2,3.06),(0.12,4.6,0.15),'beam',jit=0.008); o.append(t.done()); return o
def ceiling():
    h=Heap('ceil',0.016); 
    for i in range(30): h.box((3.2,0.1-i*0.28,3.86),(8.4,0.268,0.04),'panel',jit=0.004,long=0)
    for y in(-0.55,-2.0,-3.5,-5.0): h.box((3.2,y,3.67),(8.4,0.25,0.29),'beam',jit=0.014,long=0)
    for x in(0.9,2.75,4.6): h.box((x,-3.0,3.77),(0.17,7,0.14),'beam',jit=0.01,long=1)
    for y in(-0.55,-2.0): h.box((0.30,y,3.36),(0.11,0.13,0.80),'beam',rot=ry(0.80),jit=0.006,long=2)
    return [h.done()]
def window():
    f=Heap('frame',0.010); n=17
    for i in range(n): # a stone arch, one stone at a time
        a=pi*(i+0.5)/n; r=WR+0.075; f.box((WX+math.cos(a)*r,-0.035,SPR+math.sin(a)*r),(pi*r/n-0.010,0.17,0.15 if i!=n//2 else 0.22),'stone',rot=ry(pi/2-a) ,jit=0.006)
    for s_ in(-1,1):
        z=WS
        while z<SPR-0.05: L=R.uniform(0.15,0.24); L=min(L,SPR-z); f.box((WX+s_*(WR+0.075),-0.035,z+L/2),(0.15+R.uniform(-0.01,0.02),0.17,L-0.010),'stone',jit=0.006); z+=L
    f.box((WX,-0.10,WS-0.045),(2*WR+0.44,0.34,0.09),'oak',jit=0.005)
    g=Heap('panes',0.004); ob=lambda c,s,**k: g.box(c,s,'iron',**k)
    for x in(-0.34,0,0.34): top=SPR+math.sqrt(max(0,WR*WR-x*x)); g.box((WX+x,0.10,(WS+top)/2),(0.028 if x else 0.05,0.04,top-WS),'beam')
    for z in(1.42,1.76,2.12,2.44): w=WR if z<=SPR else math.sqrt(WR*WR-(z-SPR)**2); g.box((WX,0.10,z),(2*w,0.035,0.05 if z==2.12 else 0.026),'beam')
    c=Heap('curtain',0,True) # heavy, and not quite clean
    for s_ in(-1,1):
        def fn(u,v,s_=s_): pinch=0.42+0.58*abs(v-0.30)**0.9*1.45; w=0.50*min(1,pinch); x=WX+s_*(WR+0.20-w*(1-u)+0.02); return (x,-0.13-0.045*math.sin(u*21+v*1.5)-0.03*math.sin(u*9+1),0.93+v*1.98)
        c.sheet(fn,46,26,'red'); q=[(WX+s_*(WR+0.24-0.44*k/8),-0.20-0.03*math.sin(k),0.93+1.98*0.30-0.03*math.sin(pi*k/8)) for k in range(9)]; c.tube(q,0.020,'gold')
    rod=Heap('rod',0,True); rod.tube([(WX-1.0,-0.16,2.93),(WX+1.0,-0.16,2.93)],0.018,'brass'); [rod.lathe((WX+s_*1.02,-0.16,2.90),[(0.001,0),(0.03,0.03),(0.001,0.06)],'brass',12) for s_ in(-1,1)]
    for s_ in(-1,1):
        for k in range(7): x=WX+s_*(0.42+0.08*k); a=[(x+0.026*math.cos(t),-0.16+0.004*math.sin(t),2.93+0.026*math.sin(t)) for t in [2*pi*i/10 for i in range(11)]]; rod.tube(a,0.004,'brass',5)
    s=Heap('sill',0.006); jar(s,(WX-0.46,-0.13,WS),0.95); book(s,(WX+0.38,-0.12,WS),'red',0.2,True); book(s,(WX+0.39,-0.12,WS+0.036),'teal',-0.1,True,L=0.18); mug(s,(WX+0.12,-0.13,WS),0.8,0.4,False); candle(s,(WX+0.40,-0.12,WS+0.072),0.8)
    return [f.done(),g.done(),c.done(0.006),rod.done(),s.done()]
def fireplace():
    o=[]; h=Heap('hearth',0.016); hw,ow,oh=0.80,0.43,0.66; D=0.46 # half width of it all, half width of the hole, where its arch begins
    def rows(x0,x1,z0,z1,yf,size,m,skip=None,inset=None):
        z=z0
        while z<z1-0.03:
            rh=min(R.uniform(*size),z1-z); a0=x0+(inset(z) if inset else 0); a1=x1-(inset(z) if inset else 0); x=a0
            while x<a1-0.02:
                w=min(R.uniform(size[0]*1.3,size[1]*2.0),a1-x); w=a1-x if a1-x-w<0.07 else w; c=(x+w/2,z+rh/2)
                if not(skip and skip(c[0],c[1],w,rh)): h.box((c[0],yf+0.11+R.uniform(-0.012,0.012),c[1]),(w-0.012,0.24,rh-0.012),m,jit=0.010,long=0)
                x+=w
            z+=rh
    hole=lambda x,z,w,q: abs(x-FX)<ow+0.10 and z<oh or (z>=oh and math.hypot(x-FX,z-oh)<ow+0.13)
    rows(FX-hw,FX+hw,0,1.32,-D,(0.13,0.20),'stone',hole)
    for i in range(11): a=pi*(i+0.5)/11; r=ow+0.075; h.box((FX+math.cos(a)*r,-D+0.09,oh+math.sin(a)*r),(pi*r/11-0.006,0.30,0.17 if i!=5 else 0.25),'stone',rot=ry(pi/2-a),jit=0.007)
    for s_ in(-1,1):
        z=0
        while z<oh-0.04: L=min(R.uniform(0.15,0.23),oh-z); h.box((FX+s_*(ow+0.075),-D+0.09,z+L/2),(0.16,0.30,L-0.010),'stone',jit=0.007); z+=L
    rows(FX-0.66,FX+0.66,1.50,3.9,-0.33,(0.10,0.145),'brick',None,lambda z:max(0,(z-1.5))*0.055); [h.box((FX+s_*(hw-0.03),-D/2+0.03,0.66),(0.05,D-0.06,1.30),'stone') for s_ in(-1,1)]
    h.box((FX,-D-0.24,0.03),(2*hw+0.24,0.58,0.09),'stone',jit=0.006); o.append(h.done())
    k=Heap('inside',0); k.sheet(lambda u,v:(FX+(u-0.5)*1.0,-0.02,v*1.25),1,1,'soot'); [k.sheet(lambda u,v,s_=s_:(FX+s_*(ow+0.005),-D+0.04+u*(D-0.05),v*1.2),1,1,'soot') for s_ in(-1,1)]; k.box((FX,-0.2,1.16),(0.98,0.42,0.04),'soot'); o.append(k.done())
    m=Heap('mantel',0.018); m.box((FX,-D-0.08,1.41),(2*hw+0.30,0.40,0.145),'beam',jit=0.012,long=0); [m.box((FX+s_*0.62,-D-0.09,1.25),(0.13,0.24,0.20),'beam',rot=None,jit=0.01,long=2) for s_ in(-1,1)]; y=-D-0.10; z=1.485
    candle(m,(FX-0.72,y,z),1.1,0.17); candle(m,(FX-0.60,y-0.03,z),1.0,0.10); [book(m,(FX+0.30+i*0.040,y,z),c,0,t=0.036,L=R.uniform(0.17,0.22)) for i,c in enumerate(('blue','red','cream','teal','plum'))]; jar(m,(FX+0.62,y,z),1.0); mug(m,(FX-0.40,y,z),0.9,2.6,False); candle(m,(FX+0.76,y-0.04,z),0.9,0.12)
    # a stolen picture of the stolen sun
    zc=2.18; ys=-0.40; [m.box((FX+a,ys-0.02,zc+b),s_,'brass',long=l_) for a,b,s_,l_ in((0,0.30,(0.86,0.06,0.065),0),(0,-0.30,(0.86,0.06,0.065),0),(0.40,0,(0.065,0.06,0.56),2),(-0.40,0,(0.065,0.06,0.56),2))]; m.sheet(lambda u,v:(FX+(u-0.5)*0.78,ys-0.004,zc+(v-0.5)*0.56),1,1,'blue')
    for i,P in enumerate(SUN): # ten pieces, and a crack between every two of them
        o_=len(m.v); m.v+=[(FX+x*0.0049,ys-0.012-0.002*(i%3),zc+0.005-y*0.0049) for x,y in P]; m.f.append(list(range(o_,len(m.v)))); m.uv.append([(0,0)]*len(P)); m.m.append(m.mi(('gold','cream','gold','orange','gold')[i%5]))
    o.append(m.done())
    w=Heap('logs',0.008,True)
    for i,(x,y_,z_,a,t) in enumerate(((-0.14,-0.26,0.13,0.25,0.05),(0.15,-0.24,0.13,-0.3,-0.04),(0.0,-0.30,0.22,0.05,0.10),(0.03,-0.18,0.24,1.2,-0.1))): w.lathe((FX+x,y_,z_),[(0.045,-0.24),(0.055,-0.22),(0.050,0),(0.056,0.22),(0.044,0.24)],'soot',10,rot=rz(a)@ry(pi/2+t))
    for i in range(46): w.lathe((FX+R.gauss(0,0.17),-0.25+R.gauss(0,0.06),0.085+R.uniform(0,0.05)),[(0.004,-0.015),(R.uniform(0.012,0.026),0),(0.004,0.015)],'coal',6)
    [w.tube([(FX+a,-0.42,0.08),(FX+a,-0.42,0.26)],0.012,'iron') for a in(-0.28,0.28)]; w.tube([(FX-0.30,-0.42,0.15),(FX+0.30,-0.42,0.15)],0.010,'iron'); o.append(w.done())
    q=Heap('tools',0.005); [q.tube([(FX-0.98+0.06*i,-0.36,0.03),(FX-0.94+0.05*i,-0.12,0.98)],0.010,'iron') for i in range(3)]; q.lathe((FX+1.02,-0.62,0),[(0.15,0),(0.19,0.05),(0.20,0.30),(0.18,0.32)],'oak',16); [q.lathe((FX+1.02+R.uniform(-0.08,0.08),-0.62+R.uniform(-0.08,0.08),0.2),[(0.03,0),(0.034,0.30)],'beam',9,rot=rx(R.uniform(-0.2,0.2))@ry(R.uniform(-0.2,0.2))) for _ in range(6)]; o.append(q.done()); return o
def bar():
    o=[]; h=Heap('bar',0.012); X=1.02; y0,y1=-1.05,-6.2; ym=(y0+y1)/2; L=y0-y1
    h.box((X-0.24,ym,1.075),(0.66,L+0.10,0.075),'oak',jit=0.004,long=1); h.box((X-0.24,ym,1.02),(0.58,L+0.04,0.05),'beam',long=1); h.box((X-0.26,ym,0.52),(0.46,L,1.0),'teal',long=2); h.box((X+0.02,ym,0.09),(0.10,L,0.18),'beam',long=1); h.box((X+0.01,ym,0.95),(0.07,L,0.08),'beam',long=1)
    y=y0-0.06; i=0
    while y>y1+0.5: h.box((X+0.005,y,0.55),(0.075,0.09,0.76),'beam',long=2); h.box((X-0.005,y-0.33,0.55),(0.045,0.44,0.60),'teal',long=2); h.box((X+0.015,y-0.33,0.55),(0.030,0.30,0.44),'panel',long=2); y-=0.62
    h.box((X-0.26,y0-0.02,0.55),(0.42,0.07,0.80),'teal',long=2); h.box((X-0.26,y0+0.02,0.55),(0.30,0.03,0.56),'panel',long=2); o.append(h.done())
    r=Heap('rail',0,True); r.tube([(X+0.17,y0+0.02,0.20),(X+0.17,y1,0.20)],0.020,'brass'); [r.tube([(X+0.03,y,0.20),(X+0.17,y,0.20)],0.014,'brass') for y in(-1.2,-2.3,-3.4)]
    for k in range(3): p=(X-0.30,y0-0.42-k*0.17,1.11); r.lathe(p,[(0.05,0),(0.045,0.02),(0.020,0.04),(0.020,0.24),(0.030,0.26),(0.001,0.28)],'brass',14); r.tube([(p[0]+0.01,p[1],1.29),(p[0]+0.12,p[1],1.29),(p[0]+0.13,p[1],1.24)],0.013,'brass'); r.lathe((p[0],p[1],1.38),[(0.014,0),(0.024,0.05),(0.020,0.13),(0.001,0.15)],('red','blue','cream')[k],12)
    o.append(r.done()); t=Heap('ontop',0.005); z=1.113; jar(t,(X-0.10,y0-0.16,z),1.25); mug(t,(X-0.03,y0-0.98,z),1.1,0.3); mug(t,(X-0.14,y0-1.13,z),1.1,-0.5); bottle(t,(X-0.36,y0-0.14,z),'g1',1.1,1); bottle(t,(X-0.28,y0-0.22,z),'g2',1.05,0); candle(t,(X-0.02,y0-0.40,z),1.2); jar(t,(X-0.12,y0-1.42,z),1.15); mug(t,(X-0.06,y0-1.75,z),1.1,0.2); o.append(t.done())
    s=Heap('shelves',0.006)
    for zi,z in enumerate((1.34,1.76,2.18,2.60)):
        s.box((0.13,-1.72,z),(0.26,2.9,0.045),'oak',jit=0.003,long=1); y=-0.34
        while y>-3.1:
            k=R.random()
            if k<0.66: bottle(s,(0.13+R.uniform(-0.04,0.04),y,z+0.023),R.choice(('g1','g1','g2','g3','g3','g4','g5','g6')),R.uniform(0.95,1.12),R.randrange(3)); y-=R.uniform(0.105,0.135)
            elif k<0.86: jar(s,(0.13,y-0.02,z+0.023),R.uniform(0.95,1.15),R.random()<0.75); y-=0.165
            else: mug(s,(0.14,y-0.01,z+0.023),1.0,0.2,False); y-=0.17
    for y in(-0.25,-1.70,-3.12): s.box((0.12,y,1.95),(0.24,0.055,1.66),'beam',long=2)
    s.box((0.14,-1.72,2.86),(0.32,3.0,0.10),'beam',jit=0.004,long=1); o.append(s.done()); return o
def things():
    o=[]; h=Heap('things',0.008); c=at(596,10.15) # the rug, made of a sunrise
    q=0.30; u,w=Vector((math.cos(q),math.sin(q),0)),Vector((-math.sin(q),math.cos(q),0)); LX,LY=1.36,0.86 # woven, and walked on: a dark border, a gold line, and a lozenge with a star in it
    def flat(P,m,z): o_=len(h.v); h.v+=[tuple(c+u*a+w*b+Vector((0,0,zz))) for zz in(z-0.004,z) for a,b in P]; n=len(P); h.f+=[[o_+n+k for k in range(n)]]+[[o_+k,o_+(k+1)%n,o_+n+(k+1)%n,o_+n+k] for k in range(n)]; h.uv+=[[(0,0)]*n]+[[(0,0)]*4]*n; h.m+=[h.mi(m)]*(n+1)
    R4=lambda a,b:[(-a,-b),(a,-b),(a,b),(-a,b)]; flat(R4(LX,LY),'blue',0.008); flat(R4(LX-0.17,LY-0.17),'gold',0.011); flat(R4(LX-0.195,LY-0.195),'red',0.014)
    for k in range(13): x=-LX+0.085+(2*LX-0.17)*k/12; [flat([(x-0.052,y_),(x,y_-0.045),(x+0.052,y_),(x,y_+0.045)],'cream' if k%2 else 'gold',0.0115) for y_ in(-LY+0.085,LY-0.085)]
    for k in range(1,8): y_=-LY+0.085+(2*LY-0.17)*k/8; [flat([(x-0.045,y_),(x,y_-0.052),(x+0.045,y_),(x,y_+0.052)],'gold' if k%2 else 'cream',0.0115) for x in(-LX+0.085,LX-0.085)]
    A9,B9=LX-0.195,LY-0.195
    for sx in(-1,1):
        for sy in(-1,1): flat([(sx*A9,sy*B9),(sx*(A9-0.46),sy*B9),(sx*(A9-0.33),sy*(B9-0.13)),(sx*(A9-0.16),sy*(B9-0.16)),(sx*(A9-0.13),sy*(B9-0.25)),(sx*A9,sy*(B9-0.36))],'plum',0.0165)
    flat([(-0.78,0),(-0.42,-0.20),(0,-0.50),(0.42,-0.20),(0.78,0),(0.42,0.20),(0,0.50),(-0.42,0.20)],'plum',0.0165); flat([(-0.62,0),(-0.33,-0.15),(0,-0.39),(0.33,-0.15),(0.62,0),(0.33,0.15),(0,0.39),(-0.33,0.15)],'gold',0.019); flat([(-0.55,0),(-0.29,-0.13),(0,-0.345),(0.29,-0.13),(0.55,0),(0.29,0.13),(0,0.345),(-0.29,0.13)],'blue',0.0215); flat([((0.235 if k%2==0 else 0.085)*math.cos(pi*k/8),(0.235 if k%2==0 else 0.085)*math.sin(pi*k/8)) for k in range(16)],'cream',0.024)
    [flat([(sx*0.93,0.07*sy),(sx*0.99,0),(sx*0.93,-0.07*sy),(sx*0.87,0)],'gold',0.0165) for sx in(-1,1) for sy in(1,)]
    for sx in(-1,1):
        for k in range(30): y_=-LY+0.02+(2*LY-0.04)*k/29; p=c+u*(sx*(LX+0.045))+w*y_; h.box((p.x,p.y,0.006),(0.095,0.016,0.010),'cream',rz(q+R.uniform(-0.12,0.12)))
    # a chest that is not theirs, and pictures that are not either
    p=(2.18,-0.42,0); a=rz(-0.12); h.box((p[0],p[1],0.19),(0.66,0.40,0.36),'panel',a,long=0); [h.box((p[0]+x*math.cos(-0.12),p[1]+x*math.sin(-0.12),0.19),(0.06,0.42,0.38),'iron',a) for x in(-0.25,0,0.25)]; [h.lathe((p[0]+R.gauss(0,0.17),p[1]+R.gauss(0,0.08),0.375+R.uniform(0,0.035)),[(0.026,0),(0.026,0.006)],'brass',12,rot=rx(R.uniform(-0.7,0.7))@ry(R.uniform(-0.7,0.7))) for _ in range(70)]
    h.box((p[0]-0.02,p[1]+0.24,0.52),(0.66,0.05,0.34),'panel',rx(-0.30),long=0); jar(h,(p[0]+0.10,p[1]-0.02,0.37),0.8)
    for x,z,w,q,m,l_ in((0.72,0.36,0.52,0.66,'teal',0.20),): h.box((x+0.98,-0.16,z),(w,0.045,q),'brass',rx(-0.18),long=2); h.box((x+0.98,-0.188,z),(w-0.12,0.035,q-0.12),m,rx(-0.18),long=2)
    # barrels at the end of the bar
    for x,y,z,s_ in((0.40,-0.52,0,1.0),): h.lathe((x,y,z),[(0.21*s_,0),(0.255*s_,0.16*s_),(0.27*s_,0.32*s_),(0.255*s_,0.48*s_),(0.21*s_,0.64*s_)],'oak',18); [h.lathe((x,y,z+q*s_),[(r_*s_,0),(r_*s_,0.045*s_)],'iron',18) for q,r_ in((0.06,0.238),(0.20,0.268),(0.41,0.270),(0.545,0.240))]; jar(h,(x-0.04,y-0.02,0.64),1.15); mug(h,(x+0.12,y-0.05,0.64),1.0,0.3)
    # on the wall between the window and the fire: a map, notes, a hat
    for x,z,w,q,r_,m in((2.02,2.40,0.20,0.27,0.05,'paper'),(0.30,2.45,0.22,0.30,-0.05,'paper'),(0.33,2.05,0.17,0.21,0.08,'paper'),(0.30,1.62,0.19,0.25,-0.03,'cream')): h.box((x,-0.012,z),(w,0.006,q),m,ry(r_)); h.lathe((x,-0.02,z+q*0.42),[(0.008,0),(0.008,0.01)],'red',8)
    for x,z in((FX+0.86,1.85),(FX+1.02,2.35)): h.box((x+0.10,-0.012,z),(0.24,0.006,0.32),'paper',ry(0.05))
    o.append(h.done()); return o
def herbs(h,q): # a bunch, upside down: stems, and leaves that get wider lower down
    h.lathe((q.x,q.y,3.44),[(0.022,0),(0.026,0.02),(0.022,0.04)],'rope',10); h.tube([(q.x,q.y,3.46),(q.x,q.y,3.60)],0.005,'rope',5)
    for _ in range(9): a,t=R.uniform(0,2*pi),R.uniform(0.05,0.34); h.tube([(q.x,q.y,3.52),(q.x+math.cos(a)*t*0.10,q.y+math.sin(a)*t*0.10,3.40),(q.x+math.cos(a)*t*0.36,q.y+math.sin(a)*t*0.36,3.17)],0.005,'green',5)
    for _ in range(34): a,t,z_=R.uniform(0,2*pi),R.uniform(0.0,1.0)**0.7,R.uniform(0,1); r_=(0.03+0.10*z_)*t; h.lathe((q.x+math.cos(a)*r_,q.y+math.sin(a)*r_,3.36-0.25*z_),[(0.001,-0.045),(0.020,-0.012),(0.017,0.012),(0.001,0.040)],'green',6,rot=rx(R.uniform(-0.7,0.7))@ry(R.uniform(-0.7,0.7)),cap=False)
def lamps():
    h=Heap('hang',0.004); y=[]
    for X,d,z,s_ in((150,9.4,2.95,1.35),(318,11.6,2.62,1.3),(470,10.6,3.08,1.2),(742,11.4,2.86,1.35),(905,9.6,3.02,1.3),(1075,10.9,2.72,1.35),(612,12.3,3.12,1.1),(1010,12.2,3.18,1.1)): p=at(X,d,z); jar(h,(p.x,p.y,p.z),s_,True,3.8)
    # an old cartwheel with candles on it
    p=at(566,9.7,0); zc=3.12; n=34; h.tube([(p.x+0.46*math.cos(2*pi*i/n),p.y+0.46*math.sin(2*pi*i/n),zc) for i in range(n+1)],0.030,'beam'); [h.box((p.x,p.y,zc),(0.92,0.042,0.036),'beam',rz(pi*i/3)) for i in range(3)]; h.lathe((p.x,p.y,zc-0.05),[(0.07,0),(0.08,0.05),(0.05,0.11)],'iron',14)
    for i in range(8): a=2*pi*i/8+0.2; candle(h,(p.x+0.46*math.cos(a),p.y+0.46*math.sin(a),zc+0.03),1.0)
    for i in range(4): a=pi/2*i+0.4; h.tube([(p.x+0.44*math.cos(a),p.y+0.44*math.sin(a),zc),(p.x,p.y,3.62)],0.006,'iron',6)
    # herbs and onions along the beam
    for X,d in((400,11.1),(1000,11.4),(230,10.8)): q=at(X,d,3.5); herbs(h,q)
    return [h.done()]
def table(X,d,r=0.50,zt=0.74):
    p=at(X,d); h=Heap('table',0.010); n=9; z=zt
    for i in range(n): x=-r+(i+0.5)*2*r/n; L=2*math.sqrt(max(0.02,r*r-x*x)); h.box((p.x+x*RT.x*1.0,p.y+x*RT.y*1.0,z-0.022),(2*r/n-0.005,L,0.044),'oak',rz(yaw),jit=0.002,long=1)
    m=36; h.tube([(p.x+(r+0.005)*math.cos(2*pi*i/m),p.y+(r+0.005)*math.sin(2*pi*i/m),z-0.024) for i in range(m+1)],0.026,'beam'); h.lathe((p.x,p.y,0.06),[(0.13,0),(0.10,0.04),(0.055,0.10),(0.075,0.24),(0.050,0.34),(0.060,0.52),(0.12,0.62)],'beam',18); [h.box((p.x+math.cos(a)*0.19,p.y+math.sin(a)*0.19,0.045),(0.40,0.085,0.07),'beam',rz(a)) for a in(yaw+0.4,yaw+0.4+2*pi/3,yaw+0.4+4*pi/3)]
    P=lambda a,b,zz=0:(p.x+RT.x*a-F.x*b,p.y+RT.y*a-F.y*b,z+zz) # to the right, and towards you
    jar(h,P(-0.05,-0.20),1.35); mug(h,P(0.26,-0.10),1.25,0.5); mug(h,P(-0.31,0.02),1.25,2.8); bottle(h,P(0.13,-0.28),'g1',1.1,1); candle(h,P(-0.24,-0.22),1.1,0.12)
    for i,(a,m_) in enumerate(((-0.35,'cream'),(-0.12,'red'),(0.12,'plum'),(0.36,'gold'))): h.box(P(0.02+0.06*(i-1.5),0.16+0.012*abs(i-1.5),0.004+0.002*i),(0.085,0.125,0.0025),m_,rz(yaw-a))
    for i in range(3):
        for k in range((6,3,4)[i]): h.lathe(P(0.20+0.075*(i%2),0.12+0.07*i-0.05,0.001+0.009*k),[(0.029,0),(0.029,0.008)],'brass',16)
    [h.lathe(P(R.uniform(-0.25,0.1),R.uniform(0.2,0.34),0.001),[(0.027,0),(0.027,0.007)],'brass',16) for _ in range(5)]; return [h.done()]
def city():
    h=Heap('city',0.02); 
    for i in range(150): # crooked roofs, all the way to the clock tower
        d=R.uniform(3,16); x=WX+R.uniform(-1.4,1.0)*(1+d*0.42)-d*0.42; w,q=R.uniform(0.5,1.0),R.uniform(0.5,1.1); z=0.1-d*0.06+R.uniform(-0.2,0.35); a=rz(R.uniform(-0.3,0.3)); h.box((x,d,z-1.2),(w,w*0.9,2.4+q),'plum',a); zt=z+q/2; r=Heap; V=[(-w*0.62,0),(w*0.62,0),(0,w*R.uniform(0.7,1.25))]; o_=len(h.v); h.v+=[(x+a_[0],d+yy,zt+a_[1]) for yy in(-w*0.55,w*0.55) for a_ in V]
        for f in((0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)): h.f.append([o_+k for k in f]); h.uv.append([(0,0)]*len(f)); h.m.append(h.mi('blue'))
        if R.random()<0.7: h.box((x+R.uniform(-w*0.25,w*0.25),d-w*0.46,z+q*0.2),(0.10,0.03,0.14),'glow')
        if R.random()<0.35: h.box((x+w*0.3,d,zt+w*0.6),(0.10,0.10,0.35),'plum')
    x=WX-4.55; d=11; h.box((x,d,0.0),(0.80,0.80,5.0),'plum'); h.box((x,d,2.45),(1.0,1.0,0.14),'blue'); h.lathe((x,d-0.42,1.98),[(0.29,0),(0.29,0.05)],'glow',28,rot=rx(pi/2)); h.lathe((x,d,2.5),[(0.62,0),(0.26,0.65),(0.05,1.3),(0.001,1.5)],'blue',8); return [h.done()]
def stool(X,d): # somebody has just got up from it
    p=at(X,d); h=Heap('stool',0.008); z=0.485; h.lathe((p.x,p.y,z-0.05),[(0.128,0),(0.140,0.012),(0.140,0.040),(0.130,0.050)],'oak',26); T=[]
    for i in range(4): a=yaw+pi/4+pi/2*i+0.2; q=Vector((math.cos(a),math.sin(a),0)); T.append(q); A0,B0=q*0.095+Vector((0,0,z-0.05)),q*0.195; m=(A0+B0)/2; v=A0-B0; h.box((p.x+m.x,p.y+m.y,m.z),(0.040,0.040,v.length),'oak',v.to_track_quat('Z','X').to_matrix(),jit=0.002,long=2)
    for i in range(4): k=0.13+0.035*(i%2); f=lambda q:q*(0.195+(0.095-0.195)*k/(z-0.05))+Vector((0,0,k)); A0,B0=f(T[i]),f(T[(i+1)%4]); m=(A0+B0)/2; v=A0-B0; h.box((p.x+m.x,p.y+m.y,m.z),(0.024,0.030,v.length),'oak',v.to_track_quat('Z','X').to_matrix(),long=2)
    return [h.done()]
# ---------- light
def light(kind,p,col,e,size=0.2,to=None,**k):
    l=bpy.data.lights.new('l',kind); l.color=col; l.energy=e
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); o.location=p; sc.collection.objects.link(o)
    if to is not None: o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o
def lights():
    light('POINT',(FX,-0.30,0.42),(1.0,0.40,0.11),62,0.16); light('AREA',(FX,-0.62,0.50),(1.0,0.42,0.13),95,0.7,(FX-0.9,-5,0.3)); light('POINT',(FX,-1.0,0.75),(1.0,0.46,0.16),20,0.3)
    light('SUN',(0,6,6),(0.40,0.58,1.0),11.0,0.012,(1.35,-3.0,-1.5)); light('AREA',(WX,0.6,2.1),(0.36,0.52,1.0),80,1.5,(WX+0.5,-4,0.2))
    for p,s in GL: light('POINT',p,(1.0,0.62,0.22),2.1*s,0.05)
    c=at(566,9.7,3.02); light('POINT',c,(1.0,0.66,0.30),42,0.45); light('AREA',at(600,4.5,4.6),(0.60,0.45,0.95),105,5.0,at(600,10.5,0.8)); light('AREA',at(1500,7.0,2.6),(1.0,0.62,0.36),45,2.0,at(700,10,0.8)); light('POINT',(0.55,-1.9,2.95),(1.0,0.60,0.26),16,0.3)
    w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.10,0.085,0.21,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.55; sc.world=w
def camera():
    c=bpy.data.cameras.new('c'); c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=36*3112/1200; c.shift_y=-(H/2-313)/W; c.clip_end=200; o=bpy.data.objects.new('c',c); o.location=CAM; o.rotation_euler=F.to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
ROOM=floor()+walls()+ceiling()+window()+fireplace()+bar()+things()+lamps(); LAMPS=list(GL); TABLE=table(600,8.35); CITY=city(); STOOL=stool(600,8.35); [setattr(o,'hide_render',True) for o in STOOL]; lights(); camera()
r=sc.render; r.engine='CYCLES'; r.resolution_x=int(W*K); r.resolution_y=int(H*K); r.film_transparent=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='16'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=5; cy.diffuse_bounces=3; cy.transparent_max_bounces=12; cy.use_adaptive_sampling=True; cy.adaptive_threshold=0.03; cy.sample_clamp_indirect=4; r.threads_mode='FIXED'; r.threads=4; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
def shoot(name,see,hold=()): # see: what the camera sees. hold: what hides things without being there itself. Everything else still throws light and shadow
    for o in ROOM+TABLE+CITY+STOOL: o.visible_camera=o in see or o in hold; o.is_holdout=o in hold
    r.filepath=OUT+name+'.png'; bpy.ops.render.render(write_still=True)
import time; t0=time.time()
if WHAT in('all','room'): [setattr(o,'hide_render',True) for o in CITY]; shoot('room',ROOM); [setattr(o,'hide_render',False) for o in CITY]; print('room',round(time.time()-t0))
if WHAT in('all','table'): [setattr(o,'hide_render',True) for o in CITY]; shoot('table',TABLE); [setattr(o,'hide_render',False) for o in CITY]; print('table',round(time.time()-t0))
if WHAT in('all','city'): [setattr(o,'hide_render',True) for o in TABLE+ROOM]; shoot('city',CITY); [setattr(o,'hide_render',False) for o in TABLE+ROOM]; print('city',round(time.time()-t0))
if WHAT in('all','stool'): [setattr(o,'hide_render',o not in STOOL) for o in ROOM+TABLE+CITY+STOOL]; shoot('stool',STOOL); print('stool',round(time.time()-t0))
if WHAT in('all','lines','stool'): # who is who, and which way it faces: one sample, no smoothing, for the ink
    cy.samples=1; cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.pixel_filter_type='BOX'; cy.filter_width=0.01; sc.view_settings.view_transform='Raw'; k2=2 if K<=1.1 else 1; r.resolution_x=int(W*K)*k2; r.resolution_y=int(H*K)*k2
    def flat(kind):
        m=bpy.data.materials.new('id'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); e=n.new('ShaderNodeEmission'); out=n.new('ShaderNodeOutputMaterial'); l.new(e.outputs[0],out.inputs[0]); c=n.new('ShaderNodeCombineColor'); l.new(c.outputs[0],e.inputs[0]); g=n.new('ShaderNodeNewGeometry')
        if kind=='id': i=n.new('ShaderNodeObjectInfo'); q=n.new('ShaderNodeCameraData'); d=n.new('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=20; l.new(q.outputs['View Z Depth'],d.inputs[0]); l.new(g.outputs['Random Per Island'],c.inputs[0]); l.new(i.outputs['Random'],c.inputs[1]); l.new(d.outputs[0],c.inputs[2])
        else: v=n.new('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(0.5,0.5,0.5); v.inputs[2].default_value=(0.5,0.5,0.5); l.new(g.outputs['Normal'],v.inputs[0]); s=n.new('ShaderNodeSeparateXYZ'); l.new(v.outputs[0],s.inputs[0]); [l.new(s.outputs[i],c.inputs[i]) for i in range(3)]
        return m
    vl=sc.view_layers[0]
    for kind in('id','nor'):
        vl.material_override=flat(kind)
        for nm,see in((('stool',STOOL),('city',CITY)) if WHAT=='stool' else (('room',ROOM),('table',TABLE),('stool',STOOL))): [setattr(o,'hide_render',o not in see) for o in ROOM+TABLE+CITY+STOOL]; shoot(nm+'-'+kind,see)
    print('lines',round(time.time()-t0))
