"""House of Parallax | scene construction and baked motion export, Blender 4.3."""
import bpy as b, math, random, struct
from math import pi,sin,cos
from mathutils import Vector, Euler, noise
from pathlib import Path
root=Path(__file__).resolve().parent
out=root/'cache'
out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
C=b.context.scene
C.render.fps=24
C.render.resolution_x,C.render.resolution_y,C.render.resolution_percentage=1280,720,100
C.frame_end=44*24
units=[]
for name,rgb in [
 ('Basalt',(0.065,0.073,0.082)),('Oxidized bronze',(.31,.17,.09)),('Porcelain',(.52,.49,.44)),('Blue glass',(.08,.2,.32)),('Mercury',(.53,.6,.74)),('Lantern',(1,.52,.14)),('Guide',(.16,.81,1)),('Rock',(.16,.115,.085)), ('Mirror',(.76,.8,.91)),('Iris',(.12,.23,.26)),('Ocean',(.023,.091,.155)),('Corona',(.18,.36,.51))]:
    m=b.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.metallic=.75 if name not in ('Rock','Basalt') else 0.
    m.roughness=.22
    if name in ('Guide','Lantern'):
        m.use_nodes=True
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=(*rgb,1)
        bs.inputs['Emission Strength'].default_value=3
    units.append(m)
models=[]
R=random.Random(278); r=R.random
class Model:
    def __init__(self): self.v=[];self.f=[];self.m=[]
    def tri(self,a,b,c,m):self.f.append((a,b,c));self.m.append(m)
    def quad(self,a,b,c,d,m):self.tri(a,b,c,m);self.tri(a,c,d,m)
    def loft(self,x,y,sides,rings,angle=0,squash=1):
        for j,(z,rad,material) in enumerate(rings):
            for i in range(sides):
                a=2*pi*i/sides+angle
                ix=len(self.v)
                self.v.append((x+cos(a)*rad,y+sin(a)*rad*squash,z))
                if j:
                    iy=ix+1 if i<sides-1 else ix-sides+1
                    self.quad(ix-sides,iy-sides,iy,ix,material)
    def box(self,x,y,z,w,d,h,m):
        self.loft(x,y,4,[(z,w*.707,m),(z+h,w*.707,m),(z+h,.0001,m)],pi*.25,d/w)
    def add(self,name):
        mesh=b.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        mesh.update()
        o=b.data.objects.new(name,mesh)
        C.collection.objects.link(o)
        for mat in units:mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',self.m)
        models.append(self)
        return o
def antenna(G,x,y,z,w,h):
    G.loft(x,y,8,[(z,w,0),(z+.06*h,w,2),(z+.065*h,w*.82,1),
                   (z+.7*h,w*.32,0),(z+.85*h,w*.2,1),(z+h,.03*w,2),
                   (z+h+.03,w*.14,5),(z+h+.23,w*.12,5)])
def tower(G,x,y,w,h,hero):
    rings=[(-6,w*1.16,0)]
    for f,wr,m in [(.1,1,0),(.12,1,1),(.17,.7,2),(.46,.65,0),(.5,.8,1),(.54,.8,0),
                    (.55,.7,1),(.7,.54,3),(.77,.35,1),(.99,.16,0),(1,0,2)]:
        rings.append((h*f,w*wr,m))
    G.loft(x,y,8,rings,pi/8)
    if hero:
        for i in range(6):
            a=pi*i/3
            mx,my=x+cos(a)*w*.65,y+sin(a)*w*.65
            G.loft(mx,my,5,[(0,w*.3,0),(h*.48,w*.25,2),(h*.62,w*.18,1),
                          (h*.72,w*.16,0),(h*.73,w*.16,5),(h*.83,.05,2)],a)
        antenna(G,x,y,h*.88,w*.12,h*r()*.46+.1)
        for j in range(10):
            z=h*(.182+.026*j)
            G.loft(x,y,8,[(z,w*.7,0),(z+.2,w*.7,5 if r()<.3 else 1),(z+.26,w*.68,0)],pi/8)
        for j in range(8):
            t=r()*pi*2
            antenna(G,x+.76*w*cos(t),y+.76*w*sin(t),.542*h,.024*w,h*.13*r())
    else:
        G.box(x,y-w*.664,h*.51,w*.64,.1,.4,5)
G=Model()
for j in range(27):
    for i in range(-25,26):
        x=(i+r()-.5)*32;y=(j+r())*34+30
        if abs(x)<43 or (y<220 and abs(x)>190) or r()<.25:continue
        h=9+75*r()**3
        if abs(x)<100 and y>180:h*=.6
        if y>530:h*=1.3
        if y<160:h*=.73
        tower(G,x,y,5+8*r(),h,y<260)
for x,y,w,h in [(-68,166,15,104),(94,225,24,128),(-123,291,37,176),(5,567,45,157)]:
    tower(G,x,y,w,h,True)
for i in range(-1,2,2):
    for j in range(29):
        G.box(i*28,j*30,9,5,30,2,1)
        G.box(i*28,j*30,11,1,30,.22,6)
        G.box(i*28,j*30,0,3,3,9,0)
    for j in range(9):
        G.box(i*114,105+j*117,27,176,5,3,0)
        G.box(i*114,102+j*117,28,176,.1,.23,5)
city=G.add('01 / The copper estuary')
G=Model()
N=176
noise.seed_set(195)
for j in range(29):
    for i in range(N):
        x=(i-N*.5)*18;y=780+j*18
        z=max(j-3,0)*13*(.4+2.1*abs(noise.fractal(Vector((x*.003,y*.003,1.4)),.9,2.1,5)))
        ix=len(G.v)
        G.v.append((x,y,z))
        if i and j:G.quad(ix-N-1,ix-N,ix,ix-1,7)
mountains=G.add('02 / Knife ridges')
G=Model()
G.box(0,540,-12,2100,1800,12,3)
sea=G.add('03 / Tidal channel')
G=Model()
for z,scale,m in [(-.02,1,0),(.02,.96,3),(.065,.92,1),(.1,.87,4),(.12,.84,2),(.14,.81,3),(.16,.78,4)]:
    G.loft(0,0,3,[(z-.02,scale,0),(z,scale,m),(z+.019,scale*.965,1)],0)
G.loft(0,0,3,[(0,.97,0),(.93,.002,4),(.93,0,4)],0)
G.loft(0,0,3,[(-.65,.002,0),(-.025,.95,0),(-.024,.952,5),(0,.95,1)])
for i in range(1,25):
    z=i/26*.91
    w=(.93-z)/.93
    G.loft(0,0,3,[(z-.004,w*.98,0),(z,w*.98,5 if i in (3,19) else 0)])
prism=G.add('04 / Janus crystal')
G=Model()
for i in range(96):
    def v(j,d):
        a=2*pi*(i+j)/96
        return (cos(a)*d,d*d*.22,sin(a)*d)
    for n in range(1,12):
        l=len(G.v)
        ri,ro=n/12+.002,(n+1)/12
        G.v.extend([v(.02,ri),v(.98,ri),v(.98,ro),v(.02,ro)])
        G.quad(l,l+1,l+2,l+3,8)
mirror=G.add('05 / Heliostat ◇ ribs')
G=Model()
for s in [-1,1]:
    G.box(s*.51,0,.01,.81,.29,.18,0)
    G.box(s*.56,.03,.1,.29,.19,.03,1)
    for j in range(7):
        G.box(s*(.17+.11*j),-.09,.065,.042,.12,.08,2)
    G.box(s*.9,0,.02,.075,.28,.2,6)
    G.box(s*.26,0,-.09,.23,.18,.14,2)
    G.box(s*.26,0,-.105,.18,.15,.035,6)
G.loft(0,0,6,[(-.14,.02,0),(-.11,.12,6),(.2,.21,4),(.27,.03,1),(.29,0,5)])
vessel=G.add('06 / Scribe frigate')
with open(out/'mesh.bin','wb') as f:
    for g in models:
        f.write(struct.pack('<ii',len(g.v),len(g.f)))
        for v in g.v:f.write(struct.pack('<fff',*v))
        for tri,m in zip(g.f,g.m):f.write(struct.pack('<iiii',*tri,m))
for i in range(2):
    b.ops.mesh.primitive_uv_sphere_add(segments=144,ring_count=72,radius=100+i*.8,location=(0,5000,0))
    o=b.context.object
    o.name=('07 / Exosphere','08 / Proton membrane')[i]
    o.data.materials.append(units[10+i])
    for t,sz in [(25,1-i*.25),(32,1),(39,1),(42,.012),(44,.001)]:
        o.rotation_euler[2]=t*.18
        o.scale=(sz,)*3
        o.keyframe_insert('rotation_euler',frame=round(t*24)+1)
        o.keyframe_insert('scale',frame=round(t*24)+1)
def instance(parent,name,n):
    if n==0:return parent
    obj=parent.copy()
    obj.name=name+' %03d'%n
    C.collection.objects.link(obj)
    return obj
def pose(o,t,p,angles,s):
    o.location=p
    o.rotation_euler=angles
    o.scale=(s,)*3
    for k in ('rotation_euler','location','scale'):o.keyframe_insert(k,frame=1+round(t*24))
for i in range(58):
    o=instance(prism,'Janus',i)
    x,y,z=(r()-.5)*720,280+r()*450,105+r()*213
    scale=12+r()*45
    if not i:x,y,z,scale=-19,284,154,76
    for t in [5,7,10,11]:
        pose(o,t,(x,y,z-3*(t-5)),(.31*(t-5)+i,.22*(t-5)+i,.4*t+i),scale*(.01 if t in (5,11) else 1))
for t,s in [(0,0),(15,.01),(17,118),(20,118),(21,0)]:
    pose(mirror,t,(42,423,195),(-.31,-.14,t*.02),s)
for i in range(1200):
    o=instance(vessel,'Scribe',i)
    a=i*2.39996; z=2*i/1200.-1;rad=math.sqrt(1-z*z)
    for t,s in [(29,0),(33,.43),(39,.43),(40,0)]:
        ang=a+t*.09
        pose(o,t,(106*rad*sin(ang),5000+106*rad*cos(ang),106*z),(math.acos(z),0,-ang),s)
b.ops.object.camera_add()
cam=b.context.object
cam.data.lens=23
cam.data.clip_end=10000
C.camera=cam
for t,loc,pitch in [(0,(0,-92,18),.04),(5,(5,0,33),.13),(10,(-8,35,52),.25),(15,(0,66,64),.26),(20,(8,117,83),.24),(24,(0,200,104),.02),(25,(0,268,118),.12),(25.042,(0,4880,40),.03),(32,(0,4700,15),0),(39,(0,4640,35),-.06),(44,(0,4597,0),0)]:
    pose(cam,t,loc,(pi/2+pitch,0,0),1)
b.ops.object.light_add(type='SUN',location=(-450,100,450))
sun=b.context.object;sun.data.energy=5;sun.data.color=(1,.76,.49)
sun.rotation_euler=(.3,-1.28,.4)
C.world=b.data.worlds.new('Cerulean')
C.world.color=(.064,.13,.23)
for t,name in [(0,'I / String rain'),(5,'II / Crystals'),(10,'III / Chorus'),(15,'IV / Light well'),(20,'V / Twin ground'),(25,'VI / Escape'),(32,'VII / Writing'),(39,'VIII / Return')]:
    C.timeline_markers.new(name,frame=t*24+1)
C.frame_set(184)
b.ops.wm.save_as_mainfile(filepath=str(root/'Parallax.blend'),compress=True)
