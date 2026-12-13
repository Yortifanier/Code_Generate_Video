"""The little deep-space listening satellite.

The vertex data, including the individual bolts, are generated in Python.
Local +X points out of the parabolic dish, +Y to the port solar wing, +Z
out of the four-channel indicator panel. Everything is in the same depth
buffer. The amber/ruby blooms are added in sensor space after projection.
"""
import math
from math import sin, cos, pi, sqrt, radians
from functools import lru_cache
import numpy as np
import moderngl as glmod
import skia
from context import gl
from ink import glow, spark

# Base coats. Brass fittings, gold Kapton, enamel, blue anodised metal.
AL=0xc2cad0
WHITE=0xfff4da
GOLD=0xf2a529
BRASS=0xc48336
IRON=0x253248
DARK=0x101828
ORANGE=0xe05724
CELL=0x3551a1
PULSES=(166,167,168.5,171.)
LAMP_X=(-.87,-.53,-.19,.15)
V=np.array
X,Y,Z=np.eye(3)


def unit(v):
    return v/sqrt(v@v)


@lru_cache(None)
def pigment(coat,metal):
    return tuple((coat>>i & 255)/255.0 for i in (16,8,0))+(float(metal),)


class Parts:
    def __init__(self):
        self.vertices=[]
        self.tri=[]

    def quad(self,a,b,c,d,coat,m=1,n=None,ns=None):
        if ns is None:
            if n is None:
                ab,ac=b-a,c-a
                n=unit(V((ab[1]*ac[2]-ab[2]*ac[1],
                          ab[2]*ac[0]-ab[0]*ac[2],
                          ab[0]*ac[1]-ab[1]*ac[0])))
            ns=(n,n,n,n)
        start=len(self.vertices)
        p=pigment(coat,m)
        self.vertices.extend((*q,*k,*p) for q,k in zip((a,b,c,d),ns))
        self.tri.extend((start,start+1,start+2,start,start+2,start+3))

    def box(self,pos,size,coat,m=1,axes=(X,Y,Z)):
        basis=[v*d*.5 for v,d in zip(axes,size)]
        pos=V(pos)
        for j,a in enumerate(basis):
            b,c=basis[(j+1)%3],basis[(j+2)%3]
            for s in (-1,1):
                center=pos+s*a
                self.quad(center-b-c,center+b-c,center+b+c,center-b+c,coat,m,s*axes[j])

    def lathe(self,pos,axis,profile,coat,m=1,sides=28,flat=False,phase=0.0):
        """Revolve the (height, radius) profile. The radii can also go back
        inwards, to model the back of the reflector or the hole in a washer."""
        axis=unit(axis)
        pos=V(pos)
        u=unit(np.cross(axis,Z if abs(axis[2])<.9 else Y))
        v=np.cross(axis,u)
        theta=np.arange(sides)*(2*pi/sides)+phase
        r=np.cos(theta)[:,None]*u+np.sin(theta)[:,None]*v
        for (a,r0),(b,r1) in zip(profile[:-1],profile[1:]):
            d=math.hypot(b-a,r1-r0)
            if d<1.e-10: continue
            p=pos+axis*a+r*r0
            q=pos+axis*b+r*r1
            n=(r*(b-a)-axis*(r1-r0))/d
            for i in range(sides):
                j=(i+1)%sides
                if flat:
                    self.quad(p[i],p[j],q[j],q[i],coat,m,unit(n[i]+n[j]))
                else:
                    self.quad(p[i],p[j],q[j],q[i],coat,m,ns=(n[i],n[j],n[j],n[i]))

    def rod(self,a,b,r,coat,m=1,sides=8,cap=False):
        d=V(b)-V(a)
        length=sqrt(d@d)
        profile=[(0,r),(length,r)]
        if cap: profile=[(0,0)]+profile+[(length,0)]
        self.lathe(a,d,profile,coat,m,sides=sides)

    def disk(self,pos,axis,r,h,coat,m=1,sides=24):
        self.lathe(pos,axis,[(0,r),(h,r),(h,0)],coat,m,sides)

    def screw(self,pos,axis,r=.032,coat=AL):
        # Six actual wrench flats, a beveled lip, a recessed hexagonal socket.
        h=r*.48
        self.lathe(pos,axis,[(0,r),(h*.72,r),(h,.82*r),(h,.39*r)],coat,1,6,True)
        self.lathe(pos,axis,[(h,.39*r),(.58*h,.39*r),(.58*h,0)],DARK,0,6,True)

    def insulation(self):
        # An irregular layer of rumpled gold thermal insulation over a cylinder.
        # A separate RNG makes its pattern independent of the frame number.
        rng=np.random.default_rng(361)
        n=58
        xs=np.linspace(-1.39,.72,22)
        a=np.arange(n)*2*pi/n
        r=.812+rng.normal(0,.022,size=(len(xs),n))
        base=xs[:,None]+rng.normal(0,.013,size=r.shape)
        points=np.stack((base,r*np.cos(a),r*np.sin(a)),axis=2)
        for i in range(n):
            j=(i+1)%n
            for k in range(len(xs)-1):
                p,q,v,w=points[k,i],points[k,j],points[k+1,j],points[k+1,i]
                if rng.random()<.5: p,q,v,w=q,v,w,p
                for f,g,h in [(p,q,v),(p,v,w)]:
                    normal=unit(np.cross(g-f,h-f))
                    u=len(self.vertices)
                    self.vertices.extend((*xyz,*normal,*pigment(GOLD,2)) for xyz in (f,g,h))
                    self.tri.extend((u,u+1,u+2))
        self.rod((-1.42,0,0),(.75,0,0),.746,BRASS,sides=24,cap=True)
        for x in (-1.325,.62):
            self.lathe((x,0,0),X,[(-.105,.78),(-.105,.846),(-.081,.881),
                         (.075,.881),(.104,.848),(.104,.78)],AL,1,32)
            self.lathe((x,0,0),X,[(-.039,.885),(.039,.885)],IRON,0,32)
            for theta in np.arange(12)*pi/6:
                v=Y*cos(theta)+Z*sin(theta)
                self.screw(X*x+v*.881,v,.036)
        self.lathe((.76,0,0),X,[(-.05,.71),(.12,.71),(.13,.49),(.19,.47)],IRON,0,32)
        self.lathe((.88,0,0),X,[(-.11,.615),(-.065,.65),(.0,.65),(.06,.58)],BRASS,2,32)

    def back(self):
        for i,(r,h,coat) in enumerate(((.732,.087,IRON),(.691,.093,WHITE),
                      (.595,.11,IRON),(.623,.03,BRASS),(.503,.067,DARK))):
            pos=V((-1.415-sum([.087,.093,.11,.03][:i]),0,0))
            self.disk(pos,-X,r,h,coat,1)
        for j in range(18):
            t=j*pi/9
            v=Y*cos(t)+Z*sin(t)
            u=Z*cos(t)-Y*sin(t)
            self.box(-1.575*X+v*.721,(.255,.065,.11),IRON,1,(X,v,u))
        # Rear telemetry boom with two sections and a capacitive tip.
        self.lathe(( -1.76,0,0),-X,[(0,.311),(.1,.31),(.21,.207),(.21,.094),
            (.345,.094),(.345,.045),(.735,.045),(.735,.021),(.965,.021)],AL)
        for j in range(6):
            self.disk((-1.94-j*.039,0,0),-X,.149,.021,BRASS,2,12)
        self.disk((-2.704,0,0),-X,.049,.063,ORANGE,3,12)
        for s in (-1,1):
            p=V((-1.36,.57*s,.16))
            q=V((-2.53,1.17*s,.17))
            self.rod(p,q,.019,AL)
            self.rod(p,.7*p+.3*q,.04,IRON)
            self.rod(.18*p+.82*q,q,.033,WHITE,0,8,True)
            self.rod(.07*p+.93*q,q,.035,ORANGE,0,8,True)

    def dish(self):
        # Reflector x = vertex + r²/(4f).
        pos=V((.91,0.,0.))
        r=1.255
        focal=.822
        parab=lambda d:d*d/(4*focal)
        points=[(parab(d),d) for d in np.linspace(.0,r,11)]
        self.lathe(pos,X,points[::-1],WHITE,4,64)
        self.lathe(pos-X*.055,X,points,0xa4babd,1,64)
        lip=pos+X*parab(r)
        self.lathe(lip,X,[(-.066,r-.037),(-.064,r+.025),(-.034,r+.042),
            (.014,r+.042),(.035,r+.015),(.035,r-.018),(0,r-.018)],BRASS,2,64)
        self.lathe(lip,X,[(-.032,r+.045),(.014,r+.045)],WHITE,1,64)
        self.lathe(lip,X,[(.042,r+.013),(.042,r-.006)],ORANGE,0,64)
        for j in range(16):
            theta=j*pi/8
            v=Y*cos(theta)+Z*sin(theta)
            last=None
            for d in np.linspace(.37,r,7):
                p=pos+X*(parab(d)-.067)+v*d
                if last is not None: self.rod(last,p,.025,IRON,1,5)
                last=p
            # Fine gold seams in the front coating.
            for a,b in zip(points[2:-1],points[3:]):
                self.rod(pos+X*(a[0]+.003)+v*a[1],pos+X*(b[0]+.003)+v*b[1],.005,BRASS,1,4)
            self.screw(lip+v*(r-.017)+X*.037,X,.021)
        for rr in (.335,.781,1.218):
            d=parab(rr)
            self.lathe(pos,X,[(d+.009,rr+.006),(d+.008,rr-.006)],BRASS,1,56)
        self.disk(pos,X,.248,.049,IRON)
        self.disk(pos+X*.05,X,.181,.028,BRASS)
        self.disk(pos+X*.079,X,.135,.02,DARK)
        # Four crossed struts hold the feed point and the receiver drum.
        for i in range(4):
            a=pi*(.25+i*.5)
            v=Y*cos(a)+Z*sin(a)
            joint=pos+v*1.035+X*parab(1.035)
            tip=pos+X*1.14+v*.124
            self.rod(joint,tip,.024,IRON)
            self.rod(joint*.2+tip*.8,tip,.035,AL)
            self.rod(joint,joint*.89+tip*.11,.042,BRASS)
            self.rod(joint,tip*.96+joint*.04+X*.17,.01,AL)
        self.lathe(pos,X,[(focal-.02,.0),(focal-.02,.21),
            (focal+.014,.23),(1.006,.13),(1.09,.13),(1.09,.19),(1.208,.19),
            (1.237,.14),(1.237,0)],AL,1,26)
        self.disk(pos+X*1.235,X,.127,.105,ORANGE,0,20)
        self.disk(pos+X*1.343,X,.092,.066,IRON,1,20)
        self.disk(pos+X*1.411,X,.061,.042,0x86f4fc,3,20)
        for j in range(4):
            self.disk(pos+X*(.857+j*.033),X,.225-.017*j,.018,BRASS,2,20)

    def power(self,s):
        # Rigid folding solar wing and its exposed gimbal.
        t=radians(9*s)
        u=X*cos(t)+Z*sin(t)
        v=s*Y
        n=Z*cos(t)-X*sin(t)
        basis=u,v,n
        a=X*(-.352)
        self.rod(a+.78*v,a+1.227*v,.113,AL,1,12)
        self.disk(a+v*.834,v,.204,.129,IRON)
        self.disk(a+v*.966,v,.176,.044,BRASS)
        self.rod(a-.512*u+v*1.15,a+.512*u+v*1.15,.067,IRON,1,14,True)
        for side in (-1,1):
            q=a+u*(side*.381)
            self.rod(q+1.025*v,q+1.36*v,.041,BRASS)
            self.rod(q+v*1.15-.067*u,q+v*1.15+.067*u,.105,AL,1,14,True)
            self.rod(a+.86*v+u*(side*.151),q+v*1.154,.033,WHITE)
        center=a+v*1.975
        self.box(center,(1.856,1.416,.079),IRON,1,basis)
        self.quad(*[center+x*u+y*v+.044*n for x,y in
            [(-.873,-.639),(.873,-.639),(.873,.639),(-.873,.639)]],CELL,5,n)
        for k in (-1,1):
            self.box(center+k*v*.682,(1.84,.058,.124),WHITE,1,basis)
            self.box(center+k*u*.904,(.056,1.345,.124),BRASS,1,basis)
            for dh in (-1,0,1):
                p=center+k*u*.901+dh*v*.672
                self.box(p,(.113,.089,.141),AL,1,basis)
                self.screw(p+n*.07,n,.034)
            self.box(center+k*v*.647,(1.775,.017,.113),BRASS,2,basis)
            self.box(center+k*v*.713,(1.751,.023,.082),IRON,1,basis)
        self.box(center+n*.046,(.027,1.34,.027),WHITE,1,basis)
        self.box(center-v*.718,(.793,.058,.164),AL,1,basis)
        for j in range(8):
            self.box(center-v*.727+u*(j-3.5)*.094,(.037,.06,.182),IRON,0,basis)

    def console(self):
        a=-.36*X
        for p,size,coat in [
            (.754,(1.46,.66,.19),BRASS),(.844,(1.441,.586,.11),AL),
            (.899,(1.296,.424,.06),DARK),(.924,(1.275,.408,.041),IRON)]:
            self.box(a+p*Z,size,coat,1)
        for x in (-.682,.682):
            for y in (-.222,.222):
                self.screw(a+x*X+y*Y+.898*Z,Z,.041)
        for j,x in enumerate(LAMP_X):
            p=x*X+.943*Z
            self.lathe(p,Z,[(0,.153),(.024,.153),(.04,.138),(.04,.111)],BRASS,2,24)
            self.lathe(p,Z,[(.036,.125),(.048,.119),(.054,.098)],DARK,0,24)
            self.lathe(p,Z,[(.052,.101),(.077,.095),(.096,.077),
                         (.109,.055),(.117,.03),(.119,0)],0x394451,10+j,24)
        # Shutter and two rigid conduits below the LED garland.
        for y in (-.456,.456):
            self.rod(V((-.997,y,.703)),V((.316,y,.703)),.032,AL,1,8)
        self.box(a-Y*.494+Z*.673,(.764,.247,.138),IRON,1)
        for j in range(10):
            self.box(a+X*(j-4.5)*.073-Y*.49+Z*.761,(.023,.164,.041),AL,1)
        for side in (-1,1):
            u=side*X
            self.box(a+.54*u+Y*.454+Z*.713,(.223,.153,.092),WHITE,1)
            self.box(a+.54*u+Y*.461+Z*.767,(.061,.148,.024),ORANGE,0)
        for i in range(2):
            p=a+.051*Y+.535*Z-X*(.22-.44*i)
            self.rod(p+Y*.59+Z*.062,p+Y*.704,.041,AL)

    def build(self):
        self.insulation()
        self.back()
        self.dish()
        self.power(1)
        self.power(-1)
        self.console()
        return np.asarray(self.vertices,'f4'),np.asarray(self.tri,'u4')


VERTEX = """
#version 330
in vec3 p,n;
in vec4 coat;
uniform mat3 orient;
out vec3 local, N, base;
flat out int material;
void main(){
    vec3 v=orient*p;
    gl_Position=vec4(v.x/3.20,-v.y/3.20,-v.z*.18,1.-v.z*.074);
    local=p;
    N=n;
    base=coat.rgb;
    material=int(coat.a+.5);
}
"""

DEPTH = """
#version 330
in vec3 p;
uniform mat3 lightview;
void main(){
    vec3 v=lightview*p;
    gl_Position=vec4(v.xy/3.3,-v.z*.22,1.);
}
"""

SURFACE = """
#version 330
in vec3 local, N, base;
flat in int material;
out vec4 pixel;
uniform sampler2DShadow lightDepth;
uniform mat3 lightview,orient;
uniform vec4 lamps;

const vec3 sun=normalize(vec3(.49,.71,.54));
const vec3 amber=vec3(1.,.55,.18);

vec3 solar(){
    // Platinum busbars and individual chamfered cells on both wings.
    float u=(local.x+.352)*.9876883+sign(local.y)*local.z*.1564345;
    vec2 q=vec2(u,abs(local.y)-1.975)/vec2(1.746,1.278)+.5;
    vec2 v=q*vec2(6.,4.);
    vec2 f=abs(fract(v)-.5);
    vec3 ink=mix(vec3(.045,.114,.262),vec3(.125,.35,.66),
            .5+.34*sin(1.33*floor(v.x)+floor(v.y))+.14*cos(floor(v.y)*2.3));
    float line=abs(fract(v.y*15.)-.5);
    ink+=.071*(1.-smoothstep(.0,.32,line));
    if(abs(f.x-.287)<.021) ink+=vec3(.21,.24,.26);
    if(f.x>.48||f.y>.482||f.x+f.y>.875) ink=vec3(.82,.75,.63);
    if(f.x>.493||f.y>.497) ink=vec3(.068,.08,.12);
    return ink;
}
void main(){
    vec3 n=normalize(N);
    vec3 eye=normalize(vec3(0.,0.,13.51)*orient-local);
    vec3 r=reflect(-eye,n);
    vec3 v=orient*n;
    float nl=max(0.,dot(n,sun));
    vec3 origin=lightview*(local+n*.003);
    float vis=texture(lightDepth,vec3(origin.xy/6.6+.5,.49947-origin.z*.11));
    float light=nl*vis;
    float earth=max(0.,dot(v,vec3(-.56,-.81,.19)));
    float fres=pow(1.-abs(dot(n,eye)),3.);
    float spec=pow(max(dot(r,sun),.0),material==2?17.:48.);
    float edge=smoothstep(.73,.98,r.y)+.62*smoothstep(.84,.997,-r.x);
    float shade=1.;
    if(local.x<.72 && local.x>-1.36 && length(local.yz)<.87) {
        shade-=.35*exp(-28.*min(abs(local.x-.491),abs(local.x+1.204)));
        if(local.z>.54) shade-=.41*exp(-25.*abs(abs(local.y)-.333));
    }
    vec3 albedo=material==5 ? solar() : base;
    vec3 lit=albedo*(vec3(.245,.315,.431)*shade+
            vec3(.27,.44,.6)*earth+vec3(1.,.802,.555)*light);
    lit+=vec3(.13,.26,.42)*pow(earth,3.)*.41;
    if(material==2) {
        lit=albedo*(.31+vec3(1.08,.89,.75)*light+
            .55*vec3(.7,.85,.96)*earth+.36*edge);
        lit*=shade;
        lit+=vec3(.99,.65,.37)*max(0.,pow(max(r.z,0.),9.))*.28;
    }
    if(material==1) {
        lit+=vec3(.47,.46,.46)*edge;
        lit+=vec3(.15,.2,.28)*smoothstep(.6,1.,-r.y);
    }
    if(material==4) {
        lit=albedo*(vec3(.51,.626,.73)+light*vec3(.663,.57,.395)+.18*earth);
        lit*=.806+.18*smoothstep(.02,1.,length(local.yz));
    }
    if(material==5) {
        lit*=.73;
        lit+=vec3(.085,.12,.21)*smoothstep(.42,.936,r.x);
        lit+=vec3(.093,.15,.33)*exp(-8.*abs(dot(r,vec3(.39,.72,.321))));
    }
    lit+=vec3(1.,.836,.636)*spec*vis*(material==0?.22:1.18);
    lit+=fres*(vec3(.08,.14,.23)+vec3(.54,.36,.2)*nl);
    if(material==3) {
        lit=.77*base+.28+spec;
    }
    if(material>=10){
        float power=lamps[material-10];
        vec3 color=material==13 ? amber : vec3(.31,.92,1.);
        lit=mix(lit*.43+vec3(.36)*spec, color*(.89+.37*n.z)+.23*pow(n.z,8.),power);
    }
    if(material<10) {
        lit*=.923;
        lit=mix(lit,vec3(.032,.087,.17),smoothstep(.68,.98,fres)*.46);
    }
    pixel=vec4(lit.bgr,1.);
}
"""


def matrix(yaw,pitch,angle):
    a,b,d=map(radians,(yaw,pitch,angle))
    turn=V([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
    dip=V([[1,0,0],[0,cos(b),-sin(b)],[0,sin(b),cos(b)]])
    roll=V([[cos(d),sin(d),0],[-sin(d),cos(d),0],[0,0,1]])
    return roll@turn@dip


def write_rot(uniform,rot):
    uniform.write(rot.T.astype("f4").tobytes())


class Camera:
    def __init__(self):
        ctx=self.ctx=gl()
        positions,indices=Parts().build()
        self.count=len(indices)//3
        faces=indices.reshape(-1,3)
        pts=positions[faces,:3]
        normals=positions[faces[:,0],3:6]
        flips=np.sum(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])*normals,axis=1)<0
        faces[flips]=faces[flips,::-1]
        self.vbo=ctx.buffer(positions.tobytes())
        self.ibo=ctx.buffer(indices.tobytes())
        self.frame=None
        self.n=0
        program=self.paint=ctx.program(vertex_shader=VERTEX,fragment_shader=SURFACE)
        self.mesh=ctx.vertex_array(program,[(self.vbo,'3f 3f 4f','p','n','coat')],self.ibo)
        # A fixed sun in the local frame lets us reuse an exact shadow map.
        sun=unit(V((.49,.71,.54)))
        e=unit(np.cross(Y,sun))
        L=V((e,np.cross(sun,e),sun))
        self.sunlight=ctx.depth_texture((1536,1536))
        self.sunlight.compare_func='<='
        self.sunlight.repeat_x=False
        self.sunlight.repeat_y=False
        shadow=ctx.framebuffer(depth_attachment=self.sunlight)
        depth=ctx.program(vertex_shader=DEPTH,fragment_shader="#version 330\nvoid main(){}")
        objects=ctx.vertex_array(depth,[(self.vbo,'3f 28x','p')],self.ibo)
        write_rot(depth['lightview'],L)
        write_rot(program['lightview'],L)
        program['lightDepth'].value=0
        shadow.use()
        ctx.enable_only(glmod.DEPTH_TEST)
        ctx.depth_func='<'
        shadow.clear(depth=1.)
        objects.render()
        objects.release()
        depth.release()
        shadow.release()

    def draw(self,rotation,lamps,n):
        ctx=self.ctx
        if self.n!=n:
            if self.frame:
                self.frame.release()
                self.texture.release()
                self.depth.release()
            self.texture=ctx.texture((n,n),4)
            self.depth=ctx.depth_renderbuffer((n,n))
            self.frame=ctx.framebuffer([self.texture],self.depth)
            self.n=n
        self.frame.use()
        ctx.enable_only(glmod.DEPTH_TEST)
        ctx.depth_func='<'
        self.frame.clear(0,0,0,0,depth=1.)
        self.sunlight.use(location=0)
        write_rot(self.paint['orient'],rotation)
        self.paint['lamps'].value=lamps
        ctx.enable(glmod.CULL_FACE)
        ctx.cull_face="front"
        self.mesh.render()
        ctx.cull_face="back"
        ctx.disable(glmod.CULL_FACE)
        data=self.frame.read(components=4,alignment=1)
        ctx.disable(glmod.DEPTH_TEST)
        return skia.Image.frombytes(data,(n,n),skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType,copy=True)


@lru_cache(1)
def camera():
    return Camera()


def probe(c,t,x,y,w,angle=0,yaw=0,pitch=0):
    """Render the probe, with rotations in degrees and absolute film time t.

    The 3D X axis points toward the receiver. Positive yaw brings the dish
    toward the lens. Positive pitch reveals the top. Angle rolls clockwise.
    """
    if w<1: return
    rot=matrix(yaw,pitch,angle)
    lamps=tuple(min(1,max(0,(t-u)*23)) for u in PULSES)
    n=960 if w>540 else 704 if w>364 else 448 if w>170 else 288
    dim=w*6.4/5.39
    img=camera().draw(rot,lamps,n)
    c.drawImageRect(img,skia.Rect.MakeXYWH(x-dim*.5,y-dim*.5,dim,dim),
            skia.SamplingOptions(skia.FilterMode.kLinear))

    def project(p):
        u,v,z=rot@V(p)
        f=w/(5.39*(1-.074*z))
        return x+f*u,y-f*v,f

    for j,at in enumerate(PULSES):
        if t<at: continue
        side=min(1,max(0,rot[2,2]*3))
        xx,yy,f=project((LAMP_X[j],0,1.062))
        k=0xff8f38 if j==3 else 0x72e9ff
        flash=math.exp(-3.3*(t-at))
        glow(c,xx,yy,f*(.45+.44*flash),k,side*(.31+.42*flash))
        glow(c,xx,yy,f*.258,k,.53*side)
        if flash>.14:
            spark(c,xx,yy,f*.081,k,side*flash,2.2)
    xx,yy,f=project((2.36,0,0))
    glow(c,xx,yy,f*.277,0x80e6ff,.68+sin(t*6)*.19)
    xx,yy,f=project((-2.765,0,0))
    flash=max(0.,cos(t*4.13))**12
    glow(c,xx,yy,f*.33,0xff6840,.69*flash)
