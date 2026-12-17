// HELIOGRAPH | analytic secondary camera for the Blender timeline
// g++ -std=c++17 -O3 -march=native prism.cpp -o build/prism
#include <cmath>
#include <iostream>
#include <vector>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <algorithm>
#include <fstream>
#include <random>
using namespace std;
constexpr int W=1280,H=720,M=68,S=W*H;
constexpr float tau=6.28318530718f;
float sat(float x){return clamp(x,0.f,1.f);}
float sq(float x){return x*x;}
float mix(float a,float b,float w){return a+(b-a)*w;}
float sm(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
float fract(float x){return x-floorf(x);}
struct V{
 float x=0,y=0,z=0;
 V operator+(V p)const{return {x+p.x,y+p.y,z+p.z};}
 V operator-(V p)const{return {x-p.x,y-p.y,z-p.z};}
 V operator*(float w)const{return {x*w,y*w,z*w};}
 V operator*(V p)const{return {x*p.x,y*p.y,z*p.z};}
 V operator/(float w)const{return *this*(1/w);}
 V& operator+=(V p){return *this=*this+p;}
 float dot(V p) const{return p.x*x+p.y*y+p.z*z;}
 float len() const{return sqrtf(dot(*this));}
 V unit()const{return *this/len();}
};
istream& operator>>(istream& s,V &v){return s>>v.x>>v.y>>v.z;}
V mix(V a,V b,float t){return a+(b-a)*t;}
V amber{1,.45,.145},ice{.22,.61,1.14},fire{1,.21,.04},white{1,.986,.925};
struct Tex{
 unsigned char *data;
 int w,h;
 void load(string name,int size=1024) {
   w=size*2;h=size;
   data=new unsigned char[w*h*4];
   if(!ifstream("build/"+name+".rgba",ios::binary).read((char*)data,4*w*h))throw runtime_error(name);
 }
 V uv(float u,float v,float *alpha=nullptr)const{
   float a=fract(u)*w,b=sat(v)*(h-1.001f);
   int i=min(w-1,int(a)),j=min(h-2,int(b));
   float f=a-i,g=b-j;
   auto l=data+(j*w+i)*4, r=data+(j*w+((i+1)&(w-1)))*4;
   auto channel=[&](int k){return mix(mix(l[k],r[k],f),mix(l[4*w+k],r[4*w+k],f),g)*(1/255.f);};
   if(alpha)*alpha=channel(3);
   return {channel(0),channel(1),channel(2)};
 }
}sun,earth,saturn,jupiter,flow,stars;
struct Body{
 int kind;
 V p,size;
 float spin,q;
 V inv,eye;
 float c;
};
struct Camera{
 int frame,shot,nb;
 float t,f;
 V o,right,up,back,light;
 Body b[12];
 bool read(istream& s){
   if(!(s>>frame>>shot>>t>>o>>right>>up>>back>>f>>light>>nb))return false;
   light=light.unit();
   for(int i=0;i<nb;i++){
     auto& a=b[i];
     s>>a.kind>>a.p>>a.size>>a.spin>>a.q;
     a.inv={1/a.size.x,1/a.size.y,1/a.size.z};
     a.eye=(o-a.p)*a.inv;a.c=a.eye.dot(a.eye)-1;
   }
   return true;
 }
}cam;
V frame[S];float Z[S]; unsigned char bytes[3*S];
float radial(float x,float w){return 1/(1+sq(x/w));}
float ringMask(float a){
 if(a<1.22||a>2.32)return 0;
 float d=sm(1.22,1.26,a)*sm(2.32,2.30,a);
 d*=1-.89*sm(.037,.029,abs(a-1.998f));
 d*=1-.5*sm(.009,.001,abs(a-2.215f));
 d*=1-.67*sm(.013,.006,abs(a-1.49f));
 d*=.37+.52*sm(1.42,1.59,a)+.1*sinf(99*a+.81*sinf(a*312))+.085*sinf(216*a+sin(96*a)*4)+.064*sinf(422*a);
 return sat(d);
}
V bodyShade(const Body& b,V d,V p,float delta){
 int k=b.kind;
 float q=b.q;
 V n=(p*b.inv).unit();
 float u=atan2f(p.y,p.x)/tau+.5f-b.spin/tau,v=.5f-asinf(clamp(p.z,-1.f,1.f))/3.141593f;
 float r=sqrtf(p.x*p.x+p.y*p.y);
 float t=cam.t;
 V L=cam.shot==3&&k?(b.p*-1).unit():cam.light;
 float nd=clamp(-d.dot(n),0.f,1.f), nl=L.dot(n);
 float fres=sq(1-nd);
 float val=sqrtf(sat((nl+.065f)*.94f));
 V out;
 float a=0;
 float bend=sm(.04,.92,q);
 if(bend>0){
   auto w=flow.uv(u-q*.06,v+.01*t);
   u+=bend*(.052*w.y+.12*r*r);
   v+=bend*(.035*(w.x-.5)+.013*sinf(128*r+5*w.z+q*13));
 }
 if(k==0){
    float w=flow.uv(u+.051*t,v).x;
    auto s=sun.uv(u+.007*w,v+.008*w,&a);
    float rad=sm(.96,1,r);
    out=V{1.4f*s.x,1.19f*s.y,.64f*s.z}*(.78+.35*nd+.047*sinf(18*w+t*4))+fire*((.46+.6*a)*rad);
    out+=amber*(1.33*sm(.68,.96,s.y));
 }else if(k==1){
    auto c=earth.uv(u,v,&a);
    float atm=powf(1-nd,3.f);
    out=c*(val*1.09+.032)+amber*(a*sm(.2,-.19,nl)*2.2);
    out+=ice*((.94*atm+.17*fres)*sm(-.49,.6,nl));
    float spec=sat(n.dot((L-d).unit()));
    out+=white*(powf(spec,78)*sm(.47,.11,c.x)*.66);
    out+=V{.54,.19,.04}*(.5*atm*radial(nl,.14));
    out+=V{.009,.019,.04}*(.6+.4*nd);
 }else if(k==2){
    float ds=-p.z/L.z*(b.size.z/b.size.x);
    float dark=ds>0?ringMask(hypotf(p.x+L.x*ds,p.y+L.y*ds)):0;
    out=saturn.uv(u,v)*(.058+val*(1-.88*dark));
    out+=amber*(fres*.86*sm(-.38,.6,nl))+ice*(fres*.118);
 }else{
    V cols[]={{},{},{},{},{.37,.33,.27},{.96,.71,.32},{.85,.33,.13},{.38,.83,.91},{.12,.42,.87},{.58,.54,.49}};
    out=k==3?jupiter.uv(u,v):cols[k]*(.25+1.21*flow.uv(u,v).y);
    out=out*(.09+val)+white*(fres*.19);
 }
 if(bend>0){
    auto g=flow.uv(u,v);
    float bands=.5+.5*sinf(127*r+8*g.x+32*q);
    V flat=(k==1?earth.uv(u,v):k==2?saturn.uv(u,v):out);
    float z=cam.shot==3?.38:.88;
    out=mix(out,flat*(.68+bands*.31),bend*z);
    out+=mix(ice,amber,sm(.2,.93,r))*(bend*(.13*bands*g.y+.13*radial(1-r,.037)));
    out+=amber*(max(0.f,1-abs(1-r)*65)*bend*.9);
    float wave=cam.shot==3?0:radial(r-(1.11-1.27*q),.009);
    out+=white*(wave*(g.z+g.x)*1.1);
 }
 return out;
}
V trace(V d,float &depth){
 const auto &C=cam;
 float t=C.t;
 float D=1e6;
 int hit=-1;V P;
 // Double precision near an edge-on plate avoids subtracting nearly equal discriminants.
 for(int i=0;i<C.nb;i++){
    auto &a=C.b[i];
    V dr=d*a.inv;
    float s;
    if(a.size.z<a.size.x*.09f){
       // start the ray in the equatorial plane
       float z=-a.eye.z/dr.z;
       if(z<0)continue;
       V p{a.eye.x+z*dr.x,a.eye.y+z*dr.y,0};
       float A=dr.dot(dr),B=dr.dot(p),det=B*B-A*(p.dot(p)-1);
       if(det<=0)continue;
       float dz=(-B-sqrtf(det))/A;
       s=z+dz;
       if(s>0&&s<D){D=s;hit=i;P=p+dr*dz;}
    } else{
       float A=dr.dot(dr),B=dr.dot(a.eye),det=B*B-A*a.c;
       if(det<=0)continue;
       s=(-B-sqrtf(det))/A;
       if(s>0&&s<D){D=s;hit=i;P=a.eye+dr*s;}
    }
 }
 depth=D;
 V col;
 if(hit>=0)col=bodyShade(C.b[hit],d,P,D);
 else {
    float sx=atan2f(d.y,d.x)/tau+.5f,sy=.5f-asinf(d.z)*2/tau;
    col=stars.uv(sx,sy)*.93f;
 }
 // Equatorial projection, shadows cast across ice and stretched tidal strata
 if(abs(d.z)>.000001f){
   float plane=-C.o.z/d.z;
   if(plane>0&&plane<D){
     V point=C.o+d*plane;
     float rho=hypotf(point.x,point.y);
     for(int i=0;i<C.nb;i++){
       auto &a=C.b[i];
       V p=(point-a.p)/a.size.x;
       float r=hypotf(p.x,p.y);
       if(a.kind==2&&r>=1.22&&r<=2.32){
          V l=C.shot==3?(a.p*-1).unit():C.light;
          float s=-p.dot(l),k=(p+l*s).len();
          float irr=s>0?1-.89f*sm(1,.94,k)*(1-sm(.63,.997,a.q)):1;
          float mask=ringMask(r);
          col=mix(col,V{.98,.82,.61}*(irr*(.47+.58*mask)),mask);
       }
       if(a.q<=.001||r<.96||r>4+a.q*2)continue;
       float collapse=sm(.005,.82,a.q);
       if(C.shot==3&&rho>1)collapse*=.79;
       float u=atan2f(p.y,p.x)/tau;
       float spin=u+a.q*.18f-r*.2f+.016*t;
       auto warp=flow.uv(spin,r*.23f);
       auto e=flow.uv(spin*.5-.18*r,r*.18+.02*warp.x);
       float stretch=warp.x*1.7+e.y;
       float wr=r+.086*stretch+.03*warp.z;
       float ribbons=sq(sm(.42,.95,e.x))*sm(.1,.8,warp.y);
       float edge=sat(1-(r-.93)/(3.33f*a.q+.1f));
       float strands=.5+.5*sinf(wr*162+6*e.z);
       float band=radial(r-1.01f,.012)+.61*radial(r-(1+.71*a.q),.006);
       V tint=a.kind==1||a.kind>5?ice:amber;
       col+=mix(tint,white,.23f)*((.57*ribbons+.33*sq(edge)*strands*warp.y)*edge*2.1f*collapse+band*collapse*.91f);
       if(C.shot!=3){
         float rippler=1+.72*a.q+2.6*a.q*a.q;
         col+=(ice*.6+white*.4)*(radial(wr-rippler,.012)*warp.z*collapse);
       }
     }
     if(C.shot==3&&rho<16){
       float w=0;
       for(int i=1;i<C.nb;i++){
         float rr=C.b[i].p.len(),a=rho-rr;
         w+=.23*radial(a,.015)+.041*radial(a,.09);
       }
       col+=mix(amber,ice,.52)*w;
     }
   }
 }
 // Corona approximated by grazing distance to the oblate surface
 auto &a=C.b[0];
 V dir=(d*a.inv).unit();
 float s=-a.eye.dot(dir);
 float r=(a.eye+dir*s).len();
 if(s>0&&r>.96&&hit!=0){
   float l=sat(((a.eye+dir*s).unit().dot(C.light))+.45f);
   float m=abs(1-r);
   if(a.kind==0){
      float phi=atan2f((a.eye.y+dir.y*s),(a.eye.x+dir.x*s))/tau+.5;
      auto fields=flow.uv(phi+sin(m*2)*.04+t*.001,m*.8);
      col+=fire*((.65+fields.y+fields.z)*radial(m,.086)+.37*radial(m,.56));
      col+=amber*((.27+fields.x)*radial(m,.022));
   }
   if(a.kind==1) col+=ice*(l*(radial(m,.009)*.77+.17*radial(m,.035))+.11*radial(m,.009));
   if(a.kind==2) col+=amber*(l*radial(m,.009)*.68);
 }
 return col;
}
void splat(V p,V c,float power=1){
 auto &cam=::cam;V r=p-cam.o;
 float z=-r.dot(cam.back);
 if(z<=.01)return;
 float x=W*(.5+cam.f*r.dot(cam.right)/z);
 float y=H*.5-W*cam.f*r.dot(cam.up)/z;
 if(x<2||y<M||x>=W-2||y>=H-M-2)return;
 int i=int(x)+W*int(y); if(Z[i]<r.len()-.002)return;
 x=fract(x);y=fract(y);c=c*power;
 frame[i]+=c*((1-x)*(1-y));frame[i+1]+=c*(x*(1-y));
 frame[i+W]+=c*((1-x)*y);frame[i+W+1]+=c*(x*y);
}
void ejecta(){
 mt19937 rng(219);
 auto randv=[&](){return float(rng())/4294967296.f;};
 auto &a=cam.b[0];
 float t=cam.t;
 if(a.kind==0&&cam.shot==2){
   // Transient magnetic loops running along the contracting photosphere.
   for(int i=0;i<72;i++){
     float az=tau*randv()+a.spin;
     float lat=(randv()-.5)*2.47;
     float h=.08+.29*randv();
     float age=.5+.5*sin(3*randv()+t*1.45+i);
     float w=.08+randv()*.31;
     for(int strand=0;strand<13;strand++){
        float off=randv()*.03;
        for(int j=0;j<310;j++){
          float k=j/310.f;
          float r=1+h*(.3+.92*age)*sinf(k*3.14159)+off+.008*sinf(k*16+t*5+off*99);
          float l=lat+w*(k-.5)+off+.023*cos(k*9+t);
          float u=az+(k-.5)*.32+off+.034*sinf(k*8+t+lat);
          V p=V{cosf(l)*cosf(u),cosf(l)*sinf(u),sinf(l)}*a.size*r;
          splat(p,amber,(.2+.76f*age)*(.34+.35*randv())*(1-a.q*.85));
        }
     }
   }
 }
 if(a.q<.01)return;
 for(int i=0;i<26000;i++){
   auto &b=cam.b[cam.shot==3?rng()%cam.nb:0];
   float theta=tau*randv()+.19*t;
   float r=(1+2.9f*sq(randv())*a.q);
   float dz=(randv()-.5)*.7*(1-sm(.5,.99,a.q));
   V p=V{cosf(theta)*r,sinf(theta)*r,dz}*b.size+b.p;
   splat(p,mix(amber,white,randv()),.92*sq(randv())*sm(.01,.54,a.q)*(1.5-r*.33));
 }
}
// Energy redistributed by two sensor kernels
V bloom[S],tmp[S];
void soften(int radius,const V *src,V *dst){
 for(int y=0;y<H;y++){
    V acc;
    for(int x=-radius;x<W;x++){
       if(x+radius<W)acc+=src[y*W+x+radius];
       if(x-radius-1>=0)acc+=src[y*W+x-radius-1]*-1;
       if(x>=0)tmp[y*W+x]=acc/(2*radius+1);
    }
 }
 for(int x=0;x<W;x++){
    V acc;
    for(int y=-radius;y<H;y++){
       if(y+radius<H)acc+=tmp[(y+radius)*W+x];
       if(y-radius-1>=0)acc+=tmp[(y-radius-1)*W+x]*-1;
       if(y>=0)dst[y*W+x]=acc/(2*radius+1);
    }
 }
}
void render(){
 // Clear the overscan every frame so previous bloom cannot feed back.
 fill(frame,frame+S,V{});
 auto& c=cam;
 for(int y=M;y<H-M;y++){
    V dir=c.up*((H*.5f-y-.5f)/W)-c.back*c.f;
    for(int x=0;x<W;x++){
       V d=(dir+c.right*((x+.5f)/W-.5f)).unit();
       frame[y*W+x]=trace(d,Z[y*W+x]);
    }
 }
 ejecta();
 for(int i=0;i<S;i++){
   V v=frame[i];bloom[i]=v*sat(.61f*v.x+.78f*v.y+.22f*v.z-.5f);
 }
 soften(4,bloom,bloom);
 for(int i=0;i<S;i++)frame[i]+=bloom[i]*.18;
 soften(23,bloom,bloom);
 float fade=sm(0,19,c.frame)*sm(766,723,c.frame);
 if(c.shot==3)fade*=1-sm(8.07,9.28,c.t);
 for(int y=M;y<H-M;y++)for(int x=0;x<W;x++){
    int i=y*W+x;
    float vg=1-.20f*(sq(x/640.f-1)+sq(y/360.f-1));
    V v=(frame[i]+bloom[i]*.26f)*vg;
    if(c.shot==3){
       float f=sm(7.46,8.95,c.t)*sm(9.42,8.79,c.t);
       v+=mix(white,amber,.35f)*(f*(.9f*radial(y-360,1.15)+.22*radial(y-360,9.f))*sm(610,233,abs(x-640)));
    }
    auto cv=[&](float p){p=max(0.f,p);if(p>.73f)p=.73f+.27f*(p-.73f)/(.27f+p-.73f);return (unsigned char)(255.f*sat(p*fade));};
    bytes[i*3]=cv(v.x);bytes[i*3+1]=cv(v.y);bytes[i*3+2]=cv(v.z);
 }
}
int main(int argc,char**argv){
 sun.load("sun");stars.load("stars",2048);earth.load("earth");saturn.load("titan");jupiter.load("giant");flow.load("flow");
 ifstream s("build/takes.txt");
 int n=0;
 while(cam.read(s)){
   if(argc>1){bool ok=false;for(int a=1;a<argc;a++)if(atoi(argv[a])==cam.frame)ok=true;if(!ok)continue;}
   render();
   if(argc>1){
     FILE *o=fopen(("build/still"+to_string(cam.frame)+".ppm").c_str(),"wb");
     fprintf(o,"P6\n%d %d\n255\n",W,H);
     fwrite(bytes,1,sizeof bytes,o);fclose(o);
   }else if(fwrite(bytes,1,sizeof bytes,stdout)!=sizeof bytes)return 1;
   n++;
   if(n%48==0)cerr<<n<<"/768"<<endl;
 }
 return argc==1&&n!=768;
}
