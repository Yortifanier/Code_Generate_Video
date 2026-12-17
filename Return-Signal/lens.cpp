// Ray projection, layered mattes and optical composite. Screen units = film width.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <string>
using namespace std;
constexpr int W=1280,H=720,B=72;
using V=float __attribute__((vector_size(16)));
using Byte=unsigned char;
using Texel=Byte __attribute__((vector_size(4)));
float sq(float x){return x*x;}
float sat(float x){return min(1.f,max(x,0.f));}
float s(float a,float b,float t){float u=sat((t-a)/(b-a));return u*u*(3-2*u);}
template<typename T> T mix(T x,T y,float a){return x+(y-x)*a;}
struct P{
 float x=0,y=0;
 P operator+(P b)const{return {x+b.x,y+b.y};}
 P operator-(P b)const{return {x-b.x,y-b.y};}
 P operator*(float k)const{return {x*k,y*k};}
 P rot(float c,float d)const{return {x*c-y*d,x*d+y*c};}
 P turn(float a)const{return rot(cosf(a),sinf(a));}
 float len()const{return sqrtf(x*x+y*y);}
};
V rgb(float r,float g,float b){return V{r,g,b,0};}
struct Img{
 vector<Texel> data;int w,h;
 V pix(int i)const{return __builtin_convertvector(data[i],V);}
 V sample(float u,float v)const{
    float x=sat(u)*(w-1.01f),y=sat(v)*(h-1.01f);
    int i=int(x)+int(y)*w;
    return mix(mix(pix(i),pix(i+1),x-int(x)),mix(pix(i+w),pix(i+w+1),x-int(x)),y-int(y));
 }
};
struct Map{
 vector<Img> m;
 Map(string n){
    FILE*f=fopen(("cache/"+n).c_str(),"rb");if(!f){perror(n.c_str());exit(1);}
    int w,h;fread(&w,4,1,f);fread(&h,4,1,f);
    m.emplace_back(Img{vector<Texel>(w*h),w,h});
    if(fread(m[0].data.data(),4,w*h,f)!=size_t(w*h))exit(2);fclose(f);
    while(h>=10 && w>=10){
       auto &prev=m.back();int p=w;w/=2;h/=2;
       Img cur{vector<Texel>(w*h),w,h};
       for(int j=0;j<h;j++)for(int i=0;i<w;i++){
          int k=2*(j*p+i);V t=(prev.pix(k)+prev.pix(k+1)+prev.pix(k+p)+prev.pix(k+p+1))*.25f+.5f;
          cur.data[j*w+i]=__builtin_convertvector(t,Texel);
       }
       m.push_back(move(cur));
    }
 }
 const Img &level(float width)const{return m[clamp(int(log2f(m[0].w/max(1.f,width*W))+.35f),0,int(m.size()-1))];}
};
Map sky("sky"),world("planet"),boat("craft"),bolt("bolt"),panel("panel"),relief("relief"),cloud[4]={"cloud0"s,"cloud1"s,"cloud2"s,"cloud3"s};
V field[H][W];Byte out[H][W][3];
V warm=rgb(255,150,65),cold=rgb(105,187,255);
float t;
template<class Op>void rect(P loc,float w,float h,Op op){
 int j0=max(B,int(H/2+W*(loc.y-h))),j1=min(H-B,int(H/2+W*(loc.y+h))+1);
 int i0=max(0,int(W*(.5f+loc.x-w))),i1=min(W,int(W*(.5f+loc.x+w))+1);
 for(int j=j0;j<j1;j++){
    float y=(j+.5f-H/2)/W-loc.y;
    for(int i=i0;i<i1;i++)op(field[j][i],P{(i+.5f)/W-.5f-loc.x,y});
 }
}
void light(P pos,float w,float h,V color){
 w=max(.00065f,w);h=max(.0006f,h);
 rect(pos,w,h,[&](V&c,P p){
    float q=sq(p.x/w)+sq(p.y/h);
    if(q<1)c+=color*(sq(1-q)/(1+q*34));
 });
}
void sprite(Map&m,P pos,float width,float aspect,float angle,float gain,float alpha=1,bool add=false){
 const Img& tex=m.level(width); float co=cosf(angle)/width,si=sinf(angle)/width;
 rect(pos,width*.72f,width*(.5f*aspect+.55f*fabs(sinf(angle))),[&](V&c,P p){
    P q=p.rot(co,-si);q.y/=aspect;if(abs(q.x)>.5f||abs(q.y)>.5f)return;
    V v=tex.sample(q.x+.5f,q.y+.5f);
    c+=(v*gain-(add?V{}:c))*(v[3]*alpha/255.f);
 });
}
float rnd(int n){unsigned a=n*2654435761u;a^=a>>16;a*=2246822519u;return (a>>8)/16777216.f;}
void backdrop(){
 float e=s(177,251,t),d=s(253,310,t);
 float x=.45f-.075f*e+.04f*d,y=.49f+.06f*e-.11f*d;
 const Img& im=sky.level(1.7f);
 rect({},.5,.3,[&](V&c,P p){c=im.sample(x+p.x*.61f,y+p.y*1.085f)*.82f;});
 P earth={-.54f+.28f*e-.26f*d,.36f+.11f*e-.21f*d};
 sprite(world,earth,.91f,1,-.22f,.96);
 P sun={.46f-.14f*e+.13f*d,-.125f-.045f*e+.07f*d};
 light(sun,.24,.24,rgb(108,60,24));light(sun,.05,.05,rgb(320,221,127));light(sun,.42,.002,rgb(162,99,51));
 light(sun,.009,.009,rgb(1600,1350,980));
}
// Film plane on the convex mirror. A polished surface of revolution has
// radius²=x(1-x)²/4. Differentiate implicitly to recover the reflected ray.
void mirror(P pos,float size,float angle,float mainShift,float side){
 float co=cosf(angle)/size,si=sinf(angle)/size;
 const Img &stars=sky.level(size*.6f),&craft=boat.level(size*.095f),&orb=world.level(size*.55f);
 rect(pos,size*.77f,size*.72f,[&](V& c,P a){
    P b=a.rot(co,-si);float x=b.x+1.f/3,y=b.y;
    if(x<=0||x>=1)return;
    float z2=x*sq(1-x)*.25f-y*y;if(z2<0)return;
    float z=sqrtf(z2),nx=(3*x-1)*(1-x)*.125f;
    float l=1/sqrtf(nx*nx+y*y+z2);nx*=l;float ny=y*l,nz=z*l;
    float u=2*nx*nz,v=2*ny*nz,w=2*nz*nz-1;
    V reflection=stars.sample(.5f+u*.46f,.48f+v*.46f)*1.3f;
    float horizon=v-.20f*u-.46f+.10f*side;
    V albedo=rgb(121,186,240);
    if(horizon>-.14f){
       V planet=orb.sample(.5f+.41f*u,.08f+.86f*horizon);
       reflection=mix(reflection,planet*1.12f,planet[3]*(1.f/255)*sat(1+w));
    }
    if(w>0){
       float px=4.f*u/w+mainShift,py=.99f*v/w;
       int j=roundf(py/.51f);px+=.17f*j;int i=roundf(px/1.32f);
       px-=1.32f*i;py-=.51f*j;
       if(abs(j)<5 && abs(i)<6){
          if(abs(px)<.5f && abs(py)<.178f){
            V b=craft.sample(.5f+px,.5f+py*2.8125f);
            reflection=mix(reflection,b*(1.03f-.058f*(abs(i)+abs(j))),b[3]/255.f);
          }
          reflection+=cold*(.81f*s(.66f,.49f,abs(px))*s(.255f,.15f,abs(py))/(1+275*sq(px+.413f)+260*sq(py-.05f)));
       }
    }
    float sp=sq(u-.68f)+sq(v+.468f)+sq(w-.564f);
    float edge=sq(sq(1-nz));
    float ribbon=1/(1+240*sq(v+.83f-.08f*u));
    c=reflection+albedo*(.063f+.86f*edge+.35f*ribbon+.38f*sq(1-w*w))
        +rgb(285,219,160)*(.017f/(.003f+sp)+.045f/(.025f+sp*6));
 });
 P sun=pos+P{.30f,-.047f}.turn(angle)*size;
 light(sun,.34f*size,.006f*size,rgb(140,115,95));
}
// Logarithmic pull-back. Each plate is registered to its parent at all scales.
float distanceScale(){
 const float keys[][2]={{0,6000},{25,2200},{55,287},{77,61},{100,12},{122,2.12},{145,.56},{162,.249},{181,.099},{200,.046},{222,.018},{240,.009},{260,.003}};
 int i=0;while(t>keys[i+1][0])i++;
 float u=(t-keys[i][0])/(keys[i+1][0]-keys[i][0]);
 return expf(mix(logf(keys[i][1]),logf(keys[i+1][1]),u));
}
void opening(){
 float A=.42f*cosf(.024f*t+.9f)+.26f;
 float sw=distanceScale(),pw=sw*.026f,bw=.064f*pw;
 float f=s(12,54,t),g=s(57,91,t),h=s(103,144,t),k=s(149,182,t);
 P screw=P{-.128f,.08f}*(bw*(1-f))+P{.04f*sinf(.075f*t),.025f*cosf(.091f*t)};
 P plate=screw+P{pw*(.5f-676/3840.f),0}.turn(A-.15f);
 plate=plate*(1-g);
 screw=plate+P{pw*(676/3840.f-.5f),0}.turn(A-.15f);
 P ctr=plate-P{.09688f*sw,-.00868f*sw}.turn(A);
 ctr=ctr*(1-h);
 plate=ctr+P{.09688f*sw,-.00868f*sw}.turn(A);
 screw=plate+P{pw*(676/3840.f-.5f),0}.turn(A-.15f);
 P anchor=mix(ctr,P{-.10f,.012f},k);
 float shift=s(164,207,t)*.28f;
 if(t>142)backdrop();
 if(t>108)mirror(anchor,sw*10.4f,A,shift,k);
 if(t<154&&t>76){
    if(t<=108)rect({},.5,.3,[](V&c,P){c=rgb(12,18,22);});
    sprite(boat,ctr,sw,1/2.8125f,A,1,1-s(135,154,t));
    P nozzle=ctr+P{-.416f,.05f}.turn(A)*sw;
    light(nozzle,sw*.19f,sw*.106f,cold*(.43f*(1-s(135,154,t))));
 }
 if(t<155 && t>28)sprite(panel,plate,pw,.5f,A-.15f,1,1-s(132,155,t));
 if(t<86){
    float co=cosf(A-.15f)/bw,si=sinf(A-.15f)/bw;
    const Img& tex=bolt.level(bw);const Img& heights=relief.level(bw);
    float tilt=.023f*cosf(t*.071f)*(1-s(12,49,t));
    rect(screw,bw*.62f,bw*.62f,[&](V& c,P p){
       P d=p.rot(co,-si);float r2=sq(d.x)+sq(d.y);if(r2>.207f)return;
       if(t<49)d.x+=tilt*(heights.sample(d.x+.5f,d.y+.5f)[0]/255-.46f);
       V lit=tex.sample(d.x+.5f,d.y+.5f);
       c=mix(c,lit,s(.203f,.136f,r2)*(1-s(62,86,t)));
    });
 }
 if(t<115){
    float l=.77f*sinf(t*.066f-.91f),fade=1-s(82,115,t);
    rect({},.5,.24,[&](V&c,P p){
       float q=p.x+p.y*.53f-l;float gl=.13f/(.06f+q*q);
       c=c*(1+fade*(.26f*gl-.42f*s(.15f,.62f,q)))+rgb(9,6,3)*(gl*fade);
    });
    for(int i=0;i<240;i++){
       float speed=rnd(3*i+1);
       P a={fmodf(rnd(3*i)+t*(speed*.002f+.0006f),1.1f)-.55f,
            fmodf(rnd(3*i+2)+t*.004f,.5f)-.25f};
       float r=.001f+sq(speed)*.008f;
       light(a,r,r,rgb(116,103,89)*(fade*(.11f+.47f*sq(sinf(t*.13f+i)))));
    }
 }
}
P dock(int r,int j){return {j-4.5f+.14f*(r-3.5f),.596f*(r-3.5f)};}
P path(float time){
 if(time<253)return dock(0,0)+P{(time-253)*2,0};
 if(time>=296)return dock(7,0)+P{(296-time)*2.12f,(time-296)*.15f};
 int r=int((time-253)/5.5f);
 float dt=time-253-r*5.5f,sign=r%2?-1:1;
 P start=dock(r,r%2?9:0),end=dock(r,r%2?0:9);
 if(dt<=4.5f)return start+P{dt*sign*2,0};
 P turn=end+P{sign*.84f,.18f};
 return dt<=5?mix(end,turn,(dt-4.5f)*2):mix(turn,dock(r+1,r%2?0:9),(dt-5)*2);
}
void wreck(P pos,float size,float age,int n,float angle){
 float a=age;V flame=warm;
 float brightness=1/(1+a*3);
 for(int i=0;i<5;i++){
    float d=i*.065f;if(a<d)continue;
    float k=a-d,frac=powf(k+.01f,.57f);
    float width=size*(.29f+frac*.85f);
    P v=P{(rnd(n+i*109)-.5f)*.64f,(rnd(n+i*31)-.5f)*.21f}.turn(angle);
    sprite(cloud[(n+i)%4],pos+v*(size*(1+.6f*k)),width,.85f,
      rnd(n+i)*6.28f-.05f*k,2.9f*expf(-k*1.65f)+.064f,s(8,1,k)*.74f);
 }
 light(pos,size*1.42f,size*.97f,flame*(2.65f*sq(brightness)));
 light(pos,size*2.5f,.002f+size*.018f,rgb(290,226,146)*expf(-a*5));
 light(pos,size*.51f,size*.36f,rgb(870,736,540)*expf(-a*4));
 for(int i=0;i<86;i++){
    float seed=n*127+i;
    P vel=P{1.4f*rnd(seed),0}.turn(rnd(seed+817)*6.283f);
    vel.y*=.58f;vel=vel.turn(angle);
    P loc=pos+vel*(size*(a+.07f));
    if(abs(loc.x)>.53||abs(loc.y)>.247)continue;
    float br=rnd(seed+12477);
    if(br>.94f && a<3){
       float w=size*(.016f+.036f*rnd(seed+1309));
       sprite(boat,loc,w,.84f,a*(seed-int(seed/4)*4+1),.52f,s(3,1,a));
    }else{
       V c=mix(warm,cold,.6f*rnd(seed+204))*((.6f+br*3.4f)*expf(-a*1.15f));
       for(int l=0;l<4;l++)light(loc-vel*(size*.008f*l),.0009f+br*.001f,.0015f,c*(1-.21f*l));
    }
 }
}
void fleet(){
 float e=s(194,240,t),d=s(241,252,t),z=s(294,312,t);
 float chase=s(252,261,t)*(1-s(269,291,t));
 float ang=mix(-.135f,.045f,e)-.24f*chase+.14f*z;
 float span=.067f+.165f*(1-e)+.128f*chase-.016f*z;
 P look=path(min(t,296.f));
 P center=mix(P{-1.72f,-.04f},P{-.096f,0},e)+P{.10f,-.06f}*d;
 center=mix(center,look.turn(ang)*(-span),chase*.93f)+P{-.08f,.015f}*z;
 auto project=[&](P p){return center+p.turn(ang)*(span/(1-p.y*.048f));};
 if(t>=200)backdrop();
 for(int r=0;r<8;r++)for(int j=0;j<10;j++){
    P p=dock(r,j);P a=project(p);
    float sz=span*.79f/(1-p.y*.048f);
    if(abs(a.x)>.5f+sz || abs(a.y)>.23f+sz)continue;
    float age=t-(253+5.5f*r+.5f*(r%2?9-j:j));
    if(age<=.21f){
       sprite(boat,a,sz,.3556f,ang,.78f+.033f*r,1-s(0,.21f,age));
       P engines=a+P{-.415f,.047f}.turn(ang)*sz;
       float ignite=.33f+.58f*s(221,228,t)+.54f*s(224+2*r,226+2*r,t);
       light(engines,sz*.21f,sz*.15f,cold*ignite);
       light(engines,sz*.36f,.001f,cold*(.47f*ignite));
    }
 }
 for(int r=0;r<8;r++)for(int j=0;j<10;j++){
    float age=t-(253+5.5f*r+.5f*(r%2?9-j:j));
    if(age<0||age>7.8f)continue;
    P p=dock(r,j);wreck(project(p),span*.8f/(1-p.y*.048f),age,r*10+j,ang);
 }
 if(t>=200){
    float start=s(200,234,t),dash=s(248.6f,252.4f,t);
    P a=mix(P{-.10f,.012f},P{.27f,.027f},start);
    float tilt=mix(.42f*cosf(.024f*200+.9f)+.26f,-.14f,start)+.064f*s(231,248,t);
    float width=.4784f*expf(-.036f*(t-200))+.035f*s(213,249,t);
    P kink={.398f,-.172f};
    if(t>=248.6f){
       P end=project(path(252.4f));
       a=t<249.4f?mix(a,kink,(t-248.6f)/.8f):mix(kink,end,(t-249.4f)/3);
       tilt=t<249.4f?2.13f:-.02f;
       width=mix(width,span*.24f,dash);
    }
    if(t>=252.4f){
       a=project(path(t));
       P v=path(t+.002f)-path(t);tilt=atan2f(-v.y,-v.x)+ang;
       width=span*.24f;
    }
    if(t>252.4f&&t<302)for(int i=0;i<128;i++){
       P prev=project(path(t-i*.008f));
       float val=sq(1-i/128.f);
       light(prev,.004f,.0024f,rgb(43,133,240)*val);
    }
    if(abs(a.x)<1){
       mirror(a,width,tilt,.28f,1);
       float q=.6f+.3f*cosf(t*1.51f);
       light(a,width*.61f,width*.54f,cold*(dash*1.87f));
       light(a,width*.32f,width*.12f,rgb(344,320,278)*dash);
       light(a,width*1.15f,.0014f,cold*(q*dash));
    }
 }
}
void frame(){
 if(t<200)opening();
 if(t>=194)fleet();
 float fade=s(0,3,t)*s(311,305,t);
 rect({},.5,.25,[&](V &v,P p){
    float falloff=(1-.98f*(sq(p.x)+sq(p.y)*1.9f))*fade;
    v=v*falloff;
 });
 for(int j=B;j<H-B;j++)for(int i=0;i<W;i++)
    for(int k=0;k<3;k++)out[j][i][k]=clamp(int(field[j][i][k]+.5f),0,255);
 fwrite(out,1,sizeof out,stdout);
}
int main(int argc,char**argv){
 int start=argc>1?atoi(argv[1]):0,end=argc>2?atoi(argv[2]):312*24,step=argc>3?atoi(argv[3]):1;
 for(int f=start;f<end;f+=step){
    t=f/24.f;frame();if(f%240==0)fprintf(stderr,"time %.2f\n",t);
 }
}
