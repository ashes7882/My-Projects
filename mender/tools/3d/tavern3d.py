# The Early Bird, as a real room. tavern3d.py <out dir> <scale 0.2..1.1> <samples> [room|table|city|lines|all]
# One unit of the picture is a 1200th of its width (1200 x 1800). A person's place on the floor: at depth d the floor is at 313 + 9025/d from the top, and a metre is 3112/d wide.
# tools/ink/tavern_paint.py turns the result into an inked painting.
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; OUT=A[0].rstrip('/')+'/'; K=float(A[1]); SPP=int(A[2]); WHAT=A[3] if len(A)>3 else 'all'; R=random.Random(7); pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; W,H=1200,1800
yaw=math.radians(22); F=Vector((-math.sin(yaw),math.cos(yaw),0)); RT=Vector((math.cos(yaw),math.sin(yaw),0)); CAM=Vector((1.47,0,0))-F*12.95+Vector((0,0,2.9)); at=lambda X,d,z=0: CAM+F*d+RT*((X-600)*d/3112)+Vector((0,0,z-2.9)) # the place in the room that lands on X in the picture, d metres away
# ---------- paint
def mat(name,col,kind='plain',rough=0.75,metal=0,emit=0,vary=0.22,ink=0.6,scale=1.0,col2=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit; b.inputs['Base Color'].default_value=(*col,1); return m
    def nd(t,**k):
        q=n.new(t); [setattr(q,a,v) for a,v in k.items()]; return q
    geo=nd('ShaderNodeNewGeometry'); rgb=nd('ShaderNodeRGB'); rgb.outputs[0].default_value=(*col,1); hsv=nd('ShaderNodeHueSaturation'); l.new(rgb.outputs[0],hsv.inputs['Color'])
    mr=nd('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=1-vary; mr.inputs['To Max'].default_value=1+vary; l.new(geo.outputs['Random Per Island'],mr.inputs['Value']); l.new(mr.outputs[0],hsv.inputs['Value']); w=nd('ShaderNodeTexWhiteNoise',noise_dimensions='1D'); l.new(geo.outputs['Random Per Island'],w.inputs['W']); mh=nd('ShaderNodeMapRange'); mh.inputs['To Min'].default_value=0.5-0.018; mh.inputs['To Max'].default_value=0.5+0.018; l.new(w.outputs['Value'],mh.inputs['Value']); l.new(mh.outputs[0],hsv.inputs['Hue']); out=hsv.outputs[0]
    tc=nd('ShaderNodeTexCoord'); 
    def noise(coord,sx,sy,sz,detail,lo,hi,dark,src,rough_=0.6,fac=1.0):
        mp=nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sx,sy,sz); l.new(tc.outputs[coord],mp.inputs['Vector']); t=nd('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=detail; t.inputs['Roughness'].default_value=rough_; l.new(mp.outputs[0],t.inputs['Vector']); r=nd('ShaderNodeMapRange'); r.inputs['From Min'].default_value=lo; r.inputs['From Max'].default_value=hi; r.interpolation_type='SMOOTHSTEP'; l.new(t.outputs[0],r.inputs['Value']); mx=nd('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu=nd('ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=fac; l.new(r.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],mx.inputs[0]); l.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*dark,1); return mx.outputs[2]
    if kind=='wood': out=noise('UV',0.9*scale,16*scale,1,3,0.52,0.64,(0.55,0.46,0.42),out,0.6); out=noise('UV',1.6*scale,46*scale,1,2,0.60,0.655,(0.16,0.10,0.09),out,0.5,ink); out=noise('Object',1.1,1.1,1.1,2,0.45,0.75,(0.62,0.55,0.60),out)
    if kind=='stone': out=noise('Object',2.4*scale,2.4*scale,2.4*scale,4,0.46,0.70,(0.60,0.58,0.66),out); out=noise('Object',9*scale,9*scale,14*scale,3,0.62,0.68,(0.25,0.20,0.24),out,0.55,ink)
    if kind=='plaster': out=noise('Object',1.0,1.0,1.0,5,0.42,0.72,(0.66,0.56,0.56),out,0.62); out=noise('Object',6,6,3,4,0.63,0.68,(0.42,0.32,0.32),out,0.6,ink*0.8)
    if kind=='cloth': out=noise('Object',2.2,2.2,0.8,3,0.45,0.7,(0.62,0.55,0.66),out)
    l.new(out,b.inputs['Base Color']); return m
M=dict(floor=mat('floor',(0.235,0.105,0.050),'wood',0.62,vary=0.34),beam=mat('beam',(0.105,0.048,0.030),'wood',0.8,vary=0.25,scale=0.8),oak=mat('oak',(0.300,0.130,0.052),'wood',0.55,vary=0.22),panel=mat('panel',(0.155,0.066,0.034),'wood',0.6,vary=0.22),teal=mat('teal',(0.035,0.130,0.130),'wood',0.6,vary=0.16,ink=0.5),plaster=mat('plaster',(0.50,0.33,0.185),'plaster',0.95,vary=0.02),stone=mat('stone',(0.225,0.185,0.180),'stone',0.9,vary=0.34),brick=mat('brick',(0.36,0.125,0.070),'stone',0.9,vary=0.32),soot=mat('soot',(0.040,0.022,0.020),'stone',1.0),
 brass=mat('brass',(0.80,0.46,0.14),rough=0.30,metal=0.9,vary=0.08),iron=mat('iron',(0.050,0.048,0.062),rough=0.5,metal=0.6,vary=0.1),red=mat('red',(0.34,0.032,0.036),'cloth',0.95,vary=0.10),blue=mat('blue',(0.045,0.085,0.21),'cloth',0.95,vary=0.10),gold=mat('gold',(0.62,0.33,0.06),'cloth',0.9,vary=0.1),plum=mat('plum',(0.115,0.040,0.150),'cloth',0.9,vary=0.1),orange=mat('orange',(0.60,0.15,0.03),'cloth',0.9,vary=0.1),cream=mat('cream',(0.72,0.56,0.36),'cloth',0.9,vary=0.10),paper=mat('paper',(0.62,0.46,0.26),'plaster',0.95,vary=0.18),rope=mat('rope',(0.30,0.18,0.085),rough=0.95),green=mat('green',(0.055,0.125,0.045),'cloth',0.9,vary=0.35),
 glow=mat('glow',(1.0,0.60,0.18),emit=9),candle=mat('candle',(1.0,0.66,0.26),emit=26),coal=mat('coal',(1.0,0.22,0.03),emit=12),foam=mat('foam',(0.86,0.80,0.68),rough=0.9,vary=0.04))
def glass(name,col,a=0.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=0.12; b.inputs['Alpha'].default_value=a; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=0.10; return m
for k_,c in dict(g1=(0.03,0.16,0.06),g2=(0.16,0.045,0.02),g3=(0.02,0.07,0.19),g4=(0.15,0.02,0.10),g5=(0.30,0.15,0.03),g6=(0.02,0.14,0.15)).items(): M[k_]=glass(k_,c,0.86)
M['jar']=glass('jar',(0.75,0.62,0.36),0.16)
# ---------- things made of many pieces: every piece is an island, so that it gets a shade and an outline of its own
class Heap:
    def __init__(s,name,bevel=0.010,smooth=False): s.n=name; s.v=[]; s.f=[]; s.uv=[]; s.m=[]; s.mats=[]; s.b=bevel; s.sm=smooth
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def box(s,c,size,m,rot=None,jit=0.0,long=None): # centre, size
        hx,hy,hz=[q/2 for q in size]; P=[Vector((x*hx,y*hy,z*hz)) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; P=[p+Vector((R.uniform(-jit,jit),R.uniform(-jit,jit),R.uniform(-jit,jit))) for p in P]; ax=long if long is not None else max(range(3),key=lambda i:size[i]); o=len(s.v); off=(R.uniform(0,50),R.uniform(0,50)); Q=[(rot@p if rot else p)+Vector(c) for p in P]; s.v+=[tuple(q) for q in Q]
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): s.f.append([o+i for i in f]); s.uv.append([(P[i][ax]+off[0],sum(P[i][j] for j in range(3) if j!=ax)+off[1]) for i in f]); s.m.append(s.mi(m))
    def lathe(s,c,prof,m,n=20,rot=None,cap=True): # profile: (radius, height)
        o=len(s.v); off=R.uniform(0,40); k=len(prof)
        for r,z in prof:
            for i in range(n): a=2*pi*i/n; p=Vector((math.cos(a)*r,math.sin(a)*r,z)); s.v.append(tuple((rot@p if rot else p)+Vector(c)))
        for j in range(k-1):
            for i in range(n): s.f.append([o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i]); s.uv.append([(prof[j][1]+off,i/n*2),(prof[j][1]+off,(i+1)/n*2),(prof[j+1][1]+off,(i+1)/n*2),(prof[j+1][1]+off,i/n*2)]); s.m.append(s.mi(m))
        if cap:
            for q,rev in((0,True),(k-1,False)): idx=[o+q*n+i for i in range(n)]; idx=idx[::-1] if rev else idx; s.f.append(idx); s.uv.append([(s.v[i][0]*1.0+off,s.v[i][1]) for i in idx]); s.m.append(s.mi(m))
    def sheet(s,f,nu,nv,m): # a surface from a function of (u, v)
        o=len(s.v); s.v+=[tuple(f(i/nu,j/nv)) for j in range(nv+1) for i in range(nu+1)]
        for j in range(nv):
            for i in range(nu): s.f.append([o+j*(nu+1)+i,o+j*(nu+1)+i+1,o+(j+1)*(nu+1)+i+1,o+(j+1)*(nu+1)+i]); s.uv.append([(i/nu,j/nv)]*4); s.m.append(s.mi(m))
    def tube(s,pts,r,m,n=8):
        P=[Vector(p) for p in pts]; o=len(s.v)
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=t.orthogonal().normalized(); w=t.cross(u); s.v+=[tuple(p+(u*math.cos(2*pi*k/n)+w*math.sin(2*pi*k/n))*r) for k in range(n)]
        for i in range(len(P)-1):
            for k in range(n): s.f.append([o+i*n+k,o+i*n+(k+1)%n,o+(i+1)*n+(k+1)%n,o+(i+1)*n+k]); s.uv.append([(i*0.1,k/n)]*4); s.m.append(s.mi(m))
    def done(s,solid=0):
        me=bpy.data.meshes.new(s.n); me.from_pydata(s.v,[],s.f); u=me.uv_layers.new(name='UVMap'); i=0
        for q in s.uv:
            for a in q: u.data[i].uv=a; i+=1
        for m in s.mats: me.materials.append(M[m])
        me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',[s.sm]*len(s.f)); me.update(); ob=bpy.data.objects.new(s.n,me); sc.collection.objects.link(ob); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        if solid: q=ob.modifiers.new('s','SOLIDIFY'); q.thickness=solid
        if s.b: q=ob.modifiers.new('b','BEVEL'); q.width=s.b; q.segments=2; q.limit_method='ANGLE'; q.angle_limit=math.radians(40)
        return ob
rz=lambda a: Matrix.Rotation(a,3,'Z'); rx=lambda a: Matrix.Rotation(a,3,'X'); ry=lambda a: Matrix.Rotation(a,3,'Y')
def bottle(h,p,m,s=1.0,k=0): P=[[(0.036,0),(0.040,0.01),(0.040,0.15),(0.034,0.185),(0.014,0.215),(0.013,0.275),(0.017,0.278),(0.017,0.295)],[(0.050,0),(0.055,0.012),(0.056,0.09),(0.040,0.135),(0.015,0.16),(0.014,0.22),(0.019,0.223),(0.019,0.24)],[(0.030,0),(0.033,0.01),(0.033,0.20),(0.026,0.235),(0.013,0.26),(0.013,0.33),(0.016,0.333),(0.016,0.35)]][k%3]; h.lathe(p,[(r*s,z*s) for r,z in P],m,14); q=P[-1][1]*s; h.lathe((p[0],p[1],p[2]+q),[(0.012*s,0),(0.012*s,0.025*s)],'rope',8); y0,y1=P[1][1]*s+0.03*s,P[2][1]*s*0.82; h.lathe((p[0],p[1],p[2]),[(P[2][0]*s*1.02,y0),(P[2][0]*s*1.02,y1)],'paper',14,cap=False)
GL=[] # where the fireflies are
def jar(h,p,s=1.0,lit=True,hang=None):
    h.lathe(p,[(0.050*s,0),(0.062*s,0.012*s),(0.064*s,0.13*s),(0.050*s,0.155*s),(0.046*s,0.175*s)],'jar',18); h.lathe((p[0],p[1],p[2]+0.170*s),[(0.050*s,0),(0.052*s,0.028*s),(0.046*s,0.034*s)],'iron',18)
    if lit:
        for _ in range(9): a,r=R.uniform(0,2*pi),R.uniform(0,0.042)*s; h.lathe((p[0]+math.cos(a)*r,p[1]+math.sin(a)*r,p[2]+R.uniform(0.02,0.13)*s),[(0.0005,-0.0065*s),(0.0065*s,0),(0.0005,0.0065*s)],'candle',6,cap=False)
        GL.append((Vector(p)+Vector((0,0,0.08*s)),s))
    if hang: h.tube([(p[0],p[1],p[2]+0.2*s),(p[0],p[1],hang)],0.005,'rope',6)
def mug(h,p,s=1.0,a=0.0,foam=True): h.lathe(p,[(0.046*s,0),(0.048*s,0.01),(0.044*s,0.115*s)],'oak',12); [h.lathe((p[0],p[1],p[2]+z*s),[(0.0485*s,0),(0.0485*s,0.012*s)],'iron',12) for z in(0.018,0.088)]; foam and h.lathe((p[0],p[1],p[2]+0.112*s),[(0.044*s,0),(0.047*s,0.016*s),(0.028*s,0.032*s),(0.002,0.036*s)],'foam',12); c=Vector(p); d=Vector((math.cos(a),math.sin(a),0)); h.tube([c+d*0.045*s+Vector((0,0,0.092*s)),c+d*0.080*s+Vector((0,0,0.088*s)),c+d*0.086*s+Vector((0,0,0.058*s)),c+d*0.076*s+Vector((0,0,0.030*s)),c+d*0.045*s+Vector((0,0,0.026*s))],0.008*s,'oak')
def candle(h,p,s=1.0,L=None): L=L or R.uniform(0.07,0.15); h.lathe(p,[(0.050*s,0),(0.054*s,0.010),(0.030*s,0.012)],'brass',14); h.lathe(p,[(0.019*s,0.01),(0.020*s,L*s),(0.012*s,L*s+0.004)],'cream',10); h.lathe((p[0],p[1],p[2]+L*s+0.012),[(0.001,0),(0.0075*s,0.014*s),(0.005*s,0.032*s),(0.0005,0.052*s)],'candle',8,cap=False); GL.append((Vector(p)+Vector((0,0,L*s+0.05)),0.75))
def book(h,p,m,a=0,flat=False,t=0.035,L=0.2): h.box((p[0],p[1],p[2]+(t/2 if flat else L/2)),(L,0.14,t) if flat else (t,0.14,L),m,rz(a))
import importlib.util; sp=importlib.util.spec_from_file_location('t2',os.path.join(os.path.dirname(os.path.abspath(__file__)),'tavern3d_room.py')); src=open(sp.origin).read(); exec(compile(src,sp.origin,'exec'))
