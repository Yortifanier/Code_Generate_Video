"""Surface materials baked with GLSL. Earth coastlines: Natural Earth, 1:110m."""
from context import gl
import moderngl as m
from ink import *
import json
from PIL import Image,ImageDraw
from pathlib import Path
def coast():
 im=Image.new('L',(4096,2048))
 d=ImageDraw.Draw(im)
 for f in json.loads(Path('land.geojson').read_text())['features']:
  for i,p in enumerate(f['geometry']['coordinates']):
   d.polygon([((x+180)*4096/360,(90-y)*2048/180) for x,y in p],fill=255 if not i else 0)
 return im.tobytes()
VERT="""#version 330 core
out vec2 P;
void main(){
 vec2 v=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2))*2.-1.;
 gl_Position=vec4(v,0.,1.);
 P=v*1.01;
}
"""
FRAG="""#version 330 core
uniform sampler2D land;
uniform sampler2D grain;
uniform int kind;
uniform float spin;
in vec2 P;
out vec4 pixel;
float sat(float a){return clamp(a,0.,1.);}
float N(vec2 st){return texture(grain,st/256.).x;}
float fbm(vec2 st,float h,int n){
 float z=0.,f=1.;
 for(int j=0;j<n;j++){
  z+=N(st)*f;
  st=mat2(.8,-.6,.6,.8)*st*2.05+vec2(11.3,79.4);
  f*=h;
 }
 return z;
}
void main(){
 float x=P.x,y=P.y,r=length(P);
 if(r>1.002){pixel=vec4(0);return;}
 float z=sqrt(sat(1.-r*r));
 vec2 uv=P/(.45+z);
 float a=fbm(uv*3.4,.56,7);
 float b=fbm(uv*8.4+271.3,.54,6);
 float f=fbm((uv+vec2(a*.075,b*.04))*8.4+52.,.61,7);
 float g=fbm((uv+vec2(.04*b,.03*f))*18.+75.7,.6,6);
 vec3 col=vec3(0.);
 if(kind==0){
  col=vec3(237,82,39)+(.5*f+.8*b+.54*g)*vec3(15,38,21);
  col+=(.6+.3*a+.3*g+.2*f)*vec3(42,55,17);
  col+=exp(-abs(f)*3.8)*vec3(27,57,27);
  col+=pow(r,7.)*vec3(83,110,104)+z*z*vec3(3,14,37);
 }else if(kind==1){
  float k=sat(-.72*x-.61*y-.32*z+.032*f);
  float cracks=exp(-abs(fbm((uv+vec2(.012*f,.01*a))*4.7+124.,.39,5))*32.);
  float dust=sat(.44+a*.15+.35*f+.12*g);
  col=vec3(6,15,30)+sat((-x-y)*.38+.034*f+.21*dust)*vec3(4,21,31);
  col+=pow(k,.45)*vec3(18,92,139);
  col+=pow(sat(k*.91+.08*b),.6)*dust*vec3(174,137,86);
  col+=pow(sat(k*.76+.07*f),.55)*sat(1.9*b-1.+.43*g)*vec3(79,75,62);
  col+=(cracks+.15*exp(-abs(f)*8.))*(.1+sat(a*.8+.22))*(1.-k)*vec3(24,132,160);
  float sh=y+.34*x+.255*z;
  col*=1.-.42*(sat((sh-.29)*73.)*sat((.52-sh)*70.)+.6*sat((sh-.55)*80.)*sat((.58-sh)*100.));
  col+=pow(1.-z,2.5)*sat(-.8*x-.56*y+.43)*vec3(27,132,221);
  col+=pow(1.-z,9.)*sat(-.67*x-.47*y+.52)*vec3(206,218,228);
  col+=exp(-z*5.)*sat(.6+.6*x+.6*y)*vec3(13,58,86);
 }else{
  float Y=y*.94-z*.34117;
  float Z=z*.94+y*.34117;
  vec2 ll=vec2(atan(x,Z)/6.2831853+spin,asin(clamp(Y,-.999999,.999999))/3.1415926+.5);
  float solid=texture(land,ll).x;
  float day=sat(.58-.86*x-.81*y-.21*z);
  float k=sat(-.86*x-.81*y+.15*z);
  vec3 dirt=mix(vec3(39,103,86),vec3(213,188,131),sat(.5+a*.54+g*.12+f*.26));
  vec3 ocean=vec3(12,53,130)+b*vec3(2,6,11)+vec3(75,98,105)*pow(k,9.)*.54;
  float clouds=sat((f*.71+.32*b+g*.24+.12*a-.21)*1.27);
  col=mix(ocean,dirt,solid);
  col=mix(col,vec3(225,242,255),sat((abs(Y)-.85)*11.+.42*b));
  col=mix(col,vec3(226,238,255),clouds);
  col*=vec3(.025,.047,.113)+day*vec3(1.1,1.,.91);
  col+=vec3(6,14,23);
  col+=pow(1.-z,1.9)*(.4+k)*vec3(61,107,164);
  col+=pow(1.-z,8.)*(.26+k)*vec3(118,183,243);
  col+=solid*sat(-f)*pow(sat(N(uv*300.)),6.)*pow(1.-day,6.)*vec3(255,172,93);
 }
 col+=N(P*1500.)*2.;
 float alpha=sat((1.-r)*740.+.5);pixel=vec4(alpha*col.bgr/255.,alpha);
}
"""
@lru_cache(None)
def orb(kind,spin=.79):
 ctx=gl()
 program=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
 vao=ctx.vertex_array(program,[])
 grain=ctx.texture((256,256),1,np.random.default_rng(61).standard_normal((256,256),dtype='f').tobytes(),dtype='f4')
 mask=ctx.texture((4096,2048),1,coast())
 grain.filter=(m.LINEAR,m.LINEAR);mask.filter=(m.LINEAR,m.LINEAR)
 size=1880
 buf=ctx.simple_framebuffer((size,size),components=4)
 buf.use();ctx.viewport=(0,0,size,size);ctx.enable_only(0)
 grain.use(0);mask.use(1)
 program['grain']=0;program['land']=1;program['kind']=kind;program['spin']=spin
 vao.render(vertices=3)
 rgba=buf.read(components=4)
 for obj in (program,vao,grain,mask,buf):obj.release()
 return s.Image.frombytes(rgba,(size,size),s.kBGRA_8888_ColorType,s.kPremul_AlphaType,copy=True)
def earth(c,x,y,r,angle=-15):
 c.save();c.translate(x,y);c.rotate(angle)
 circ(c,0,0,1.3*r,rad(0,0,1.3*r,[(ICE,0),(0x2889ff,.8),(0x287bfc,.21),(0x285bcc,0)],[0,.767,.821,1]),.84,0,ADD)
 blit(c,orb(2),-1.01*r,-1.01*r,r*2.02)
 c.restore()
