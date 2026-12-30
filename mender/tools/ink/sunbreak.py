# Breaks the sun into ten pieces, the mark of the game. sunbreak.py [seed]   Prints them; js/art.js, css/day.css and tools/3d/tavern3d_room.py all use the same ten.
import math,random,json,sys
def clip(P,a,b,c): # keep a*x+b*y<=c
    out=[]
    for i in range(len(P)):
        p,q=P[i],P[(i+1)%len(P)]; f,g=a*p[0]+b*p[1]-c,a*q[0]+b*q[1]-c
        if f<=0: out.append(p)
        if f*g<0: t=f/(f-g); out.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return out
area=lambda P: abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2
def cut(R):
    S=[]
    while len(S)<10:
        r,a=44*math.sqrt(R.random()),R.uniform(0,2*math.pi); p=(r*math.cos(a),r*math.sin(a))
        if all(math.hypot(p[0]-q[0],p[1]-q[1])>15.5 for q in S): S.append(p)
    out=[]
    for i,(x,y) in enumerate(S):
        P=[(45*math.cos(2*math.pi*k/40),45*math.sin(2*math.pi*k/40)) for k in range(40)]
        for j,(u,v) in enumerate(S):
            if i!=j: P=clip(P,u-x,v-y,((u*u+v*v)-(x*x+y*y))/2)
        out.append(P)
    return out
def make(seed):
    R=random.Random(seed); Q=cut(R); out=[]
    for P in Q:
        cx,cy=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P); d=math.hypot(cx,cy) or 1; push=1.2+d*0.155+R.uniform(0,2.2); r=math.radians(R.uniform(-7,7)); k=0.955; out.append([[round(cx+((x-cx)*math.cos(r)-(y-cy)*math.sin(r))*k+cx/d*push,1),round(cy+((x-cx)*math.sin(r)+(y-cy)*math.cos(r))*k+cy/d*push,1)] for x,y in P])
    return out,[area(P) for P in Q]
if __name__=='__main__': print(json.dumps(make(int(sys.argv[1]) if len(sys.argv)>1 else 5)[0],separators=(',',':')))
