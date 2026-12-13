"""Four coaxial rotors of the station, constructed in local XYZ."""
from ink import *
from context import gl
import moderngl as mg
D=0x102f40
M=0x44727b
COPPER=0xb77540
B=0xffcd77
G=0xbdfcf0
E=0x263b46
def rz(t):
 a,b=cos(t),sin(t)
 return np.array([[a,-b,0],[b,a,0],[0,0,1]])
def ry(t):
 a,b=cos(t),sin(t)
 return np.array([[a,0,-b],[0,1,0],[b,0,a]])
def build(j):
 data=[]
 # all closed shapes have independent face normals, including rims and screw heads
 def face(a,b,c,d,col,led=0):
  rgb=((col>>16)/255.,((col>>8)&255)/255.,(col&255)/255.,led)
  for v in (a,b,c,c,d,a):data.append((*v,*rgb))
 def prism(loop,z,h,k,e=0):
  u=sum(x for x,y in loop)/len(loop);v=sum(y for x,y in loop)/len(loop)
  b=z-h*.5;f=z+h*.5
  for i,p in enumerate(loop):
   q=loop[i-1]
   face((*p,f),(*q,f),(*q,b),(*p,b),k,e)
   face((*p,f),(*q,f),(u,v,f),(u,v,f),k,e)
   face((*q,b),(*p,b),(u,v,b),(u,v,b),k,e)
 def bolt(t,r,rad,z):
  x,y=xy(0,0,r,t)
  for l,rr in enumerate((rad,rad*.69)):
   prism([xy(x,y,rr,t+i*pi/3) for i in range(6)],z+l*2.3,3,D if l==0 else B)
  prism([(x+cos(t)*a*rad+sin(t)*b,y+sin(t)*a*rad-cos(t)*b) for a,b in ((-.45,-.66),(.45,-.66),(.45,.66),(-.45,.66))],z+4,.85,D)
 def band(r,w,h,z,k,n=128,segments=1,gap=0,e=0):
  for i in range(n):
   seg=n//segments
   a=tau*(i+(gap*.5 if i%seg==0 else 0))/n;b=tau*(i+1-(gap*.5 if i%seg==seg-1 else 0))/n
   w0,w1=r-w/2,r+w/2;d,z2=z-h*.5,z+h*.5
   def row(t):return [(u*cos(t),u*sin(t),v) for u,v in ((w0,z2),(w1,z2),(w1,d),(w0,d))]
   p,q=row(a),row(b)
   for m in range(4):face(p[m-1],p[m],q[m],q[m-1],k,e)
   if gap and i%seg==0:face(*p,k,e)
   if gap and i%seg==seg-1:face(*q,k,e)
 def tooth(t,r,w,dep,h,z,k,e=0):
  prism([((r+v)*cos(t)-a*sin(t),(r+v)*sin(t)+a*cos(t)) for v,a in ((-dep/2,-w/2),(dep/2,-w/2),(dep/2,w/2),(-dep/2,w/2))],z,h,k,e)
 if j==0:
  for r,w,h,z,k in ((381,27,46,0,D),(392,7,47,0,COPPER),(371,5,54,0,B),(407,3,7,0,B),(357,4,8,0,COPPER),(384,12,3,24,M)):
   band(r,w,h,z,k,192)
  band(383,5,2,27,ICE,240,48,.86,.92)
  for i in range(60):
   t=i*tau/60
   tooth(t,390,8,32,11,26,COPPER)
   if not i%5:
    tooth(t,396,31,64,76,0,E)
    tooth(t,395,38,38,19,39,COPPER)
    bolt(t,396,13,50)
    tooth(t,438,6,48,9,0,B)
    tooth(t,351,7,36,9,0,B)
   if not i%15:
    for side in (-1,1):
     tooth(t+.044*side,409,6,86,14,0,COPPER)
    tooth(t,450,15,64,7,0,ICE,.88)
 elif j==1:
  band(317,41,18,0,E,168,12,.39)
  band(338,4,25,0,B)
  band(294,6,21,0,COPPER)
  band(306,4,4,11,B,144,12,.8)
  band(328,7,3,11,M)
  for i in range(96):
   t=tau*i/96
   tooth(t,318,4 if i%4 else 9,10 if i%4 else 24,4,14,B if i%4 else ICE,0 if i%4 else .88)
   if not i%8:
    tooth(t,320,18,60,45,0,M)
    bolt(t,320,8,23)
 elif j==2:
  band(260,10,19,0,COPPER)
  band(231,5,12,0,B)
  band(251,4,2,10,ICE,128,16,.66,.88)
  band(213,2,5,0,M)
  for i in range(8):
   t=i*pi/4
   tooth(t,239,17,56,17,0,E)
   tooth(t,248,4,50,7,9,B)
   bolt(t,238,7,13)
 else:
  band(161,18,28,0,E)
  band(171,6,25,0,COPPER)
  band(152,4,31,0,B)
  band(162,7,2,15,ICE,96,8,.67,.99)
  band(110,2,4,0,B)
  for i in range(4):
   t=i*tau/4
   tooth(t,164,19,43,24,3,M)
   bolt(t,164,9,17)
   tooth(t,126,5,62,9,0,B)
 return np.asarray(data,dtype='f')
VS="""#version 330 core
uniform mat3 R;
in vec3 xyz;
in vec4 colour;
out vec3 cam;
out vec4 mat;
void main(){
 mat=colour;
 cam=R*xyz;
 gl_Position=vec4(cam.xy/532.,-cam.z/790.,1.-cam.z/2600.);
}
"""
FS="""#version 330 core
in vec3 cam;
in vec4 mat;
out vec4 pixel;
uniform float power;
uniform float heat;
void main(){
 vec3 n=normalize(cross(dFdx(cam),dFdy(cam)));
 vec3 l=normalize(vec3(-.61,-.54,.7));
 float lit=max(dot(n,l),0.);
 float rim=pow(1.-abs(n.z),2.);
 vec3 col=mat.rgb*(vec3(.23,.32,.38)+.93*lit+rim*.19);
 col+=vec3(.11,.28,.29)*pow(max(-dot(l,n),0.),2.);
 col+=vec3(1,.82,.47)*pow(max(dot(n,normalize(l+vec3(0,0,1))),0.),18.)*.53;
 col+=pow(max(dot(n,-normalize(cam)),0.),2.)*mix(vec3(.14,.52,.6),vec3(.99,.46,.12),heat)*power;
 if(mat.a>0.)col=mat.rgb*.11+mix(mat.rgb,vec3(1,.8,.38),heat)*(mat.a*power*1.24);
 pixel=vec4(col.bgr,1.);
}
"""
@lru_cache(None)
def models():
 ctx=gl()
 prog=ctx.program(vertex_shader=VS,fragment_shader=FS)
 shapes=[]
 for j in range(4):
  vbo=ctx.buffer(build(j).tobytes());shapes.append(ctx.vertex_array(prog,[(vbo,'3f 4f','xyz','colour')]))
 return prog,shapes
@lru_cache(None)
def fbo(n):return gl().simple_framebuffer((n,n),components=4)
def station(c,t,x,y,r,turn=0,power=1,heat=0):
 ctx=gl();pr,shapes=models()
 w=768 if r<270 else 1140 if r<437 else 1536
 buf=fbo(w);buf.use();ctx.viewport=(0,0,w,w);buf.clear();ctx.enable_only(mg.DEPTH_TEST)
 ctx.depth_func='<';pr['power']=power;pr['heat']=heat
 for i,vao in enumerate(shapes):
  spin=(.042,-.12,.094,-.23)[i]*t
  pivot=(0,.26,.72,-.44)[i]
  bank=turn+(.0,.28,-.53,.65)[i]*sin(t*.61+i)
  R=rz(pivot)@ry(bank)@rz(spin)
  pr['R'].write(np.asarray(R.T,dtype='f').tobytes());vao.render()
 ctx.enable_only(0)
 img=s.Image.frombytes(buf.read(components=4),buf.size,s.kBGRA_8888_ColorType,s.kPremul_AlphaType,copy=True)
 rr=r*1.33
 blit(c,img,x-rr,y-rr,rr*2)
if __name__=='__main__':
 test(lambda c:(wash(c,0x11334c),station(c,12,800,450,370,-.53,1,0)),'station.jpg',1100)
