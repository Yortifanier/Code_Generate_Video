"""The survey skiff. Python indexed mesh construction and a two-pass cel renderer.
Ship axes are X toward the bow, Y toward the near wing, Z toward the aerial.
"""
from functools import lru_cache
from math import sin, cos, pi, radians, sqrt
import numpy as np
import skia
import moderngl as mg
from context import gl
from craft import _exhaust, glow

NIGHT=0x16233c
DEEP=0x0c172c
STEEL=0x526c80
SILVER=0xabc4c9
WHITE=0xffedc7
IVORY=0xffdaa0
BRASS=0xe8a24d
OCHRE=0xff9c29
TANGERINE=0xff6c1f
EMBER=0xcb4225
AQUA=0x80ffff
LAMP=0xfff9a2
RED=0xff3723
TEAL=0x234c66

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)

@lru_cache(None)
def circle(n):
    a=np.arange(n)*(2*pi/n)
    return np.cos(a)[None,:,None],np.sin(a)[None,:,None]

def rgb(k):return [(k>>i&255)/255. for i in (16,8,0)]

class Mesh:
    def __init__(self):
        self.data=[]
        self.indices=[]
        self.n=0

    def add(self,positions,normals,k,faces,material=0):
        xyz=np.asarray(positions).reshape(-1,3)
        a=np.empty((len(xyz),10),np.float32)
        a[:,:3]=xyz
        a[:,3:6]=np.asarray(normals).reshape(-1,3)
        a[:,6:9]=rgb(k)
        a[:,9]=material
        self.data.append(a)
        self.indices.append(np.asarray(faces,np.int32).reshape(-1)+self.n)
        self.n+=len(xyz)

    def loft(self,p,k,material=0):
        # Join adjacent cross sections, preserving their curvature at the seam.
        h,n=p.shape[:2]
        slope=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
        slope[0]=p[1]-p[0]; slope[-1]=p[-1]-p[-2]
        normal=unit(np.cross(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1),slope))
        f=np.arange(n*(h-1)).reshape(h-1,n)
        g=np.roll(f,-1,axis=1)
        faces=np.stack((f,g,f+n,f+n,g,g+n),axis=-1)
        self.add(p,normal,k,faces,material)

    def lathe(self,rows,k,n=32,material=0):
        # X, Y, Z and both semiaxes.
        a=np.asarray(rows,dtype=float)
        u,v=circle(n)
        p=a[:,None,:3]+np.zeros((len(a),n,3))
        p[:,:,1]+=a[:,3:4]*u[...,0]
        p[:,:,2]+=a[:,4:5]*v[...,0]
        self.loft(p,k,material)

    def ball(self,x,y,z,rx,ry,rz,k,n=16,m=10,material=0):
        a=np.linspace(-pi/2+.0001,pi/2-.0001,m+1)
        self.lathe(np.stack((x+rx*np.sin(a),np.full_like(a,y),np.full_like(a,z),
                             ry*np.cos(a),rz*np.cos(a)),axis=1),k,n,material)

    def lathe_axis(self,origin,axis,rows,k,n,material=0):
        a=unit(np.asarray(axis,dtype=float))
        u=unit(np.cross(a,(0.,0.,1.) if abs(a[2])<.97 else (0.,-1.,0.)))
        v=np.cross(a,u)
        co,si=circle(n)
        d=np.asarray(rows)
        p=origin+d[:,None,0:1]*a+(co*u+si*v)*d[:,None,1:2]
        self.loft(p,k,material)

    def tube(self,a,b,r,k,n=10,end=None,material=0):
        v=np.subtract(b,a)
        h=np.linalg.norm(v)
        if not h:return
        end=end or r
        self.lathe_axis(a,v,[(0,r),(h,end)],k,n,material)

    def disk(self,a,b,r,k,n=18,material=0):
        v=np.subtract(b,a)
        h=np.linalg.norm(v)
        self.lathe_axis(a,v,[(0,r*.01),(0,r*.92),(.13*h,r),(.87*h,r),(h,r*.92),(h,r*.01)],k,n,material)

    def hoop(self,o,axis,r,w,k,n=40,m=8,material=0):
        a=np.arange(m+1)*2*pi/m
        self.lathe_axis(o,axis,list(zip(w*np.sin(a),r+w*np.cos(a))),k,n,material)

    def bolt(self,o,axis,r=5):
        # Each individual screw has a washer, hexagonal head and narrow slot.
        axis=np.asarray(axis,dtype=float)
        o=np.asarray(o)
        self.disk(o-axis*2,o+axis*2,r*1.24,DEEP,8)
        self.disk(o+axis*2,o+axis*6,r,SILVER,6)
        d=(0,1,0) if abs(axis[0])>.85 else (1,0,0)
        e=unit(np.cross(axis,d))*r*.68
        self.tube(o+axis*6-e,o+axis*6+e,r*.16,NIGHT,4)

    def plate(self,edges,y,h,k):
        # Extruded convex plates in the XZ plane.
        p=np.array([[x,y-h,z] for x,z in edges])
        q=p+[0,2*h,0]
        idx=[[0,i,i+1] for i in range(1,len(p)-1)]
        for points,sign in [(p,-1),(q,1)]:
            self.add(points,[(0,sign,0)]*len(p),k,idx)
        for i in range(len(p)):
            j=(i+1)%len(p)
            norm=unit(np.cross(q[i]-p[i],p[j]-p[i]))
            self.add((p[i],q[i],q[j],p[j]),[norm]*4,k,[(0,1,2),(0,2,3)])

    def buffers(self):
        return np.concatenate(self.data).tobytes(),np.concatenate(self.indices).tobytes()

def build():
    m=Mesh()
    # Hull, with overlapping separately painted pressure sections.
    m.lathe([(-313,0,5,78,79),(-262,0,9,122,117),(-190,0,3,168,158),
             (-109,0,-3,202,185),(-10,0,-8,224,191),(34,0,-18,227,137),(65,0,-34,226,86),
             (122,0,-79,221,65),(244,0,-83,193,68),
             (337,0,-81,157,83),(396,0,-63,141,99),(456,0,-52,93,72),(475,0,-50,40,48),
             (481,0,-49,1,1)],TANGERINE,40)
    m.lathe([(-269,0,0,123,113),(-207,0,5,160,153),(-162,0,0,186,174),
             (-130,0,0,197,181)],WHITE,36)
    m.lathe([(-234,0,3,147,140),(-211,0,5,162,154)],EMBER,36)
    m.lathe([(-217,0,-58,124,70),(-149,0,-91,179,90),(-48,0,-113,207,92),
             (63,0,-124,218,95),(184,0,-123,203,88),(291,0,-113,168,78),
             (406,0,-89,123,65),(452,0,-78,67,45)],NIGHT,32)
    for x,z,r in [(-220,5,158),(-183,0,176)]:
        m.hoop((x,0,z),(1,0,0),r*.93,5,NIGHT,32,6)
    # Bolted scooter-style inspection hatch and radiator fins.
    for s in [-1,1]:
        for x,y in [(-79,216),(-53,219),(-27,222)]:
            m.tube((x,y*s,22),(x+14,(y-12)*s,67),6,NIGHT,6)
        m.tube((-137,115*s,101),(-72,179*s,108),7,EMBER,8)
        m.tube((-72,179*s,108),(-35,128*s,147),7,EMBER,8)
        m.ball(-35,128*s,147,9,9,9,BRASS,8,5)
        m.bolt((-100,201*s,22),(0,s,0))
        m.bolt((10,216*s,34),(0,s,0))
    # Saturated orange engine, insulated rings and hot vanes.
    m.lathe([(-491,0,-17,98,98),(-464,0,-17,98,98),(-369,0,-17,70,70),
             (-299,0,-13,84,84),(-236,0,-2,97,97)],STEEL)
    m.lathe([(-492,0,-17,98,98),(-490,0,-17,88,88),(-430,0,-17,52,52)],DEEP)
    m.disk((-474,0,-17),(-475,0,-17),75,OCHRE,30,2)
    m.disk((-480,0,-17),(-481,0,-17),54,LAMP,30,2)
    for a in np.arange(16)*pi/8:
        y,z=cos(a),sin(a)
        m.tube((-462,y*97,z*97-17),(-372,y*70,z*70-17),3,NIGHT,5)
    for x,r,k in [(-487,94,BRASS),(-469,96,DEEP),(-418,84,NIGHT),(-393,77,NIGHT),
                  (-363,75,NIGHT),(-342,78,SILVER),(-321,86,DEEP),(-299,90,BRASS)]:
        m.hoop((x,0,-17),(1,0,0),r,8,k,24,6)
    for a in np.arange(8)*pi/4:
        m.bolt((-492,93*cos(a),93*sin(a)-17),(-1,0,0),4)
    # Upper and lower rudder.
    m.plate([(-445,211),(-385,214),(-155,106),(-295,57),(-364,62)],0,22,TANGERINE)
    m.plate([(-418,166),(-283,110),(-315,96),(-403,137)],0,24,WHITE)
    m.plate([(-437,188),(-345,82),(-368,74)],0,25,EMBER)
    m.tube((-440,0,211),(-390,0,214),4,WHITE)
    for s in (-1,1):
        m.bolt((-396,23*s,184),(0,s,0),6)
        m.tube((-379,24*s,184),(-308,24*s,151),3,NIGHT,6)
    m.ball(-428,0,206,13,12,9,RED,10,5,1)
    m.plate([(-436,-180),(-403,-125),(-309,-65),(-170,-107)],0,23,EMBER)
    m.plate([(-384,-155),(-357,-124),(-343,-117),(-345,-144)],0,25,WHITE)
    # Spherical pressure cabin, visible cockpit furniture and the pilot.
    m.ball(198,0,36,195,194,196,TEAL,48,28,3)
    m.ball(193,0,-49,182,166,60,NIGHT,28,14)
    for sign in (-1,1):
        y=sign*104
        m.hoop((198,y,36),(0,1,0),164,18,NIGHT,44)
        m.hoop((198,y+sign*9,36),(0,1,0),165,14,BRASS,44)
        m.hoop((198,y+sign*17,36),(0,1,0),165,9,WHITE,44)
        m.hoop((198,y+sign*17,36),(0,1,0),153,5,STEEL,44)
        for a in np.arange(16)*pi/8:
            m.bolt((198+165*cos(a),y+sign*25,36+165*sin(a)),(0,sign,0),4.6)
    m.hoop((198,0,36),(0,1,0),195,7,NIGHT,52)
    m.hoop((198,0,36),(0,1,0),198,4,IVORY,52)
    # Carefully reveal the pilot above the belt line.
    m.ball(98,0,65,32,82,111,NIGHT)
    m.ball(112,0,68,26,71,94,STEEL)
    m.ball(182,0,19,48,57,57,TANGERINE)
    m.disk((185,0,43),(185,0,60),52,NIGHT,18)
    m.disk((185,0,57),(185,0,65),53,WHITE,18)
    m.ball(187,0,113,64,66,64,WHITE,24,14)
    m.ball(222,0,112,49,61,51,NIGHT,24,14,4)
    for sign in (-1,1):
        m.disk((171,sign*55,112),(171,sign*69,112),23,NIGHT)
        m.disk((171,sign*68,112),(171,sign*73,112),17,BRASS)
        m.disk((171,sign*73,112),(171,sign*76,112),9,IVORY)
        m.ball(178,sign*47,42,18,19,18,TANGERINE,10,6)
        m.tube((178,sign*47,42),(205,sign*63,6),17,TANGERINE)
        m.ball(205,sign*63,6,18,18,18,TANGERINE,10,6)
        m.disk((243,sign*57,27),(251,sign*56,31),19,STEEL,10)
        m.tube((205,sign*63,6),(274,sign*52,45),16,IVORY)
        m.ball(275,sign*52,46,21,19,19,WHITE)
        m.tube((295,sign*46,-17),(275,sign*51,50),7,NIGHT)
    m.ball(331,0,16,45,100,47,NIGHT)
    m.disk((300,0,49),(296,0,54),22,AQUA,16,1)
    # Yaw vanes taper along the sides; visible near and far wing logos are separate parts.
    for sign in (-1,1):
        def v(x,y,z):return (x,y*sign,z)
        def fair(rows,k):
            m.lathe([(x,sign*y,z,r,h) for x,y,z,r,h in rows],k,20)
        fair([(-294,72,69,32,28),(-267,82,80,56,56),(-222,92,89,58,58),
              (-128,108,93,55,54),(-101,118,80,33,25)],IVORY)
        m.tube(v(-294,52,78),v(-223,65,155),14,STEEL)
        m.tube(v(-223,65,155),v(-55,72,169),13,STEEL)
        m.tube(v(-277,64,104),v(-220,66,163),5,IVORY)
        fair([(-260,114,-55,23,17),(-186,151,-66,49,45),(-30,179,-108,61,44),
              (66,183,-123,61,43),(200,169,-128,49,41),(325,134,-108,48,48),
              (417,80,-79,46,41),(449,45,-60,25,23)],WHITE)
        fair([(-417,148,-28,1,1),(-415,150,-28,6,12),(-393,163,-24,27,28),(-305,190,-27,58,47),
              (-208,212,-38,73,64),(-106,224,-54,69,71),(-20,205,-72,54,56),
              (34,191,-89,24,27),(60,181,-100,4,5)],TANGERINE)
        fair([(-271,198,-30,67,56),(-236,207,-35,74,63)],WHITE)
        fair([(-286,195,-29,66,54),(-278,198,-30,66,55)],EMBER)
        for dx in range(4):
            x=-357+16*dx
            y=225+9*dx
            m.tube(v(x,y,-13),v(x+9,y+2,-42),5,DEEP,6)
        for r,y,k in [(48,297,EMBER),(43,300,NIGHT),(39,303,WHITE),(31,305,NIGHT)]:
            m.disk(v(-124,281,-51),v(-124,y,-51),r,k,24)
        for dx,h in [(-14,7),(-5,17),(4,11),(13,5)]:
            m.tube(v(-124+dx,306,-51-h),v(-124+dx,306,-51+h),2.6,WHITE,6)
        for dx in range(7):
            x=86+17*dx
            y=243-3.6*dx
            m.disk(v(x,y-17,-124),v(x,y,-124),7,STEEL,8)
            m.disk(v(x,y,-124),v(x,y+1,-124),4,AQUA,8,1)
        for x,y,z in [(-196,286,-27),(-161,287,-82),(-66,279,-53),
                      (-29,259,-69),(241,211,-114),(271,202,-111)]:
            m.bolt(v(x,y,z),(0,sign,0))
    for y in (-65,-28,28,65):
        m.tube((-84,y,-188),(40,y,-215),7,STEEL,8)
        m.tube((40,y,-215),(177,y,-208),7,STEEL,8)
    m.disk((445,0,-47),(477,0,-47),45,DEEP,24)
    m.disk((475,0,-47),(491,0,-47),39,STEEL,24)
    m.ball(490,0,-47,13,34,34,LAMP,20,12,1)
    # Receiver and pivot.
    m.disk((-118,0,132),(-118,0,194),44,NIGHT)
    m.disk((-118,0,190),(-118,0,204),34,STEEL)
    m.ball(-118,0,205,21,22,22,BRASS)
    m.tube((-118,0,205),(-156,0,286),7,STEEL)
    m.tube((-218,0,271),(-92,0,307),6,IVORY)
    m.tube((-174,0,284),(-190,0,327),3,STEEL)
    m.ball(-190,0,327,8,8,8,WHITE,10,6)
    m.ball(-218,0,271,11,11,11,RED,10,6,1)
    return m

VERT = """#version 330
uniform mat3 view;
uniform float shipTime;
in vec3 pos, normal, albedo;
in float surface;
out vec3 vNormal, vAlbedo, vPoint;
flat out float vSurface;
void main() {
  vec3 p=pos;
  vec3 n=normal;
  if(p.x < -86.0 && p.z > 222. && abs(p.y)<21.) {
    float a=sin(1.6*shipTime)*.11+sin(4.5*shipTime)*.023;
    mat2 swing=mat2(cos(a),sin(a),-sin(a),cos(a));
    p.xz=swing*(p.xz-vec2(-118.,205.))+vec2(-118.,205.);
    n.xz=swing*n.xz;
  }
  vec3 pt=view*p;
  float f=1.-pt.z/2650.;
  gl_Position=vec4(pt.xy/vec2(600.,-470.),-pt.z/850.,f);
  vNormal=view*n;
  vAlbedo=albedo;
  vPoint=pt;
  vSurface=surface;
}
"""

FRAG="""#version 330
in vec3 vNormal, vAlbedo, vPoint;
flat in float vSurface;
uniform float power;
out vec4 pixel;
void main() {
  vec3 n=normalize(vNormal);
  vec3 V=normalize(vec3(0.,0.,2650.)-vPoint);
  vec3 L=normalize(vec3(.46,.88,.17));
  float nv=dot(n,V);
  float rim=1.-clamp(nv,0.,1.);
  float diff=dot(n,L);
  float spec=max(0.,dot(n,normalize(L+V)));
  if(vSurface==3.) {
    if(nv<0.0){pixel=vec4(.20,.125,.035,1.);return;}
    float shine=smoothstep(.990,.999,spec)*.69;
    float edge=smoothstep(.67,.81,rim);
    float arc=smoothstep(.58,.60,rim)*(1.-smoothstep(.63,.66,rim))*smoothstep(.55,.82,diff);
    float horizon=smoothstep(.24,.27,n.y)*(1.-smoothstep(.57,.71,n.y))*.22;
    vec3 col=mix(vec3(.045,.27,.40),vec3(.62,1.,1.),shine+edge+arc+horizon);
    float alpha=clamp(.16+rim*.6+shine+.85*arc+horizon,0.,1.);
    pixel=vec4(col.bgr*alpha,alpha);
    return;
  }
  if(vSurface==1.) {pixel=vec4(vAlbedo.bgr,1.);return;}
  if(vSurface==2.) {pixel=vec4(mix(vec3(.12,.1,.26),vAlbedo.bgr,clamp(power*2.,0.,1.)),1.);return;}
  if(vSurface==4.) {
    vec3 col=mix(vec3(.022,.04,.13),vec3(.17,.41,.5),smoothstep(.02,.93,n.y));
    col+=smoothstep(.92,.97,spec)*vec3(.68,.87,.81);
    col+=vec3(.1,.42,.53)*pow(rim,3.);
    pixel=vec4(col.bgr,1.);
    return;
  }
  vec3 base=vAlbedo;
  float light=clamp(diff*.55+.49,0.,1.);
  light=.42*light+.58*(.44*smoothstep(-.56,-.46,diff)+.46*smoothstep(-.1,-.02,diff)+.1*smoothstep(.68,.73,diff));
  vec3 col=mix(vec3(.043,.072,.16)+base*vec3(.22,.25,.35),base*vec3(1.11,1.06,.99),light);
  col+=vec3(.2,.22,.22)*max(0.,diff-.15)*.41;
  col+=vec3(.4,.37,.32)*smoothstep(.965,.986,spec);
  col+=vec3(.16,.63,.94)*pow(rim,3.)*max(0.,-diff)*.49;
  col=mix(col,vec3(.022,.052,.115),smoothstep(.78,.92,rim)*.82);
  col+=vec3(.85,.79,.46)*smoothstep(.72,.93,rim)*smoothstep(.59,.84,diff);
  pixel=vec4(col.bgr,1.);
}
"""

@lru_cache(None)
def _render_mesh():
    model=build()
    verts,inds=model.buffers()
    v=np.frombuffer(verts,np.float32).reshape(-1,10)
    i=np.frombuffer(inds,np.int32).reshape(-1,3)
    glass=v[i[:,0],9]==3
    arranged=np.concatenate((i[~glass],i[glass]))
    ctx=gl()
    prog=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
    vao=ctx.vertex_array(prog,[(ctx.buffer(verts),'3f 3f 3f 1f','pos','normal','albedo','surface')],
                         ctx.buffer(arranged.tobytes()))
    return prog,vao,int(np.sum(~glass))*3,int(np.sum(glass))*3

@lru_cache(None)
def _buf(n):
    return gl().simple_framebuffer((n,round(n*47/60)),components=4)

def render(R,t,w,power):
    ctx=gl()
    prog,vao,n,g=_render_mesh()
    fbo=_buf(384 if w<=200 else 594 if w<=355 else 866 if w<=625 else 1320)
    fbo.use()
    ctx.viewport=(0,0,*fbo.size)
    ctx.enable_only(mg.DEPTH_TEST)
    ctx.depth_func='<'
    fbo.clear()
    prog['power']=power
    prog['shipTime']=t
    prog['view'].write(np.asarray(R.T,dtype='f').tobytes())
    vao.render(vertices=n)
    ctx.enable(mg.BLEND)
    ctx.blend_func=(mg.ONE,mg.ONE_MINUS_SRC_ALPHA)
    vao.render(first=n,vertices=g)
    ctx.enable_only(0)
    ctx.blend_func=mg.DEFAULT_BLENDING
    rgba=fbo.read(components=4)
    return skia.Image.frombytes(rgba,fbo.size,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType,copy=True)

def fly(c,t,x,y,w,angle=0,power=1,yaw=0,pitch=0):
    """Render a flyby. Yaw turns the bow toward the camera. Pitch lifts the camera."""
    if w<=0:return
    Y=radians(yaw)
    P=radians(pitch)
    R=np.array(((cos(Y),-sin(Y),0),
                (-sin(P)*sin(Y),-sin(P)*cos(Y),cos(P)),
                (cos(P)*sin(Y),cos(P)*cos(Y),sin(P))))
    def project(point):
        x,y,z=R@point
        f=1./(1-z/2650.)
        return float(x*f),float(-y*f)
    img=render(R,t,w,power)
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    c.scale(w*.001,w*.001)
    ex,ey=project((-487,0,-17))
    if power>.005:
        c.save()
        c.translate(ex,ey)
        a,b=project((-690,0,-17))
        c.rotate(float(np.degrees(np.arctan2(ey-b,ex-a))))
        c.scale(max(.05,sqrt((a-ex)**2+(b-ey)**2)/203),1)
        c.translate(480,-17)
        _exhaust(c,t,power,w)
        c.restore()
    c.drawImageRect(img,skia.Rect.MakeXYWH(-600,-470,1200,940),skia.SamplingOptions(skia.FilterMode.kLinear))
    if power>.005:
        k=min(1,power*2)*max(.14,min(1.,.67-sin(Y)))
        glow(c,'FF8933',ex,ey,234,186,.95*k)
        glow(c,'FFED89',ex,ey,102,104,.96*k)
        glow(c,'FFC544',ex,ey,388,24,.75*k)
    ax,ay=project((499,0,-47))
    lamp=max(0,min(1,.75+2*sin(Y)))
    glow(c,'FFC86D',ax,ay,158,139,.72*lamp)
    glow(c,'FFF9CF',ax,ay,166+12*sin(2*t),9,.81*lamp)
    a=sin(1.6*t)*.11+sin(4.5*t)*.023
    mx,my=project((-118-100*cos(a)-66*sin(a),0,205-100*sin(a)+66*cos(a)))
    glow(c,'FF3719',mx,my,71,alpha=.31+.68*max(0,cos(4.1*t))**16)
    c.restore()
