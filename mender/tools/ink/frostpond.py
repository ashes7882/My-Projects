# The same pond in a storm, one minute after Neve has skated across it: clouds over the moon, snow on every branch, the water frozen hard, and one crack where the lightning came down. frostpond.py pond-ink.png out.png
import sys, math, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, label
im=np.asarray(Image.open(sys.argv[1]).convert('RGB'),np.float32).copy(); H,W=im.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32); u,v=X/W,Y/H; U=W/1200; rs=np.random.default_rng(12); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); INK=np.array((9,11,30),np.float32)
def noise(sx,sy,seed): r=np.random.default_rng(seed).normal(size=(H//8+2,W//8+2)).astype(np.float32); r=G(r,(sy*H/8,sx*W/8)); r=(r-r.min())/(r.max()-r.min()); return cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)
def line(P,w,col,a=1.0):
    global im; P=np.asarray(P,float); m=np.zeros((H,W),np.uint8); n=len(P)
    for i in range(n-1): t=i/max(1,n-1); cv2.line(m,tuple(np.round(P[i]*8).astype(int)),tuple(np.round(P[i+1]*8).astype(int)),255,max(1,int(round(w*(1-0.7*t)))),cv2.LINE_AA,3)
    m=(m.astype(np.float32)/255*a)[...,None]; im=im*(1-m)+np.array(col,np.float32)*m
lum0=im@np.array((0.3,0.59,0.11),np.float32); hsv=cv2.cvtColor(im.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2HSV); rust=(((hsv[...,0]<16)|(hsv[...,0]>170))&(hsv[...,1]>90)&(hsv[...,2]>60))
top=0.440+0.008*np.sin(u*9+1)+0.004*np.sin(u*27); bot=0.630+0.012*np.sin(u*7+2)+0.006*np.sin(u*21+1); side=np.clip(1-np.abs((u-0.5)/0.56)**5,0,1); t_=0.535+(top-0.535)*side**0.6; b_=0.535+(bot-0.535)*side**0.6
trunk=np.zeros((H,W),np.float32) # the two great trees stand in front of everything
for P in ([(0,0),(0.10,0),(0.098,0.22),(0.070,0.42),(0.075,0.60),(0.10,0.74),(0.02,0.80),(0,0.80)],[(1,0),(0.935,0),(0.945,0.26),(0.928,0.45),(0.925,0.62),(0.90,0.72),(0.93,0.80),(1,0.80)]): q=np.zeros((H,W),np.uint8); cv2.fillPoly(q,[np.round(np.array(P)*(W,H)).astype(np.int32)],1); trunk=np.maximum(trunk,q.astype(np.float32))
trunk=G(trunk,3*U)
# clouds: heaped rounds with an inked lip and a lit crown, sliding in from both sides over the moon
sky=sm(0.34,0.30,v)*(1-trunk); tree_=np.clip((74-lum0)/22,0,1)*(1-(np.hypot(u-0.565,(v-0.165)*H/W)<0.09))
def cloud(x,y,w,h,col,rim,seed):
    global im; r=np.random.default_rng(seed); q=np.zeros((H,W),np.uint8); n=11
    for k in range(n): t=k/(n-1)*2-1; rr=h*(0.42+0.62*(1-abs(t)**1.7))*r.uniform(0.78,1.22); cv2.ellipse(q,(int((x+t*w)*W),int((y-0.18*rr)*H)),(int(w/n*2.3*W*r.uniform(0.85,1.25)),int(rr*H)),0,0,360,1,-1)
    q[int((y+h*0.26)*H):]=0; m=G(q.astype(np.float32),0.9*U); ins=G(cv2.erode(q,np.ones((3,3),np.uint8),iterations=int(4*U)).astype(np.float32),0.8*U); low=np.roll(ins,int(9*U),0)*ins; al=(sky*(1-tree_))[...,None]
    for mm,c in((m,INK+(6,6,18)),(ins,np.array(rim,np.float32)),(low,np.array(col,np.float32))): a=mm[...,None]*al; im=im*(1-a)+np.asarray(c,np.float32)*a
for c in((0.36,0.075,0.30,0.060,(44,50,98),(92,104,172),1),(0.78,0.070,0.26,0.056,(40,46,92),(88,100,168),2),(0.30,0.150,0.24,0.046,(54,62,116),(112,126,196),3),(0.68,0.205,0.20,0.036,(62,72,130),(150,164,226),4),(0.42,0.235,0.17,0.026,(72,84,146),(140,154,218),5)): cloud(*c)
im=im*(1-0.10*sm(0.5,0,v)[...,None])
# ice
wet=np.clip((v-t_)*H/2+0.5,0,1)*np.clip((b_-v)*H/2+0.5,0,1)*(1-trunk); far=np.clip((v-0.44)/0.19,0,1); base=np.array((178,206,240),np.float32)*(1-far[...,None])+np.array((116,156,214),np.float32)*far[...,None]; cloudy=noise(0.10,0.012,9); base=base+(cloudy[...,None]-0.5)*np.array((46,42,30),np.float32); a=(wet*0.66)[...,None]; im=im*(1-a)+base*a
streak=noise(0.16,0.0022,11); s_=(np.clip((streak-0.60)*7,0,1)*wet*0.5)[...,None]; im=im*(1-s_)+np.array((226,240,255),np.float32)*s_
def ell(cx,cy,rx,ry,a0,a1,n=60): t=np.linspace(a0,a1,n); return np.c_[(cx+np.cos(t)*rx)*W,(cy+np.sin(t)*ry)*H]
for k in range(3): # her skate marks: a figure of eight, gone over more than once
    j=k*0.004; t=np.linspace(0,2*math.pi,160); P=np.c_[(0.47+j+0.27*np.sin(t))*W,(0.525+j*0.5+0.040*np.sin(2*t))*H]; line(P,5*U,(92,132,196),0.55); line(P-(0,1.8*U),2.6*U,(246,251,255),0.95)
cx,cy=0.545*W,0.540*H; rays=[] # where the lightning came down
for i in range(13):
    an=i/13*2*math.pi+rs.normal()*0.12; l=rs.uniform(0.09,0.27)*W; P=[(cx,cy)]; p=np.array((cx,cy))
    for s in range(7): an2=an+rs.normal()*0.42; p=p+np.array((math.cos(an2)*l/7,math.sin(an2)*l/7*0.27)); P.append(tuple(p))
    rays.append(P); line(P,7*U,(38,66,126),0.9); line(np.array(P)+(0,2.2*U),2.4*U,(240,249,255),0.95)
for r in(0.24,0.50,0.78): line([tuple(np.array(P[min(6,int(r*7))])) for P in rays]+[rays[0][min(6,int(r*7))]],4*U,(56,88,150),0.8)
g=np.exp(-((X-cx)/(0.10*W))**2-((Y-cy)/(0.022*H))**2); im=im+g[...,None]*np.array((70,64,30),np.float32); hole=[(cx+math.cos(q)*W*0.018*(1+0.3*rs.normal()),cy+math.sin(q)*W*0.006*(1+0.3*rs.normal())) for q in np.linspace(0,2*math.pi,11)[:-1]]; cv2.fillPoly(im,[np.round(np.array(hole)).astype(np.int32)],(255,240,170))
# snow: one clean field, cel-shaded in two blues, with whatever is inked on the ground poking through; then a cap on everything that faces up
gr=np.maximum(np.clip((v-b_-0.004)*H/(3*U),0,1)*(v>b_),((v<t_)&(v>0.36)).astype(np.float32)*sm(0.372,0.392,v)*np.clip((t_-0.003-v)*H/(3*U),0,1))*(1-np.clip(trunk*1.0,0,1)*(v<0.80)); n=noise(0.10,0.020,21)*0.7+noise(0.035,0.010,22)*0.3; near=sm(0.63,1.0,v); det=lum0-G(lum0,11*U); inked=np.clip((-det-5)/14,0,1); lit_=np.clip((det-9)/18,0,1)
two=np.clip((n-0.50)*60,0,1); two=G(two,0.8*U)[...,None]; c=np.array((214,228,252),np.float32)*two+np.array((164,184,232),np.float32)*(1-two); c=c*(1-0.30*near[...,None]**1.4); c=c*(1-inked[...,None])+np.array((34,42,92),np.float32)*inked[...,None]; c=c*(1-0.75*lit_[...,None])+(im*1.05+np.array((16,20,34),np.float32))*0.75*lit_[...,None]; a=gr[...,None]; im=im*(1-a)+c*a
dark=(lum0<66)&(v<0.42)|((lum0<58)&(v>=0.42)&(v<0.86)&((u<0.26)|(u>0.74))&(wet<0.1)); dark=G(dark.astype(np.float32),1.0)>0.55; l,_n=label(dark); sz=np.bincount(l.ravel()); sz[0]=0; dark=np.isin(l,np.flatnonzero(sz>400*U*U)); k=int(5*U); up=dark&~np.roll(dark,k,0); up=G(up.astype(np.float32),1.1*U); cap=np.clip(up*1.9-0.42,0,1)*np.clip(noise(0.02,0.02,31)*2.6-0.62,0,1)*sm(0.0,0.02,v); cap=np.where(rust,cap*0.3,cap); im=im*(1-0.93*cap[...,None])+np.array((214,228,252),np.float32)*0.93*cap[...,None]
im=np.where(rust[...,None],im*np.array((0.72,0.70,0.95),np.float32)+np.array((14,16,30),np.float32),im); vg=1-0.26*np.clip(np.hypot((u-0.5)/0.72,(v-0.52)/0.72)-0.55,0,1); im=im*vg[...,None]; im=im*np.array((0.70,0.74,0.86),np.float32)*(1-0.16*sm(0.62,1.0,v)[...,None]); im=(im-84)*1.08+80; Image.fromarray(im.clip(0,255).astype(np.uint8)).save(sys.argv[2]); print(W,H,'crack at',round(cx/W,3),round(cy/H,3))
