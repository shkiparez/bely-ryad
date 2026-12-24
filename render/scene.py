# Рендер графики сайта: blender -b -P scene.py -- <папка> <масштаб> <сэмплы> [имена...]
import bpy, sys, math, numpy as np
from mathutils import Vector
try: import openvdb as vdb
except ImportError: import pyopenvdb as vdb
A = sys.argv[sys.argv.index("--")+1:]; OUT, SCALE, SPP, ONLY = A[0], float(A[1]), int(A[2]), A[3:]
F = np.float32

# ---------- SDF ----------
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ln(*v): return np.sqrt(sum(x*x for x in v))
def sph(P,c,r): return ln(P[0]-c[0],P[1]-c[1],P[2]-c[2])-r
def ell(P,c,r): q=[(P[i]-c[i])/r[i] for i in range(3)]; k0=ln(*q); k1=ln(*[q[i]/r[i] for i in range(3)])+1e-6; return k0*(k0-1)/k1
def box(P,c,h,r): q=[np.abs(P[i]-c[i])-h[i]+r for i in range(3)]; return ln(*[np.maximum(x,0) for x in q])+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def cone(P,a,b,ra,rb):
    a=np.array(a,F); d=np.array(b,F)-a; t=np.clip(sum((P[i]-a[i])*d[i] for i in range(3))/float(d@d),0,1)
    return ln(*[P[i]-a[i]-d[i]*t for i in range(3)])-(ra+(rb-ra)*t)
def chain(P,pts,k=.0):
    o=None
    for (a,ra),(b,rb) in zip(pts,pts[1:]):
        c=cone(P,a,b,ra,rb); o=c if o is None else (smin(o,c,k) if k else np.minimum(o,c))
    return o
def curve(p0,p1,p2,r0,r1,n=16): return [((tuple((1-t)**2*np.array(p0)+2*t*(1-t)*np.array(p1)+t*t*np.array(p2))),r0+(r1-r0)*t) for t in np.linspace(0,1,n)]
def rot(P,ax,deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); x,y,z=P
    return {'x':(x,c*y+s*z,-s*y+c*z),'y':(c*x-s*z,y,s*x+c*z),'z':(c*x+s*y,-s*x+c*y,z)}[ax]

def mesh(fn,lo,hi,v,name,mat,smooth=6):
    n=[int((hi[i]-lo[i])/v)+1 for i in range(3)]
    P=np.meshgrid(*[lo[i]+v*np.arange(n[i],dtype=F) for i in range(3)],indexing='ij',sparse=True)
    P=[np.broadcast_to(p,n) for p in P]; d=np.clip(fn(P).astype(F),-4*v,4*v)
    g=vdb.FloatGrid(4*v); g.copyFromArray(d); g.transform=vdb.createLinearTransform(voxelSize=v)
    pts,quads=g.convertToQuads(isovalue=0.0); pts=pts+np.array(lo,F)
    m=bpy.data.meshes.new(name); m.from_pydata(pts.tolist(),[],quads[:,::-1].tolist()); m.shade_smooth(); m.update()
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); m.materials.append(mat)
    if smooth: s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    import bmesh; b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free()
    return o

def crown(P,s=1):
    x,y,z=P; w=.80+.20*ss(-.35,.75,z)
    Q=(x/w,y/w,z); d=box(Q,(0,0,.45),(.98,.82,.72),.5)
    for c,r in (((.5,.4,.98),.44),((-.5,.42,.96),.44),((.5,-.38,1.02),.46),((-.52,-.38,1.0),.46)): d=smin(d,sph(P,c,r),.2)
    g=np.exp(-(((x+.06*np.sin(y*5))/.13)**2))*.13*ss(.75,1.2,z)+np.exp(-((y/.12)**2))*.09*ss(.8,1.2,z)
    return d*.9+g
def tooth(P,L=1.0,sp=1.0):
    d=smin(crown(P),box(P,(0,0,-.30*L),(.80,.66,.62*L),.5),.4)
    k=[0,.25,.5,.75,1]; T=np.linspace(0,1,48)
    X,Z,R=[np.polyval(np.polyfit(k,v,4),T) for v in ([.36,.50,.58,.57,.47],[-.35,-.95,-1.5,-1.98,-2.36],[.52,.41,.30,.20,.10])]
    for q in (-1,1): d=smin(d,chain(P,[((q*a*(sp if t>.2 else 1),0,b*L),c) for a,b,c,t in zip(X,Z,R,T)]),.28)
    return d
def cut(P,lo=None,hi=None,a=-7,k=.07):
    s=P[2]*math.cos(math.radians(a))+P[0]*math.sin(math.radians(a)); o=None
    if lo is not None: o=lo-s
    if hi is not None: o=(s-hi) if o is None else np.maximum(o,s-hi)
    return s,o
def screw(P,top=0,L=2.2,R=.42,pitch=.2,taper=.35,depth=.085):
    x,y,z=P; t=np.clip((top-z)/L,0,1); r=ln(x,y); f=np.mod(z/pitch-np.arctan2(y,x)/(2*np.pi),1)
    th=ss(0,.35,f)*(1-ss(.5,.85,f)); on=ss(.05,.12,t)
    rad=R*(1-taper*t*t)-depth*on*(1-th); return smax((r-rad)*.75,np.maximum(z-top,top-L-z),.12)
def arch(P,shell=True):
    x,y,z=P; d=None; a,b=1.55,1.95; ang=[]; t=-math.radians(84); W=[.42,.44,.38,.34,.33,.30,.36]; W=W+W[::-1]
    # равномерно по дуге
    T=np.linspace(-1.5,1.5,2000); X=a*np.sin(T); Y=-b*np.cos(T); S=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]); W=np.array(W)*S[-1]/sum(W); c=np.cumsum(W)-W/2
    for s,w,i in zip(c,W,range(14)):
        th=np.interp(s,S,T); cx,cy=a*math.sin(th),-b*math.cos(th); tx,ty=a*math.cos(th),b*math.sin(th); l=math.hypot(tx,ty); tx/=l; ty/=l
        u=(x-cx)*tx+(y-cy)*ty; n=(x-cx)*-ty+(y-cy)*tx; e=abs(i-6.5); dep=.17 if e<3 else .27; h=.36 if e<3 else .30
        q=box((u,n,z),(0,0,0),(w*.54,dep,h),.13); d=q if d is None else smin(d,q,.05)
    if shell: d=smax(np.abs(d+.03)-.034,.0-(z+.27),.03)
    return d

# ---------- сцена ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try:
            p.compute_device_type=t; p.get_devices()
            if any(d.type==t for d in p.devices): break
        except TypeError: pass
    for d in p.devices: d.use = d.type!='CPU'
    c=s.cycles; c.device='GPU'; c.samples=SPP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=24; c.transmission_bounces=20; c.glossy_bounces=8; c.caustics_refractive=False; c.sample_clamp_indirect=6
    s.render.film_transparent=True; c.film_transparent_glass=False; s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; return s
def env(top,mid,bot,patches,strength=1,off=-90):
    W,H=1024,512; az=np.linspace(-180,180,W)[None,:]; el=np.linspace(-90,90,H)[:,None]
    f=ss(-70,0,el); g=ss(0,70,el); im=np.zeros((H,W,4),F); im[...,3]=1
    for i in range(3): im[...,i]=(bot[i]*(1-f)+mid[i]*f)*(1-g)+top[i]*g
    for a,e,w,h,col,s in patches:
        da=(az-a-off+180)%360-180; m=(ss(w+s,w,np.abs(da)) if False else (1-ss(w,w+s,np.abs(da))))*(1-ss(h,h+s,np.abs(el-e)))
        for i in range(3): im[...,i]=im[...,i]*(1-m)+col[i]*m
    img=bpy.data.images.new('env',W,H,float_buffer=True); img.colorspace_settings.name='Linear Rec.709'; img.pixels.foreach_set(im.ravel()); img.pack()
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree; t=n.nodes.new('ShaderNodeTexEnvironment'); t.image=img
    bg=next(x for x in n.nodes if x.type=='BACKGROUND'); bg.inputs[1].default_value=strength; n.links.new(t.outputs[0],bg.inputs[0])
WH=(2.6,2.8,3.0); NV=(.012,.035,.20)
OFF=0
def ice(): env((.80,.92,1.0),(.42,.66,.90),(.10,.26,.62),[(0,-5,360,7,(.60,.80,.97),25),(-60,10,14,50,NV,10),(62,-5,12,55,NV,10),(150,20,26,40,NV,14),(-150,-20,20,40,(.02,.08,.35),14),(-95,35,13,28,WH,3),(100,40,16,22,WH,3),(20,62,22,10,WH,3),(-20,-62,60,10,NV,12),(0,30,9,16,(1.8,1.95,2.1),4),(180,35,10,30,WH,4)],off=OFF)
def night(): env((.10,.17,.27),(.035,.075,.14),(.01,.02,.05),[(-100,25,14,45,(2.2,2.7,3.0),6),(100,15,10,55,(1.7,2.3,2.7),6),(0,72,50,9,(2.0,2.4,2.7),5),(180,20,18,30,(.5,.85,1.1),12),(-30,-35,14,20,(.25,.5,.75),12),(45,-20,8,40,(.4,.7,.95),8),(150,-40,20,20,(.35,.75,.95),10),(-150,-10,8,40,(.8,1.2,1.4),6)])
def studio(): env((1.0,1.08,1.2),(.48,.58,.74),(.16,.22,.36),[(-75,30,26,38,(3.2,3.3,3.4),8),(95,25,14,50,(2.0,2.3,2.8),6),(0,75,60,10,(2.2,2.3,2.5),6),(35,0,10,60,(.02,.03,.07),10),(-25,-10,7,60,(.03,.04,.09),8),(150,10,20,50,(.04,.06,.14),14)],off=90)
def P_(**k):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    for a,v in k.items():
        b.inputs[{'col':'Base Color','metal':'Metallic','rough':'Roughness','tr':'Transmission Weight','ior':'IOR','sss':'Subsurface Weight','coat':'Coat Weight','sheen':'Sheen Weight','sssr':'Subsurface Scale'}[a]].default_value=(*v,1) if a=='col' else v
    return m
def glass(col=(.95,.98,1),dens=.0,vol=(.3,.6,1),ior=1.42):
    m=P_(col=col,rough=0,tr=1,ior=ior)
    if dens:
        n=m.node_tree; a=n.nodes.new('ShaderNodeVolumeAbsorption'); a.inputs[0].default_value=(*vol,1); a.inputs[1].default_value=dens
        n.links.new(a.outputs[0],next(x for x in n.nodes if x.type=='OUTPUT_MATERIAL').inputs['Volume'])
    return m
METAL=lambda r=.16:P_(col=(.72,.75,.80),metal=1,rough=r)
CERAM=lambda:P_(col=(.93,.90,.84),rough=.18,coat=.6,sss=.25,sssr=.15)
def cam(s,loc,at,lens,w,h):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; s.camera=o
    s.render.resolution_x=int(w*SCALE); s.render.resolution_y=int(h*SCALE); s.render.resolution_percentage=100
def light(loc,at,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
def turn(o,x=0,y=0,z=0): o.rotation_euler=[math.radians(a) for a in (x,y,z)]; return o
def shot(s,name): s.render.filepath=f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True); print("DONE",name,flush=True)
def want(n): return not ONLY or n in ONLY
def cyl(a,b,r,mat,bev=.03,r2=None):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2); o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(mat); o.data.shade_smooth()
    m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=4; m.limit_method='ANGLE'; m.harden_normals=True; return o
def cube(c,h,mat,bev=.1,r=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=2,location=c); o=bpy.context.object; o.scale=h; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); turn(o,*r); o.data.materials.append(mat); o.data.shade_smooth(); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=6; m.harden_normals=True; return o
import os
TURN=float(os.environ.get('TURN','0'))  # TURN=360 FR=36: полный оборот для экрана загрузки
LO,HI=(-1.35,-1.2,-2.55),(1.35,1.2,1.7); V=.014 if TURN else .014/max(.6,min(SCALE,1))

# герой: три части, вид спереди, с поворотами
def tooth2(P):
    x,y,z=P; y=y*(1+.34*x*x+.30*np.clip(z-.5,-1.1,2)**2); P=(x,y,z); d=smin(crown((x*.96,y,z*1.04))+.07*np.exp(-(x/.17)**2)*ss(.15,1.,z),box(P,(0,0,-.42),(.90,.70,.62),.5),.45)
    k=[0,.25,.5,.75,1]; T=np.linspace(0,1,48)
    X,Z,R=[np.polyval(np.polyfit(k,v,4),T) for v in ([.40,.52,.58,.56,.50],[-.45,-.95,-1.42,-1.84,-2.20],[.56,.49,.39,.27,.14])]
    for q in (-1,1): d=smin(d,chain(P,[((q*a,0,b),c) for a,b,c in zip(X,Z,R)]),.22)
    return d*.86+.020*np.sin(x*4.3+1.1*np.sin(z*3.1))*np.sin(z*4.7+y*2.3+.6)
def part(i):
    def f(P):
        d=tooth2(P)
        if i==0: s,c=cut(P,lo=.16,a=0)
        if i==1: s,c=cut(P,lo=-.56,hi=.10,a=0); d=d+.13*np.exp(-((s+.23)/.2)**2)
        if i==2: s,c=cut(P,hi=-.62,a=0)
        return smax(d,c,.09)
    return f
def ice2(): env((.86,.95,1.0),(.50,.73,.95),(.12,.30,.70),[
    (0,0,360,9,(.66,.85,1.0),22),(-27,5,5,60,NV,7),(29,-4,4,60,NV,7),(-46,0,5,34,WH,4),(48,8,4,30,WH,4),(-72,8,9,44,(.9,1.1,1.25),6),(76,5,12,50,(.85,1.05,1.2),7),
    (-112,0,14,70,(.015,.05,.28),12),(116,0,12,70,(.015,.05,.28),12),(158,32,13,16,(15,16,17),1.5),(-162,26,5,24,(11,12,13),1.5),(180,-28,40,8,NV,10),
    (6,34,13,9,(1.7,1.9,2.1),4),(-12,-34,20,7,(1.3,1.5,1.7),5),(0,-66,180,12,NV,10)],off=-90)
import os
NF=int(os.environ.get('FR','1'))
for i,n in enumerate(('hero-crown','hero-mid','hero-root')):
    if want(n):
        s=reset(); ice2(); s.render.use_persistent_data=True
        o=mesh(part(i),LO,HI,V,'t',glass((.93,.97,1),.42,(.28,.55,1),1.36),10); cam(s,(0,-12,.1),(0,0,-.42),95,840,1160)
        for f in range(NF):
            turn(o,3,0,TURN*f/NF if TURN else 0 if NF==1 else -24+48*f/(NF-1)); shot(s,n if NF==1 else f'{n}-{f:02d}')
# карточки
if want('molar'):
    s=reset(); night(); turn(mesh(lambda P:tooth(P,.85,1.1),LO,HI,V,'t',glass(ior=1.4)),8,0,30); cam(s,(0,-10,3),(0,0,-.2),85,900,1100); shot(s,'molar')
if want('milk'):
    s=reset(); night(); turn(mesh(lambda P:tooth(P,.5,1.15),LO,HI,V,'t',glass((.95,.98,1),.25,(.5,.8,1),1.38)),6,-8,-18); cam(s,(0,-10,1.6),(0,0,.25),95,900,1100); shot(s,'milk')
if want('restore'):
    s=reset(); night(); R=lambda P:P[2]-.22+.16*np.cos(P[0]*3.2)
    a=mesh(lambda P:smax(tooth(P),.02-R(P),.05),LO,HI,V,'a',glass((.55,.72,1),1.5,(.05,.22,.95),1.45)); b=mesh(lambda P:smax(tooth(P),R(P)+.02,.05),LO,HI,V,'b',glass(ior=1.4))
    for o in (a,b): turn(o,4,0,14)
    cam(s,(0,-11,1.5),(0,0,-.35),85,900,1100); shot(s,'restore')
if want('implant'):
    s=reset(); night(); a=mesh(crown,LO,HI,V,'a',glass(ior=1.4)); b=mesh(lambda P:screw(P,-.42,2.5,.5),(-.7,-.7,-3.1),(.7,.7,-.3),.010,'b',P_(col=(.75,.85,.93),metal=.85,rough=.12),2)
    for o in (a,b): turn(o,8,14,24)
    cam(s,(0,-12,2.2),(0,0,-.75),85,900,1100); shot(s,'implant')
if want('brush'):
    s=reset(); night()
    def br(P):
        h=chain(P,[((0,0,-2.6),.30),((0,.03,-1.9),.36),((0,.05,-1.1),.30),((0,0,-.2),.15),((0,0,.5),.14)],.3); return smin(h,box(P,(0,0,1.25),(.36,.15,.82),.14),.25)
    def tu(P):
        d=None
        for i in range(4):
            for j in range(9):
                x=-.255+i*.17; z=.58+j*.168; c=cone(P,(x,-.1,z),(x*1.12,-.78-.05*(j%2),z+.01*(j-4)),.062,.070); d=c if d is None else np.minimum(d,c)
        return d
    g=glass(ior=1.42); a=mesh(br,(-.6,-.5,-3),(.6,.5,2.2),.014,'a',g); b=mesh(tu,(-.5,-1,.4),(.5,.1,2.2),.011,'b',g,1)
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e)
    for o in (a,b): o.parent=e
    e.rotation_mode='ZYX'; e.rotation_euler=(math.radians(10),math.radians(36),math.radians(-62)); cam(s,(0,-13,1.2),(-.05,0,-.35),82,900,1100); shot(s,'brush')
def al(E,w,h,lens,ior,x):
    s=reset(); E(); turn(mesh(arch,(-2.1,-2.4,-.5),(2.1,.5,.6),.0105,'a',glass(ior=ior),3),x,0,0); cam(s,(0,-12,0),(0,-.5,.8),lens,w,h); return s
if want('aligner'): s=al(night,1100,1000,85,1.32,-58); shot(s,'aligner')
# технологии
if want('t-implant'):
    s=reset(); studio(); M=METAL(.2)
    a=mesh(crown,LO,HI,V,'a',CERAM()); a.location=(0,0,1.75)
    prof=[(-.1,.30),(.12,.36),(.42,.52),(.55,.52),(.62,.42),(1.25,.30),(1.3,.26)]
    def ab(P): r=ln(P[0],P[1]); R=np.interp(P[2],[p[0] for p in prof],[p[1] for p in prof]); return smax((r-R)*.75,np.maximum(-.1-P[2],P[2]-1.3),.05)
    b=mesh(ab,(-.7,-.7,-.3),(.7,.7,1.5),.010,'b',METAL(.12),2); b.location=(0,0,-.3)
    c=mesh(lambda P:screw(P,0,2.4,.5,.23,.3,.1),(-.7,-.7,-2.6),(.7,.7,.2),.009,'c',M,2); c.location=(0,0,-.75)
    for o in (a,b,c): turn(o,6,0,20)
    cam(s,(0,-15,.8),(0,0,.1),72,900,1200); shot(s,'t-implant')
if want('t-ultra'):
    s=reset(); studio(); M=METAL(.1); blue=P_(col=(.01,.12,.62),metal=.7,rough=.16,coat=1)
    pts=curve((1.2,0,1.0),(-.2,0,.55),(-.55,0,.35),.20,.13,14)+curve((-.55,0,.35),(-1.25,0,-.05),(-1.15,0,-1.0),.13,.028,16)[1:]
    mesh(lambda P:chain(P,pts),(-1.7,-.4,-1.3),(1.5,.4,1.5),.010,'t',M,4)
    D=Vector((1,0,.32)).normalized(); p=Vector((1.1,0,.97)); C=lambda a,b,r,m,r2=None,bev=.04:cyl(p+D*a,p+D*b,r,m,bev,r2)
    C(-.15,.25,.24,M,.36); C(.25,.40,.42,M); C(.40,1.35,.44,blue,.50); C(1.35,1.45,.52,M); C(1.45,5,.50,P_(col=(.85,.89,.95),rough=.22,coat=.5),.56)
    rg=np.random.default_rng(4); W=glass(ior=1.33)
    for k in range(110):
        t=rg.random()**.7; a=rg.normal(0,.30); L=1.9*t; q=(-1.15-L*math.sin(.35+a),rg.normal(0,.25)*t,-1.0-L*math.cos(.35+a)*.8+.1)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=float(.012+.05*rg.random()**3),location=q); o=bpy.context.object; o.data.shade_smooth(); o.data.materials.append(W)
    cam(s,(0,-13,.6),(.1,0,-.25),85,900,1200); shot(s,'t-ultra')
if want('t-micro'):
    s=reset(); studio(); w=P_(col=(.86,.89,.94),rough=.25,coat=.5); k=P_(col=(.012,.014,.022),rough=.32,coat=.3); M=METAL(.2); g=P_(col=(.02,.05,.22),rough=.02,coat=1)
    cube((0,0,0),(.62,.60,.72),w,.2); cube((0,-.1,.78),(.55,.52,.18),w,.14); cube((0,-.61,.05),(.36,.03,.34),k,.03)
    cyl((0,0,-.7),(0,0,-.95),.52,M); cyl((0,0,-.93),(0,0,-1.42),.56,k,.06); cyl((0,0,-1.40),(0,0,-1.48),.44,g)
    for x in (-.34,.34):
        d=Vector((x*.25,-.78,.62)).normalized(); a=Vector((x,-.35,.85))
        cyl(a,a+d*.55,.25,w,.05); cyl(a+d*.52,a+d*.62,.27,M); cyl(a+d*.6,a+d*1.15,.24,k,.05); cyl(a+d*1.12,a+d*1.38,.31,k,.08); cyl(a+d*1.365,a+d*1.39,.2,g,.01)
    for x in (-1,1): cyl((x*.6,0,-.15),(x*.72,0,-.15),.3,M); cyl((x*.7,0,-.15),(x*.98,0,-.15),.36,k,.07); cyl((x*.35,-.2,-.6),(x*1.0,-.75,-1.15),.09,M); cyl((x*.8,-.58,-.98),(x*1.25,-.97,-1.36),.15,k,.06)
    cyl((0,.5,.35),(0,1.2,.35),.3,M); cyl((0,1.2,-.1),(0,1.2,.95),.40,w,.1); cyl((0,1.2,.95),(0,1.2,1.05),.36,M); cube((1.5,1.2,1.35),(1.9,.3,.28),w,.2,(0,-8,0)); cyl((3.1,1.2,.6),(3.1,1.2,2.6),.42,w,.1)
    cam(s,(-5.5,-11,4.0),(.25,0,.0),80,900,1200); shot(s,'t-micro')
if want('about'):
    s=reset(); studio(); M=METAL(.08)
    ts=[mesh(lambda P:tooth(P,.8),LO,HI,V,'a',CERAM())]; turn(ts[0],10,0,28); ts[0].location=(-.9,.2,-.1)
    q=glass((.93,.97,1),.32,(.35,.62,1),1.38); b=mesh(lambda P:tooth(P,.8),LO,HI,V,'b',q); turn(b,8,-10,-20); b.location=(1.55,.9,.15)
    n=Vector((-.2,-.72,.75)).normalized(); c=Vector((.85,-1.5,-.95)); cyl(c-n*.07,c+n*.05,.66,M,.05); cyl(c+n*.05,c+n*.056,.58,P_(col=(.95,.97,1),metal=1,rough=.0),.002)
    h=Vector((.75,-.1,-.75)).normalized(); cyl(c+h*.6,c+h*1.4,.065,M,.01); cyl(c+h*1.35,c+h*4.5,.13,M,.04)
    cam(s,(0,-14,1.8),(.3,0,-.35),80,1300,1200); shot(s,'about')
# врачи: условные фигуры вместо фото
def bust(P,cutn,wd=1.0):
    x,y,z=P; h=smin(ell(P,(0,0,1.35),(.56,.62,.70)),ell(P,(0,-.10,1.0),(.42,.46,.46)),.22)
    h=smin(h,ell(P,(0,-.60,1.22),(.085,.13,.17)),.13); h=smin(h,ell(P,(.56,.05,1.22),(.07,.13,.18)),.06); h=smin(h,ell(P,(-.56,.05,1.22),(.07,.13,.18)),.06)
    return smin(h,cone(P,(0,.08,.85),(0,.14,.0),.30,.36),.2)
def scrub(P,wd):
    P=(P[0],P[1],P[2]-.22)
    b=box(P,(0,.1,-1.35),(1.12*wd,.46,1.25),.42); 
    for s in (-1,1): b=smin(b,cone(P,(s*.85*wd,.1,-.62),(s*1.18*wd,.0,-2.4),.44,.36),.22)
    b=smin(b,cone(P,(-.55*wd,.12,-.32),(.55*wd,.12,-.32),.32,.32),.3)
    v=np.maximum(np.abs(P[0])*.86+(-.62-P[2])*.52,P[1]-.12); v=smax(v,-(P[2]+.72),.05); return smax(smax(b,-(ln(P[0],P[1]-.1,(P[2]-.1)*1.0)-.47),.05),-v,.04)
def hair(P,k):
    x,y,z=P; cap=ell(P,(0,.07,1.46),(.655,.70,.70)); fr=smax(cap,-(ell(P,(0,-.75,1.12),(.52,.62,.62))),.12)
    if k=='short': return smax(fr,.0-(z-1.16-.25*ss(.2,-.4,y)),.1)
    if k=='bun': return smin(smax(fr,-(z-1.0),.12),sph(P,(0,.42,2.18),.33),.1)
    if k=='bob': d=smin(cap,box(P,(0,.22,1.05),(.72,.50,.62),.36),.2); return smax(d,-ell(P,(0,-.72,1.05),(.47,.75,.78)),.12)
    if k=='long': d=smin(cap,box(P,(0,.32,.55),(.76,.42,1.2),.36),.2); return smax(d,-ell(P,(0,-.72,1.0),(.46,.75,.80)),.12)
DOC=[('short',1.12,(.045,.12,.27),(.03,.05,.10)),('bun',.92,(.30,.52,.72),(.06,.09,.16)),('bob',.92,(.62,.74,.86),(.18,.30,.44)),('long',.92,(.10,.25,.45),(.025,.04,.085))]
def person(i,x=0,y=0,z=0,r=0,tl=0):
    k,wd,c,hc=DOC[i]; L,H=(-1.8,-1.2,-2.7),(1.8,1.2,2.7); v=.018
    o=[mesh(lambda P:bust(P,k),L,H,v,'h',P_(col=(.55,.66,.80),rough=.5)),mesh(lambda P:scrub(P,wd),L,H,v,'s',P_(col=c,rough=.75,sheen=.4)),mesh(lambda P:hair(P,k),L,H,v,'r',P_(col=hc,rough=.4))]
    e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
    for q in o: q.parent=e
    e.location=(x,y,z); turn(e,0,tl,r)
def soft(): env((.42,.52,.62),(.24,.33,.44),(.08,.13,.22),[]); light((-5,-6,6),(0,0,.5),4,430,(1,.98,.96)); light((6,-1,3),(0,0,.5),3,260,(.65,.85,1)); light((0,6,5),(0,0,1),3,240,(.8,.92,1))
for i in range(4):
    if want(f'doc{i+1}'): s=reset(); soft(); person(i,r=[14,-14,12,-12][i]); cam(s,(0,-12,1.0),(0,0,.42),88,900,1050); shot(s,f'doc{i+1}')
if want('team'):
    s=reset(); soft()
    for i,x,y,z,r,t in ((0,-1.05,.6,.35,8,2),(1,-3.0,0,-.05,20,-3),(2,.95,-.4,-.35,-8,3),(3,2.95,.3,.05,-20,2)): person(i,x,y,z,r,t)
    cam(s,(0,-16,1.0),(0,0,.55),62,2000,1000); shot(s,'team')
