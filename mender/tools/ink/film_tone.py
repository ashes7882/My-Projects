import cv2, numpy as np, os
S=(os.environ.get('WORK') or '.')+'/'; A=cv2.imread(S+'w1/f001.png'); g=lambda I: cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY)); X,Y=[],[]; h,w=A.shape[:2]; yy,xx=np.mgrid[:h,:w].astype(np.float32)
M=(np.abs(A.astype(np.float32)-np.median(A[:20],axis=(0,1))).max(-1)>16); M=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0
for k in (4,5,6,7):
    B=cv2.imread(S+'w1/f%03d.png'%k); f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(A),g(B),None); W=cv2.remap(B,xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR); a,b=cv2.medianBlur(A,5).astype(np.float32),cv2.medianBlur(W,5).astype(np.float32)
    e=lambda I: cv2.GaussianBlur(np.abs(cv2.Laplacian(I,cv2.CV_32F,ksize=3)).max(-1),(0,0),1.5); u=(e(a)<9)&(e(b)<9)&cv2.erode(M.astype(np.uint8),np.ones((5,5))).astype(bool); u[:,:]&=True; X.append(b[u]); Y.append(a[u])
X,Y=np.concatenate(X),np.concatenate(Y); q=(X//14).astype(int); key=q[:,0]*10000+q[:,1]*100+q[:,2]; P,D,N=[],[],[]
for v in np.unique(key):
    s=key==v
    if s.sum()<25: continue
    d=Y[s]-X[s]; m=np.median(d,0); ok=np.abs(d-m).max(-1)<22
    if ok.mean()>.5: P.append(X[s].mean(0)); D.append(d[ok].mean(0)); N.append(min(s.sum(),400))
P,D,N=np.array(P),np.array(D),np.array(N,float); print('colours',len(P))
G=33; ax=np.linspace(0,255,G); L=np.stack(np.meshgrid(ax,ax,ax,indexing='ij'),-1).reshape(-1,3)
chroma=lambda c: np.concatenate([c.mean(-1,keepdims=True)*1.0,(c-c.mean(-1,keepdims=True))*2.2],-1)   # hue counts more than brightness
d2=((chroma(L)[:,None]-chroma(P)[None])**2).sum(-1); wt=np.exp(-d2/2/26**2)*N**.5; base=np.average(D,0,N)*.5; T=((wt[...,None]*D[None]).sum(1)+.15*base)/(wt.sum(1)[:,None]+.15); T=(L+T).reshape(G,G,G,3); np.save(S+'lut.npy',T)
def tone(I):
    c=I.astype(np.float32)/255*(G-1); i=np.minimum(c.astype(int),G-2); t=c-i; o=0
    for a in (0,1):
        for b in (0,1):
            for e in (0,1): o=o+T[i[...,0]+a,i[...,1]+b,i[...,2]+e]*(np.where(a,t[...,0],1-t[...,0])*np.where(b,t[...,1],1-t[...,1])*np.where(e,t[...,2],1-t[...,2]))[...,None]
    return o.clip(0,255)
if __name__=='__main__': I=cv2.imread(S+'w1/f016.png'); J=cv2.imread(S+'w1/f030.png'); cv2.imwrite(S+'show.png',np.hstack([A,tone(I).astype(np.uint8),tone(J).astype(np.uint8)]))
