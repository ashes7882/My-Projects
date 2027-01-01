# clean.py : the 29 frames of one stride, colours and edges put right, cropped alike -> w2/c%02d.png (colour on a plain ground) and w2/a%02d.png (cover)
import cv2, numpy as np, os, sys
S=(os.environ.get('WORK') or '.')+'/'; sys.path.insert(0,S); from film_tone import tone
os.makedirs(S+'w2',exist_ok=True); A0,N=16,29; out=[]
for j in range(N):
    I=cv2.imread(S+'w1/f%03d.png'%(A0+j)).astype(np.float32); m=cv2.imread(S+'m1/m%03d.png'%(A0+j),0).astype(np.float32)/255; h,w=m.shape; m=np.clip((m-.06)/.86,0,1)
    n,l,st,_=cv2.connectedComponentsWithStats((m>.25).astype(np.uint8)); m*=cv2.dilate((l==st[1:,4].argmax()+1).astype(np.uint8),np.ones((3,3)))
    bg=np.median(I[:30].reshape(-1,3),0); solid=(m>.9).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats((1-solid),connectivity=4)   # little gaps inside her (earring, charm, buckle) are her, unless the grey shows through
    for i in range(1,n):
        if st[i,4]<520 and st[i,0]>0 and st[i,1]>0 and l[0,0]!=i:
            s=l==i; grey=(np.abs(I[s]-bg).max(-1)<20).mean()
            if grey<.55 or st[i,4]<26: m[s]=1
    b,r=I[...,0],I[...,2]; lum=I.max(-1)
    top=int(h*.90); K=(m>.3)&((b-r>40)|(lum<66)|(lum>212)); L=np.array([np.where(K[top:,x])[0].max()+top if K[top:,x].any() else -1 for x in range(w)],float)   # how far down she really goes, column by column; below that it is her shadow on the floor
    G=np.array([max(L[max(0,x-4):x+5]) for x in range(w)]); G=np.array([np.median(G[max(0,x-5):x+6]) for x in range(w)]); yy=np.arange(h)[:,None]; keep=np.clip(G[None]+1.6-yy,0,1); grey=np.clip((30-np.abs(b-r))/12,0,1)*np.clip((lum-58)/14,0,1)*np.clip((205-lum)/14,0,1); near=np.clip((L[None]+1-yy),0,1); m=np.where((yy>=top)&(G[None]>0),m*np.maximum(near,keep*(1-grey)),np.where((yy>=h*.95)&(G[None]<=0),0,m)).astype(np.float32)
    m=np.where(m>.02,m,0); n,l,st,_=cv2.connectedComponentsWithStats((m>.3).astype(np.uint8)); m*=cv2.dilate((l==st[1:,4].argmax()+1).astype(np.uint8),np.ones((3,3)))
    F=(I-bg*(1-m[...,None]))/np.maximum(m[...,None],.25); F=np.where(m[...,None]>.25,F,I).clip(0,255); F=tone(F); sure=(m>.97).astype(np.uint8); E=cv2.inpaint(F.astype(np.uint8),((m<.55)&(cv2.dilate(sure,np.ones((13,13)))>0)).astype(np.uint8),3,cv2.INPAINT_TELEA).astype(np.float32); far=cv2.dilate(sure,np.ones((13,13)))==0; E[far]=(128,120,112); out.append((E,m))
ys,xs=np.where(np.max([m for _,m in out],0)>.05); x0,x1,y0,y1=81,444,16,743; print('crop',x0,y0,x1,y1,'feet',[int(np.where(m.max(1)>.5)[0].max()-y0) for _,m in out])
for j,(E,m) in enumerate(out): 'again' in sys.argv or cv2.imwrite(S+'w2/c%02d.png'%j,E[y0:y1,x0:x1].round().astype(np.uint8)); cv2.imwrite(S+'w2/a%02d.png'%j,(m[y0:y1,x0:x1]*255).round().astype(np.uint8))
T=[]; 
for j in (0,4,8,12,16,20,24,28): E,m=out[j]; T.append((E*m[...,None]+np.float32([52,38,30])*(1-m[...,None]))[y0:y1,x0:x1])
cv2.imwrite(S+'show.png',np.hstack(T).astype(np.uint8))
