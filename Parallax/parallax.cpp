// House of Parallax • bespoke 2.37:1 CPU plate renderer
// Blender mesh cache -> perspective raster pass -> spectral effects + bloom -> RGB24
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <random>
using namespace std;
constexpr int W=1280,H=540,N=W*H, BW=W/4,BH=H/4;
constexpr float pi=3.141592654f;
float sq(float x){return x*x;}
float sat(float x){return clamp(x,0.f,1.f);}
float sm(float a,float b,float x){float y=sat((x-a)/(b-a));return y*y*(3-2*y);}
float frag(float x){return x-floorf(x);}
float bell(float x){return 1/sq(1+x*x);}
float e(float x){return 1/(1+x+x*x*.5f);}
template<class T>T mix(T a,T b,float t){return a+(b-a)*t;}
struct V{
 float x=0,y=0,z=0;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator/(float a)const{return *this*(1/a);}
 void operator+=(V a){*this=*this+a;}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 float len()const{return sqrtf(dot(*this));}
 V norm()const{return *this/max(.00001f,len());}
 V rot(int i, float a)const{ float c=cosf(a),s=sinf(a);return i==0?V{x,y*c-z*s,y*s+z*c}:i==1?V{x*c+z*s,y,z*c-x*s}:V{x*c-y*s,x*s+y*c,z}; }
};
V white{1,1,1},blue{.13,.67,1},gold{1,.48,.133},ice{.5,.88,1},red{1,.22,.04};
struct Axes{
 V x,y,z;
 Axes(V a): x(V{1,0,0}.rot(0,a.x).rot(1,a.y).rot(2,a.z)),y(V{0,1,0}.rot(0,a.x).rot(1,a.y).rot(2,a.z)),z(V{0,0,1}.rot(0,a.x).rot(1,a.y).rot(2,a.z)){}
 V operator()(V v)const{return x*v.x+y*v.y+z*v.z;}
};
int seed;
float R(){seed=(uint32_t)seed*1664525u+1013904223u;return uint32_t(seed)/4294967296.f;}
V pixels[N],bloom[BW*BH],temp[BW*BH];
int pass=0; unsigned char building[N]; float depth[N];unsigned char rgb[N*3];
struct RGBA{unsigned char a,b,c,d;};
RGBA atlas[2048*2048];
RGBA tex(float x,float y){return atlas[(((int)(y+32768)&2047)<<11)+((int)(x+32768)&2047)];}
float noise(float x,float y){
 int u=int(x+32768),v=int(y+32768);
 float i=(x+32768)-u,j=(y+32768)-v;
 auto n=[](int a,int b)->float{return atlas[(a&2047)+((b&2047)<<11)].a*(1.f/255);};
 return mix(mix(n(u,v),n(u+1,v),i),mix(n(u,v+1),n(u+1,v+1),i),j);
}
void add(int x,int y,V c){ if(unsigned(x)<W&&unsigned(y)<H)pixels[y*W+x]+=c; }
void dot(float x,float y,V c){
 int u=floorf(x),v=floorf(y);
 float i=x-u,j=y-v;
 add(u,v,c*((1-i)*(1-j)));add(u+1,v,c*(i*(1-j)));
 add(u,v+1,c*((1-i)*j));add(u+1,v+1,c*(i*j));
}
void streak(V a,V b,V c,float taper=1){
 V d=b-a;int steps=1+int(max(abs(d.x),abs(d.y)));if(steps>8000)return;
 for(int i=0;i<steps;i++){float t=float(i)/steps;V p=a+d*t;dot(p.x,p.y,c*mix(1.f,taper,t));}
}
void glow(float x,float y,float sx,float sy,V c){
 int x0=max(0,int(x-6*sx)),x1=min(W-1,int(x+6*sx)),y0=max(0,int(y-6*sy)),y1=min(H-1,int(y+6*sy));
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
     float f=1+sq((i-x)/sx)+sq((j-y)/sy);
     pixels[j*W+i]+=c*(1/(f*f));
 }
}
void flare(float x,float y,float scale,V col){
 glow(x,y,scale*84,scale*39,col*.13f);glow(x,y,scale*21,scale*17,col*.92f);glow(x,y,scale*4,scale*4,col*4);
 glow(x,y,scale*270,1.8f,col*.17f);glow(x,y+4,scale*290,.71f,blue*col*.22f);
}
struct Face{int a,b,c,m;};
struct Mesh{
 vector<V> v;
 vector<Face> f;
 void read(FILE *s){
  int n,m;fread(&n,4,1,s);fread(&m,4,1,s);v.resize(n);f.resize(m);
  fread(v.data(),12,n,s);fread(f.data(),16,m,s);
 }
} models[6];
V cam,camdir,up,right;float lens=790,tm;
V project(V p){
 p=p-cam;float z=p.dot(camdir);
 return {640+lens*p.dot(right)/z,270-lens*p.dot(up)/z,1/z};
}
float wc(int x,int y,V a,V b){return (x-a.x)*(b.y-a.y)-(y-a.y)*(b.x-a.x);}
void raster(V a,V b,V c,V color){
 float x0=min({a.x,b.x,c.x}),x1=max({a.x,b.x,c.x}),y0=min({a.y,b.y,c.y}),y1=max({a.y,b.y,c.y});
 if(x0>=W||x1<0||y0>=H||y1<0||a.z<=0||b.z<=0||c.z<=0)return;
 int l=max(int(ceilf(x0)),0),r=min(int(x1),W-1);
 int u=max(int(ceilf(y0)),0),d=min(int(y1),H-1);
 if(l>r||u>d)return;
 float det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
 if(abs(det)<.001f)return;
 float bx=(c.y-a.y)/det,by=(a.x-c.x)/det,cx=(a.y-b.y)/det,cy=(b.x-a.x)/det;
 for(int y=u;y<=d;y++){
    float fb=by*(y-a.y),fc=cy*(y-a.y);
    for(int x=l;x<=r;x++){
        float j=bx*(x-a.x)+fb,k=cx*(x-a.x)+fc;
        if(j<-.0001||k<-.0001||j+k>1.0001)continue;
        float z=a.z+j*(b.z-a.z)+k*(c.z-a.z);
        int ix=y*W+x;
        if(z>depth[ix]){depth[ix]=z;pixels[ix]=color;building[ix]=(pass==0);}
    }
 }
}
float shine(float v,int n){v=sat(v);for(int i=0;i<n;i++)v*=v;return v;}
V sun=V{-.68,.69,.195}.norm();
V fog{.345,.305,.289};
void object(int index,V pos,V angle,float scale,bool reflected=false,float op=1){
 pass=index; static vector<V> verts,pr;
 const Mesh &G=models[index];
 int nv=G.v.size();verts.resize(nv);pr.resize(nv);
 Axes rot(angle);
 for(int i=0;i<nv;i++){
    V p=rot(G.v[i])*scale+pos;
    if(index==1)p.z*=.4f;
    if(reflected)p.z=245-p.z;
    verts[i]=p;pr[i]=project(p);
 }
 V palette[]={{.066,.075,.093},{.42,.239,.121},{.76,.68,.55},{.076,.156,.226},{.45,.59,.68},
    {2,1,.33},{.28,1.8,3.6},{.29,.225,.198},{.78,.72,.69}};
 for(auto [ia,ib,ic,m]:G.f){
    V a=pr[ia],b=pr[ib],c=pr[ic];
    if(min({a.x,b.x,c.x})>W||max({a.x,b.x,c.x})<0||min({a.y,b.y,c.y})>H||max({a.y,b.y,c.y})<0)continue;
    V va=verts[ia],vb=verts[ib],vc=verts[ic];
    V center=(va+vb+vc)*(1.f/3),v=(cam-center).norm();
    V n=(vb-va).cross(vc-va).norm();
    if(v.dot(n)<0)n=n*(-1);
    V L=sun;if(reflected)L.z*=-1;
    float direct=sat(n.dot(L)),ndv=n.dot(v);
    float alt=reflected?245-center.z:center.z;
    float ao=.34f+.66f*sm(0,120,alt);
    V base=palette[m];
    V col=(base*(V{.14,.23,.317}*(.52+.5*abs(n.z))+V{1,.642,.321}*(direct*1.18)))*ao;
    V ref=n*(2*ndv)-v;
    float spec=shine(ref.dot(L),m==7?4:6);
    col+=V{1,.674,.344}*(spec*(m==7?.1:1.9)*ao);
    col+=V{.23,.39,.63}*(shine(1-ndv,2)*.32);
    if(m==5||m==6)col=base*(index==3?1.2:.86);
    if(index==3||index==4){
       float line=ref.z+.2f*sinf(ref.x*9.2+ref.y*7.1);
       V chrome=mix(V{.014,.037,.061},V{.7,.846,1},sm(.74,.02,abs(line)));
       chrome=chrome*(.12+.88*sm(-.09,.01,line)) + gold*(sm(.047,.003,abs(line))*.82f);
       if(m==8){
         float dist=(center-pos).len()/scale;
         col=chrome*(.4f+.6f*sq(sinf(va.x*2+dist*14))) + V{1,.68,.31}*(shine(cosf(dist*6+tm*1.8),7)*1.5);
       } else if(m==4||m==3)col=chrome*.65+col*.22;
       else if(m==0)col=col*.3;
    }
    float haze=1-e((center-cam).len()*.00134*max(.11f,1-alt*.0031f));
    if(index==4||index==3)haze*=.29;
    if(index==0 && m!=5 && m!=6){
        float dirt=.7f+.4f*noise(va.x*84+va.y*67,va.z*3);
        col=col*dirt+V{1,.63,.34}*(.86*shine(ref.dot(L),3));
    }
    V air=mix(fog,V{.61,.394,.205},sm(240,-440,center.x)*.63);
    col=mix(col,air,haze);
    if(reflected)col=mix(col*V{.45,.82,1.1},V{.069,.19,.3},.29f);
    raster(a,b,c,col*op);
 }
}
void clouds(){
 V sol=project(cam+sun*1000);
 float zoom=sm(19,24,tm);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float x=(i-640)/lens,y=(270-j)/lens;
    V v=camdir+right*x+up*y;
    float h=v.z;
    float r=sqrt(sq(i-sol.x)+sq(j-sol.y));
    float s=e(r*.005);
    float f=noise(v.x*1191+tm*4+571,v.z*1390-tm*1.8+785);
    float q=noise(v.x*568+tm*1+892,v.z*653-tm*.8+415);
    float vapor=sm(.34,.71,.78*f+.22*q);
    V sky=mix(V{.011,.031,.069},V{.087,.227,.324},sm(.66,.113,h));
    sky=mix(sky,V{.564,.462,.36},sm(.32,-.02,h));
    V cumulus=mix(V{.025,.05,.096},V{.34,.239,.165},sm(.53,.13,h));
    sky=mix(sky,cumulus,vapor*sm(.02,.24,h)*.86);
    sky+=V{1,.485,.159}*(s*(.84+.39*vapor)+bell((h-.11)*10)*.132);
    sky+=V{1,.727,.393}*(.75f*e(r*.027)+sm(18,16,r)*4);
    pixels[j*W+i]=sky*mix(1.f,.42f,sm(8,12,tm))*(1-.55*zoom);
 }
}
void water(){
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    V dir=camdir+right*((i-640)/lens)+up*((270-j)/lens);
    if(dir.z>-.009)continue;
    float t=-cam.z/dir.z;
    V p=cam+dir*t;
    if(t>1050)continue;
    float n=noise(p.x*6.4+tm*2,p.y*21+tm*21);
    float shine=bell((p.x/t+.6f+n*.07f)*7);
    int idx=j*W+i;
    pixels[idx]=mix(V{.016,.054,.089},V{.364,.285,.196},e(-5*dir.z))*(.49+n)+gold*(shine*sq(n)*2)+ice*(.17*sq(n));
    depth[idx]=1/t;
 }
}
void rain(){
 seed=77;
 for(int k=0;k<946;k++){
    float x=(R()-.5)*1107,y=97+R()*785,z=484-R()*191;
    float fall=(tm+R()*1.6)*69;
    float l=195+R()*300,phase=R()*6;
    V prev{};
    float weight=(.18+R()*.87)*sm(5.6,4.4,tm);
    V col=R()>.77?V{1,.736,.34}:V{.61,.86,1};
    for(int h=0;h<=18;h++){
        float p=h/18.f;
        V v=project({x+4*sinf(p*3+phase+tm)+9*p*p,y,z-fall+p*l});
        if(h&&v.z>0){
            float w=weight*(.22f+.95f*bell((p-frag(tm*.58+phase))*9))*sm(1,.7,p);
            if(v.x>0&&v.x<W&&v.y>0&&v.y<H&&depth[int(v.y)*W+int(v.x)]>v.z)w=0;
            streak(prev,v,col*w);
        }
        if(!h&&v.z>0&&weight> .65f&&v.y>0&&v.y<H&&v.x>0&&v.x<W&&depth[int(v.y)*W+int(v.x)]<v.z)glow(v.x,v.y,.96f,3,col*(weight*2));
        prev=v;
    }
 }
}
void crystals(){
    seed=7;
    for(int k=0;k<93;k++){
        float x=(R()-.5)*890,y=280+R()*450,z=92+R()*217;
        float scale=8+R()*39;
        if(!k){x=-21;y=364;z=142;scale=82;}
        float a=sm(4.48,6.21,tm-R()*.67)*sm(11,9.24,tm);
        object(3,{x,y,z-(tm-5)*3.8f},{.14f*(tm-5)+k,.124f*(tm-5)+k,.293f*tm+k},a*scale);
    }
}
void eye(float x,float y,float R,float phase,float open){
 if(R<1)return;
 if(open<.01f)return;float ry=R*max(.01f,open);
 int x0=max(0,int(x-R)),x1=min(W-1,int(x+R)),y0=max(0,int(y-ry)),y1=min(H-1,int(y+ry));
 float pupil=.27+.07*sinf(tm*2.5+phase);
 float dx=.14*sin(tm*1.7+phase)*sm(14,11,tm);
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
    float u=(i-x)/R,v=(j-y)/R;
    float a=abs(v)/open+u*u*.61f;
    if(a>.69f)continue;
    float d=sqrtf(sq(u-dx)+v*v);
    float rad=d/.604,theta=atan2f(v,u-dx);
    float vein=noise(theta*422+phase*30,rad*40+sin(theta*13)*21);
    float q=sin(theta*141+rad*3+sin(theta*25)+vein*3)*sm(9,73,R);
    q+=.36f*sinf(theta*69.f+rad*16.f);
    V iris=mix(V{.013,.023,.046},V{.12,.54,.68},sq(vein)*sm(1,.75,rad))*(1+.47*q);
    iris+=V{1,.502,.12}*(bell((rad-pupil-.063)*6)*sq(vein+.4*q));
    iris+=gold*(sm(.018,.001,abs(rad-.983))*.7)+ice*(sm(.01,.001,abs(rad-.907))*.56);
    iris=mix(V{.003,.006,.012},iris,sm(pupil,pupil+.049,rad));
    iris+=V{1,.58,.21}*bell((rad-pupil)*98)*.87;
    V sclera=V{.31,.37,.377}*(.32+.62*sm(.66,.08,a));
    float wave=noise(u*141+phase*49, v*134+4*sinf(14*u));
    sclera=sclera*(.71+.48*wave);
    iris+=V{.92,.53,.26}*(bell((rad-pupil-.019*sinf(theta*21+vein))*29)*.56f);
    iris+=ice*(.071*bell((v-.15f-u*.18f)*28.5));
    V col=mix(iris,sclera,sm(.99,1.16,rad));
    col+=ice*(.12*bell((v+.37-.26*u*u)*9));
    col+=white*(.87*bell(sqrt(sq(u+.22)+sq(v+.19))*17));
    col+=gold*(bell((a-.622)*72)*1.31);
    int p=j*W+i;
    pixels[p]=mix(pixels[p],col,sm(.685,.59,a)*min(1.f,R*.032f));
 }
}
void chorus(){
 seed=733;
 for(int k=0;k<248;k++){
    float x=R()*1700-850,z=110+R()*460,y=540+260*R();
    float phase=R()*6.28f;
    V sc=project({x,y,z});
    float a=sm(9.39+phase*.13,11.53+phase*.07,tm)*sm(15.44,13.86,tm);
    eye(sc.x,sc.y,(9+R()*37)*sc.z*lens,phase,a);
 }
 V sc=project({-15,429,168});
 eye(sc.x,sc.y,lens*sc.z*109,0,sm(10,11.8,tm)*sm(15.18,14.42,tm));
}
void heliostat(){
 float k=sm(14.75,16.64,tm)*sm(20.48,19.38,tm);
 V p{61,465,221};
 if(k<.015)return;
 object(4,p,{-.54f,.364f*tm,-.65f+(tm-17)*.063f},k*113);
 V src=project(p),dst=project({-37,335,75});
 float power=sm(16.72,18.04,tm)*sm(20.23,19.8,tm);
 if(power<.0001)return;
 seed=923;
 for(int i=0;i<410;i++){
    float a=R()*pi*2,r=sqrtf(R())*201;
    V st{src.x+cosf(a)*r*.91f,src.y+sinf(a)*r*.81f};
    streak(st,dst,V{1,.614,.23}*(.111f*power),2);
    if(i<49)streak(st,st+V{-829,-338,0},gold*(.087*power),.06);
 }
 flare(src.x,src.y,1.42,white*power);
 flare(dst.x,dst.y,3.35,V{1,.626,.235}*power);
 glow(dst.x,dst.y,249,280,gold*(.22f*power));
}
void city(){
 float s=sm(20,25.9,tm);
 cam={-13+17*sinf(tm*.17f),-91+8.35f*tm+110*s,21+2.64f*tm+8*s};
 float pitch=.064f+.167f*sm(0,9,tm)+.064f*sm(9,11,tm)-.097f*sm(13,16,tm)-.165f*s;
 float roll=-.044f*cosf(tm*.23)+s*s*1.58f;
 lens=794-.071f*tm*tm+189*sm(9,13,tm);
 camdir={0,cosf(pitch),sinf(pitch)};
 right=V{cosf(roll),0,0}+V{0,-sinf(pitch),cosf(pitch)}*sinf(roll);
 up=right.cross(camdir);
 clouds();water();
 if(tm>9.4&&tm<15.4)chorus();
 if(tm>4.4&&tm<11)crystals();
 if(tm>14.7&&tm<20.5)heliostat();
 if(tm>19.7){
    static V base[N];static float z[N];
    copy_n(pixels,N,base);copy_n(depth,N,z);
    object(2,{},{},1,true);object(0,{},{},1,true);
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
       int id=j*W+i;
       float d=sm(19.63,22.96,tm)*1.52f-(i+.12f*j)/W;
       float alpha=sm(0,.09,d);
       if(j && abs(depth[id])>0 && depth[id]!=z[id]){
            V dither=(base[(H-j-1)*W+i]*.25)+(pixels[id]*.84);
            pixels[id]=dither;
       }
       pixels[id]=mix(base[id],pixels[id]*V{.79,.92,1},alpha)+ice*(bell((d-.04)*117)*1.46f);
       if(alpha<.36f)depth[id]=z[id];
    }
 }
 object(1,{},{},1);object(0,{},{},1);
 // Atmospheric window tracery. Reconstruct world position from reciprocal depth.
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    int id=j*W+i;
    if(!building[id]||depth[id]<.0018f)continue;
    V nav=cam+(camdir+right*((i-640)/lens)+up*((270-j)/lens))/depth[id];
    float z=nav.z;
    if(z>139.f)z=245-z;
    if(z<1||z>120||(z>80 && tm<20 && nav.y>390))continue;
    float u=nav.x*.42f+nav.y*.198f;
    float h=z*.471f;
    float gate=sm(.14f,.24f,frag(h))*sm(.69f,.52f,frag(h));
    float pane=sm(.08f,.34f,frag(u))*sm(.92f,.69f,frag(u));
    RGBA detail=tex(nav.x*5+nav.y,nav.z*5);
    float lit=sm(.52,.96,noise(floorf(u)*124.6f,floorf(h)*32.8f));
    float amp=sat(depth[id]*193.f);
    pixels[id]=pixels[id]*(1-.19f*gate*amp-.047f*amp*(detail.d/255.f))+V{.72,.35,.096}*(gate*pane*lit*amp*.63f);
 }
 if(tm<5.6)rain();
 V src=project(cam+sun*1000);
 seed=911;
 for(int k=0;k<1592;k++){
  V p{(R()-.5f)*305.f,R()*340+4,5+R()*153};
  V a=project(p);
  if(a.z<=0||a.x<0||a.y<0||a.x>=W||a.y>=H)continue;
  if(a.z>depth[int(a.y)*W+int(a.x)]){
    dot(a.x,a.y,ice*(.19f+.22f*sinf(k+tm)));
    if(k%53==0)glow(a.x,a.y,2,1,gold*.37f);
  }
 }
 flare(src.x,src.y,1.7f,V{1,.643,.295}*(.81f-.63f*sm(7,10,tm)));
}
#include "orbit.inc"
#include "finish.inc"
