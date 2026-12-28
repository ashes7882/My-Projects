# The pond past the den, where the thin ones are: very still water, the moon in it, and trees that have stopped whispering. pond.py pond out.png
# The beasts stand on the far bank and the heroes on the near one. Also writes out.png.json: where the pale flowers and mushrooms glow, and where the moon lies in the water.
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wood.py')).read().split('FAR,MID,NEAR,CLOSE=')[0]) # the brush, the leaves and the trees of the wood
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); u,v=Xp/W,Yp/H; FAR,MID,NEAR,CLOSE=((58,70,128),(68,82,146),(98,118,190)),((30,37,80),(43,53,106),(80,98,170)),((17,20,48),(31,37,80),(74,92,166)),((11,12,33),(21,24,56),(60,76,148))
glowm=lambda x,y,r:np.exp(-((u-x)**2+((v-y)*H/W)**2)/(r*r)); MX,MY,MR=0.565,0.165,0.082
im=np.ascontiguousarray(mix((10,14,36),(74,92,170),np.clip(sm(0,GY,v)*0.52+glowm(MX,MY,0.30)*0.75+glowm(MX,MY,0.13)*0.35,0,1)).astype(np.float32)); th=np.linspace(0,2*math.pi,80); fp(np.c_[MX*W+np.cos(th)*MR*W,MY*H+np.sin(th)*MR*W],(232,240,255)); fp(np.c_[MX*W+np.cos(th)*MR*W*0.93-MR*W*0.05,MY*H+np.sin(th)*MR*W*0.93-MR*W*0.05],(250,252,255)); [fp(np.c_[(MX+a_)*W+np.cos(th)*r_*W,(MY+b_)*H+np.sin(th)*r_*W*0.9],(214,226,248)) for a_,b_,r_ in((0.028,0.012,0.017),(-0.030,-0.016,0.011),(0.006,-0.030,0.008),(-0.012,0.026,0.013))]
for x in np.r_[np.linspace(-0.02,0.46,9),np.linspace(0.66,1.02,7)]+rs.normal(size=16)*0.012: tree(x,GY+0.004,rs.uniform(0.010,0.017),FAR,0,0,0,4)
mist(GY-0.02,0.10,(112,132,208),0.62)
for x in np.r_[np.linspace(-0.02,0.34,5),np.linspace(0.74,1.02,4)]+rs.normal(size=9)*0.012: tree(x,GY+rs.uniform(0.012,0.026),rs.uniform(0.019,0.029),MID,0,0,0,5)
mist(GY,0.05,(112,132,208),0.52)
g=sm(GY-0.006,GY+0.012,v+0.004*np.sin(u*23+1)+0.003*np.sin(u*61))[...,None]; im=np.ascontiguousarray((im*(1-g)+mix((70,84,146),(15,18,43),sm(GY,GY+0.52,v))*g).astype(np.float32))
tree(0.115,GY+0.045,0.047,NEAR,2.2*U,0,0.3,6,-0.02); tree(0.265,GY+0.030,0.034,NEAR,2.0*U,0,0.3,5,0.02); tree(0.880,GY+0.045,0.050,NEAR,2.2*U,0,0.3,6,0.03); mist(GY+0.035,0.03,(112,132,208),0.30)
# the water: everything above the far bank, upside down, a little darker and never quite still
top=0.440+0.008*np.sin(u*9+1)+0.004*np.sin(u*27); bot=0.630+0.012*np.sin(u*7+2)+0.006*np.sin(u*21+1); side=np.clip(1-np.abs((u-0.5)/0.56)**5,0,1); t_=0.535+(top-0.535)*side**0.6; b_=0.535+(bot-0.535)*side**0.6; wet=np.clip((v-t_)*H/1.5+0.5,0,1)*np.clip((b_-v)*H/1.5+0.5,0,1); d_=np.clip((v-t_)/np.maximum(b_-t_,1e-3),0,1)
sx=(Xp+(2.0+9*d_)*U*np.sin(v*H/U*0.16+np.sin(u*9)*1.4)+(1+4*d_)*U*np.sin(v*H/U*0.41+u*21)).astype(np.float32); sy=((t_-(v-t_)*(0.455/0.19))*H).astype(np.float32); ref=cv2.remap(im,sx,np.clip(sy,0,H-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); ref=ref*0.74+np.array((8,14,40),np.float32); ref=ref*(1-0.20*d_[...,None]); im=np.ascontiguousarray((im*(1-wet[...,None])+ref*wet[...,None]).astype(np.float32))
for _ in range(70): # slow rings and glints
    y=rs.uniform(0.455,0.620); x=rs.uniform(0.03,0.97); l=rs.uniform(14,90)*U*(0.4+2.2*(y-0.44)/0.19); stroke(bez((x*W-l,y*H),(x*W,y*H+rs.normal()*3*U),(x*W+l,y*H)),rs.uniform(1.2,3.0)*U,(150,176,236) if rs.random()<0.5 else (24,34,76))
xs=np.linspace(-0.02,1.02,200); T_=np.interp(xs,u[0],t_[0]); B_=np.interp(xs,u[0],b_[0]); stroke(np.c_[xs*W,T_*H],5*U,INK); stroke(np.c_[xs*W,T_*H+5*U],3*U,(142,166,228)); stroke(np.c_[xs*W,B_*H],7*U,INK); stroke(np.c_[xs*W,B_*H-6*U],3.4*U,(132,156,222)); info['moon']=[MX,float(0.440+(0.440-MY)*0.19/0.455),MR]
def shroom(x,y,s,pal=((126,196,226),(206,244,250))):
    stroke([(x,y),(x+s*0.05,y-s*0.5),(x,y-s)],s*0.42,INK); stroke([(x,y),(x+s*0.05,y-s*0.5),(x,y-s)],s*0.24,(150,170,214)); th=np.linspace(math.pi,2*math.pi,20); C=np.r_[np.c_[np.cos(th)*s*0.72,np.sin(th)*s*0.60],[(s*0.72,s*0.12),(-s*0.72,s*0.12)]]+(x,y-s*0.85); fp((C-C.mean(0))*1.16+C.mean(0),INK); fp(C,pal[0]); fp(np.c_[np.cos(th)*s*0.46,np.sin(th)*s*0.40]+(x-s*0.12,y-s*0.95),pal[1]); info['caps'].append([float(x/W),float((y-s*0.9)/H),float(s*0.75/W)])
def pad(x,y,s,flower): # lily pads, some with a pale flower that glows
    a=np.linspace(0.35,2*math.pi-0.15,26)+rs.uniform(0,6); P=np.r_[np.c_[np.cos(a)*s,np.sin(a)*s*0.36],[(0,0)]]+(x,y); fp((P-(x,y))*1.13+(x,y+1.5*U),INK); fp(P,(44,78,104)); fp((P-(x,y))*(0.84,0.74)+(x-s*0.03,y-s*0.04),(70,116,138)); [stroke(np.linspace((x,y),(x+math.cos(q)*s*0.8,y+math.sin(q)*s*0.28),5),1.6*U,(38,66,94)) for q in a[3:22:5]]
    if not flower: return
    for q in np.linspace(math.pi*1.05,math.pi*1.95,5): e=np.array((math.cos(q)*s*0.42,math.sin(q)*s*0.52)); leaf((x,y-s*0.06),math.atan2(e[1],e[0]),np.hypot(*e),(206,232,250),1.5*U)
    info['caps'].append([float(x/W),float((y-s*0.25)/H),float(s*0.24/W)])
for x,y,s,f in((0.215,0.500,20,1),(0.262,0.512,15,0),(0.175,0.520,17,0),(0.780,0.490,16,0),(0.822,0.503,20,1),(0.330,0.585,30,1),(0.385,0.602,22,0),(0.275,0.603,24,0),(0.715,0.578,27,0),(0.668,0.596,31,1)): pad(x*W,y*H,s*U*1.15,f)
def reeds(x,y,n,h): # rushes at the water's edge
    for i in range(n):
        b=np.array((x*W+rs.normal()*n*2.6*U,y*H+rs.normal()*4*U)); l=h*U*rs.uniform(0.6,1.15); e=b+(rs.normal()*0.22*l,-l); c=((24,34,68),(48,66,118),(86,112,178))[rs.integers(3)]; P=bez(b,(b+e)/2+(rs.normal()*0.05*l,0),e); stroke(P,7.4*U*h/90,INK); stroke(P,4.4*U*h/90,c)
        if rs.random()<0.34: q=P[-4]; k=P[-1]-P[-4]; k=k/np.hypot(*k); stroke(np.linspace(q,q+k*l*0.17,6),14*U*h/90,INK); stroke(np.linspace(q+k*2*U,q+k*l*0.155,6),9.5*U*h/90,(112,74,70))
for x,y,n,h in((0.045,0.470,9,74),(0.965,0.472,9,74),(0.36,0.443,5,44),(0.71,0.441,5,44),(0.06,0.640,15,128),(0.94,0.645,15,128),(0.19,0.648,7,84),(0.83,0.646,6,84)): reeds(x,y,n,h)
# the near bank
v0=np.clip((v-b_)/(1-0.63),0,1); lit=np.exp(-((u-0.5)/0.30)**2-((v-0.74)/0.13)**2)*(v>b_); im=np.ascontiguousarray((im+np.array((44,54,92),np.float32)*(lit*0.62)[...,None]).astype(np.float32))
for _ in range(420):
    y=rs.uniform(0.645,1.0); x=rs.uniform(0,1); s=(0.30+1.35*(y-0.62)/0.38)*U; k=rs.random()
    if k<0.26: a=rs.uniform(7,19)*s; q=np.linspace(0,2*math.pi,14); P=np.c_[np.cos(q)*a,np.sin(q)*a*0.46]*(1+0.12*rs.normal(size=(14,1))); fp((x*W,y*H)+P*1.16,INK); fp((x*W,y*H)+P,(50,60,108)); fp((x*W,y*H)+P*(0.8,0.55)+(-a*0.08,-a*0.13),(86,102,162))
    elif k<0.52: leaf((x*W,y*H),rs.uniform(0,6.3),rs.uniform(9,19)*s,RUST[rs.integers(4)],1.3*s)
    else:
        for _ in range(5): a=-math.pi/2+rs.normal()*0.45; l=rs.uniform(16,42)*s; b=np.array((x*W+rs.normal()*8*s,y*H)); stroke(bez(b,b+(math.cos(a)*l*0.4,math.sin(a)*l*0.6),b+(math.cos(a)*l+rs.normal()*5*s,math.sin(a)*l*0.9)),4.2*s,((22,30,64),(56,76,142),(36,48,94))[rs.integers(3)])
for x,y,n,s in((0.155,0.705,3,19),(0.865,0.715,4,20),(0.075,0.850,3,27),(0.935,0.875,3,28),(0.415,0.424,2,9),(0.640,0.426,2,9)): [shroom((x+(i-n/2)*0.018)*W,(y+0.010*(i%2)+rs.uniform(0,0.008))*H,U*s*rs.uniform(0.75,1.15)) for i in sorted(range(n),key=lambda i:i%2)]
mist(0.440,0.014,(140,162,232),0.34); tree(0.015,0.80,0.082,CLOSE,3.4*U,0,0.5,6,0.03); tree(0.992,0.82,0.084,CLOSE,3.4*U,0,0.5,6,-0.03)
for _ in range(26): x=rs.uniform(-0.05,1.05); x=x if abs(x-0.5)>0.24 or rs.random()<0.15 else x+0.32*np.sign(x-0.5); limb((x*W,-0.02*H),math.pi/2+rs.normal()*0.55,U*rs.uniform(70,180),U*rs.uniform(3,7),CLOSE,2.0*U,2,0.75,-0.02)
vg=1-0.52*np.clip(np.hypot((u-0.5)/0.80,(v-0.45)/0.76)-0.42,0,1)[...,None]; im=im*vg+cv2.GaussianBlur(im.astype(np.float32),(0,0),16*K)*0.13
im=cv2.resize(im.clip(0,255).astype(np.float32),(W0,H0),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)[...,::-1]; cv2.imwrite(out,im); json.dump({k:[[round(z,4) for z in q] if isinstance(q,list) else round(q,4) for q in v_] for k,v_ in info.items()},open(out+'.json','w')); print(MODE,W0,H0,{k:len(q) for k,q in info.items()})
