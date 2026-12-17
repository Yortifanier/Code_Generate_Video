// TIDEMARK · scan conversion of Blender mesh and timeline caches, planar estuary pass.
// Compile with a C++17 compiler. Pixels are in a display-referred working space.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <random>
#include <vector>
using namespace std;
constexpr int W=1280,H=720,CROP=68, LEN=576;
constexpr float pi=M_PI;
float sq(float x){return x*x;}
float sat(float x){return max(0.f,min(1.f,x));}
float s(float a){a=sat(a);return a*a*(3-2*a);}
struct V {
    float x=0,y=0,z=0;
    V operator+(V p)const{return{x+p.x,y+p.y,z+p.z};}
    V operator-(V p)const{return{x-p.x,y-p.y,z-p.z};}
    V operator*(V p)const{return{x*p.x,y*p.y,z*p.z};}
    V operator*(float a)const{return{x*a,y*a,z*a};}
    V cross(V p)const{return{y*p.z-z*p.y,z*p.x-x*p.z,x*p.y-y*p.x};}
    float dot(V p)const{return x*p.x+y*p.y+z*p.z;}
    float len()const{return sqrtf(dot(*this));}
    V u()const{return *this*(1.f/(.00000001f+len()));}
};
const V Z{0,0,1}, A{1,0,0}, B{0,1,0};
const V sun=V{cosf(2.32f),sinf(2.32f),.152f}.u();
struct Tri{V p,q,r,c;};
struct Transform{
    V pos,e;
    V apply(V p)const{
        float a=sinf(e.x),b=cosf(e.x),c=sinf(e.y),d=cosf(e.y),f=sinf(e.z),g=cosf(e.z);
        V u{p.x,b*p.y-a*p.z,a*p.y+b*p.z};
        V v{u.x*d+u.z*c,u.y,u.z*d-u.x*c};
        return pos+V{g*v.x-f*v.y,f*v.x+g*v.y,v.z};
    }
};
struct Layer{vector<Tri> m;Transform motion[LEN];} layers[12];
struct Shot{V o,target;float lens,roll;} shots[LEN];
struct Camera{
    V o,F,R,U;
    float f;
    void setup(Shot c){
        o=c.o; F=(c.target-o).u(); R=F.cross(Z).u(); U=R.cross(F);
        R=R*cosf(c.roll)+U*sinf(c.roll);U=R.cross(F);
        f=W*c.lens/36;
    }
    V project(V p)const{
        V d=p-o;
        float z=d.dot(F),k=f/z;
        return {W*.5f+k*d.dot(R),H*.5f-k*d.dot(U),z};
    }
    V ray(int x,int y)const{return F*f+R*(x-W*.5f)+U*(H*.5f-y);}
} cam;
float t;
V im[H][W],wet[H][W],b0[H/4][W/4],b1[H/4][W/4];
float dz[H][W],rz[H][W];
unsigned char rgb[H][W][3],vault[1240][8192][3];
float tex[512][512];
float rng(mt19937& r){return (r()>>8)*(1.f/16777216);}
float noise(float x,float y){
    int a=floorf(x),b=floorf(y);
    float g=x-a,h=y-b;
    const float *r=tex[b&511],*q=tex[(b+1)&511];int i=a&511,j=(a+1)&511;
    return ((1-g)*r[i]+g*r[j])*(1-h)+((1-g)*q[i]+g*q[j])*h;
}
float signedNoise(float x,float y){return noise(x,y)-.5f;}
V mix(V a,V b,float m){return a+(b-a)*m;}
V sky(float theta,float slope){
    float u=4096+theta*(4096/pi),v=1239-slope*(4096/pi);
    int i=int(u)&8191,j=clamp((int)v,0,1239);
    auto p=vault[j][i];
    return {float(p[0]),float(p[1]),float(p[2])};
}
V haze(float d,V c){return mix(c,{218,161,123},sat(d*.00075f-.017f));}
unsigned hash32(unsigned n){
    n^=n>>16;n*=0x7feb352dU;n^=n>>15;n*=0x846ca68b;n^=n>>16;return n;
}
const int SS=1536;
float shadow[SS][SS];
const V sx=sun.cross(Z).u(),sy=sx.cross(sun);
V shade_pt(V p){
    return {SS*.5f+8.7f*sx.dot(p),SS*.5f+11*sy.dot(p),-sun.dot(p)};
}
float shade(V p){
    V v=shade_pt(p);
    int a=int(v.x),b=int(v.y);
    if(min(a,b)<0||max(a,b)>=SS-1)return 1;
    float q=v.z-.27f;
    return .25f*((q<=shadow[b][a])+(q<=shadow[b+1][a])+(q<=shadow[b][a+1])+(q<=shadow[b+1][a+1]));
}
float front(){
    return 95-34*(t-7.3f);
}
template<bool sm,bool reflect> void triangle(V p,V q,V r,V color,int layer){
    V a,b,c;
    if(sm){a=shade_pt(p);b=shade_pt(q);c=shade_pt(r);}
    else{
        if(max({p.z,q.z,r.z})<-.08f)return;
        if(reflect){p.z=-p.z;q.z=-q.z;r.z=-r.z;}
        a=cam.project(p);b=cam.project(q);c=cam.project(r);
        if(min({a.z,b.z,c.z})<.01f)return;
    }
    int x1=max(0,(int)ceilf(min({a.x,b.x,c.x}))),x2=min(sm?SS-1:W-1,(int)floorf(max({a.x,b.x,c.x})));
    int y1=max(sm?0:CROP,(int)ceilf(min({a.y,b.y,c.y}))),y2=min(sm?SS-1:H-CROP-1,(int)floorf(max({a.y,b.y,c.y})));
    if(x2<x1||y2<y1)return;
    V e=b-a,g=c-a;
    float det=e.x*g.y-e.y*g.x;
    if(fabsf(det)<1e-6f)return;
    float inv=1/det;
    float ux=g.y*inv,uy=-g.x*inv,vx=-e.y*inv,vy=e.x*inv;
    V n=(q-p).cross(r-p).u();
    V eye=(cam.o-p).u();
    if(n.dot(eye)<0)n=n*(-1);
    if(reflect)n.z=-n.z;
    float cosL=max(0.f,n.dot(sun));
    float sky=.45f+.31f*n.z;
    V coat=color*V{.86,1.02,1.16}*sky+V{6,8,11};
    V key=color*V{1,.68,.38}*cosL;
    float spec=powf(sat((eye+sun).u().dot(n)),47.f);
    key=key+V{170,128,96}*spec;
    float z0=sm?a.z:1/a.z,z1=(sm?b.z:1/b.z)-z0,z2=(sm?c.z:1/c.z)-z0;
    float minx=x1-a.x;
    bool lamp=color.x==255;
    for(int y=y1;y<=y2;++y){
        float u=ux*minx+uy*(y-a.y),v=vx*minx+vy*(y-a.y);
        for(int x=x1;x<=x2;++x,u+=ux,v+=vx){
            if(u<-.0001f||v<-.0001f||u+v>1.0001f)continue;
            float z=z0+u*z1+v*z2;
            if(sm){shadow[y][x]=min(z,shadow[y][x]);continue;}
            z=1/z;
            float& old=reflect?rz[y][x]:dz[y][x];
            if(z>=old)continue;
            V pos=cam.o+cam.ray(x,y)*(z/cam.f);
            if(reflect)pos.z=-pos.z;
            if(pos.z<-.02f)continue;
            old=z;
            V C=coat+key*(shade(pos)*.92f+.08f);
            if(!reflect){
                float J=(pos.x+pos.y*.35f)-layers[layer].motion[int(t*24+.5f)].pos.x;
                float h=pos.z;
                float wear=.96f+.21f*signedNoise(J*6,h*5)+.22f*signedNoise(J*3,h*.21f);
                C=C*wear;
                if(layer<=3){
                    C=C*(.87f+.23f*sat(h*.13f));
                    float edge=abs(h-2.82f-floorf((h-2.82f)*.82f)/.82f);
                    C=C*(1-.17f*sat(1-edge*20));
                    C=C+V{77,30,2}*sat((noise(J*1.4f,h*.14f)-.75f)*2.4f);
                }
            }
            if(lamp)C={380,247,98};
            (reflect?wet[y][x]:im[y][x])=haze(z,C);
        }
    }
}
template<bool SM,bool REF> void draw(int frame){
    for(int i=0;i<12;i++){
        auto &l=layers[i];auto m=l.motion[frame];
        for(auto &a:l.m)triangle<SM,REF>(m.apply(a.p),m.apply(a.q),m.apply(a.r),a.c,i);
    }
}
float gauss(float x){return 1/(1+sq(x));}
float wave(float x,float y,float clock){
    float k=sinf(x*.63f+y*1.42f+clock*1.55f);
    return .014f*k+.097f*signedNoise(x*.26f+clock*.51f,y*.83f)
        +.074f*signedNoise(y*1.96f-clock*.98f,x*.62f+.24f*clock)
        +.049f*signedNoise(x*1.84f,y*4.91f+clock*2.12f);
}
void harbor(int frame){
    auto o=cam.o;
    V bow=layers[0].motion[frame].apply({74,0,0});
    for(int y=CROP;y<H-CROP;y++)for(int x=0;x<W;x++){
        if(dz[y][x]<9999)continue;
        V r=cam.ray(x,y);
        float slope=r.z/sqrtf(r.x*r.x+r.y*r.y),theta=atan2f(r.y,r.x);
        if(slope>-o.z/930.f){
            im[y][x]=sky(theta,max(0.f,slope));
            continue;
        }
        float d=-o.z/r.z;
        V p=o+r*d;
        float m=wave(p.x,p.y,t),w=wave(p.y+.42f,p.x*.5f,t+.7f);
        float scale=1.17f-.77f*sat(-slope);
        float dv=74*scale;
        int a=clamp(x+int(83*w*scale),0,W-1),b=clamp(y+int(m*dv*2.4f),CROP,H-CROP-1);
        float l=-slope+m*2.9f;
        float fresnel=1-sat(.09f+l*.93f);
        float glint=gauss((theta-2.32f+1.35f*w)*15)*gauss((l-.15f)*18);
        V color=sky(theta+w*.35f,max(.015f,l));
        if(rz[b][a]<9999){
            color=wet[b][a]*.83f;glint*=.01f;
        }
        color=mix({20,47,60},color,.11f+.69f*fresnel);
        color=color+V{341,205,92}*glint+V{209,196,154}*sat((-m-.059f)*10);
        // Kelvin wake and churn in the flooded basin
        float dx=bow.x-p.x,dy=abs(bow.y-p.y);
        float path=dy-.2f*dx;
        float foam=gauss(path/(1.3f+dx*.035f))*sat(dx*.11f)*sat((230-dx)*.006f)*sat((16-t)*.25f);
        float impact=gauss((t-17.3f)/2.15f)*sat((100-abs(p.x-12+.21f*p.y))*.022f)*sat((56-abs(p.y+.33f*p.x))*.042f);
        float k=noise(p.x,p.y+.72f*t)+.6f*noise(p.x*.24f+t*.14f,p.y*.35f)+.4f*noise(p.x*4,p.y*6);
        color=mix(color,{205,194,175},sat((k-.79f)*2.57f*(foam+impact*.62f)));
        im[y][x]=mix(color,{143,112,93},sat(-o.z/r.z*cam.f*.00115f));
    }
}
void blob(V p,float radius,V c,float alpha,bool additive){
    if(p.z<.1f)return;
    int x1=max(0,int(p.x-radius)),x2=min(W-1,int(p.x+radius));
    int y1=max(CROP,int(p.y-radius)),y2=min(H-CROP-1,int(p.y+radius));
    float ir=1/(radius*radius);
    for(int y=y1;y<=y2;y++)for(int x=x1;x<=x2;x++){
        if(p.z>dz[y][x]+.24f)continue;
        float g=1-(sq(y-p.y)+sq(x-p.x))*ir;
        if(g<=0)continue;
        im[y][x]=additive?im[y][x]+c*(alpha*g*g):mix(im[y][x],c,alpha*g*g);
    }
}
void streak(V a,V b,V c,float width,float alpha){
    if(a.z<=0||b.z<=0)return;
    V d=b-a;
    int n=1+(int)(max(fabsf(d.x),fabsf(d.y))*.8f);
    for(int i=0;i<n;i++){
        V p=a+d*(i/float(n));
        if(p.x>0&&p.x<W&&p.y>0&&p.y<H)blob(p,width,c,alpha,true);
    }
}
void dust(int frame){
    mt19937 rand(385976);
    auto R=[&](){return rng(rand);};
    // White mineral seams, narrow band of iridescence travelling across the ship
    for(int i=0;i<10;i++){
        auto m=layers[i].motion[frame];
        float z[]={1.8,4.1,6.3,8.35,11.45,14.55,17.65,20.75,23.85,26.95};
        float k=sat((t-7.68f)*7)*sat((13.2f-t)*.78f);
        if(k<=0)continue;
        float end=i<4?75:(i<7?46:-42);
        for(float x=i<4?-73:-55;x<end;x+=.25f){
            float act=sat((x-front())*.69f)*k*(.49f+gauss((x-front())*.095f));
            if(act<.01f)continue;
            if(i>=4 && i<7 && x>-40 && x<-37)continue;
            float y=i<4?11.63f*(1-sq(max(0.f,x-35)/44)):(x<-40?8.45f:10.2f);
            V p=m.apply({x,-y-.62f,z[i]});
            V q=m.apply({x+.24f,-y-.62f,z[i]});
            V a=cam.project(p),b=cam.project(q);
            streak(a,b,{84,218,250},1.89f,act*.81f);
            if(x>front()&&x-front()<1.23f)blob(a,14,{67,95,155},.19f,true);
        }
    }
    if(t>=18.1f){
        V a=cam.project(layers[11].motion[frame].apply({-25,-35,3}));
        float k=sat(8*sinf(t*7.6f)-5.8f);
        blob(a,10,{344,104,7},k,true);
        blob(a,39,{117,40,6},k*.41f,true);
    }
    for(int i=0;i<5400;i++){
        float start=7.86f+R()*4.47f,dt=t-start,z=1+R()*20;
        V p{front()-dt*(-34)+dt*(R()-.5f)*14,-10.95f-dt*R()*9,z+dt*(R()*15-7)-9*dt*dt};
        if(dt<0||dt>1.52f||p.z<0)continue;
        V vel{0,4,18*dt-5};
        V a=cam.project(p),b=cam.project(p+vel*.034f);
        streak(a,b,i%5?V{177,104,42}:V{139,183,227},1.76f,sat(1.52f-dt));
    }
    // Spindrift. Each impact is a separate short ballistic event.
    for(int i=0;i<44000;i++){
        float start=14.62f+R()*4.85f;
        float dt=t-start;
        V p{(R()-.5f)*165+4,(R()-.5f)*99,0};
        float wind=R(),v=R(),u=R(),g=R(),j=R(),j2=R();
        if(dt<0||dt>3.4f)continue;
        p.x+=(wind-.5f)*15*dt;
        p.y-=v*12*dt;
        p.z=(u*u*15+3)*dt-5.6f*dt*dt;
        if(p.z<0)continue;
        V a=cam.project(p);
        if(i%17==0){
            V b=cam.project(p+V{wind-.5f,-v,u-.5f}*(j*1.2f));
            if(a.x>0&&a.x<W&&a.y>CROP&&a.y<H-CROP)
                blob(a,1.25f+3.75f*j,{18,19,26},.89f,false);
            continue;
        }
        V c=mix({154,152,154},{255,232,198},j2);
        if(i%8==0)blob(a,(3+dt*3)*cam.f/a.z,c,.086f*sat(1-dt*.35f),false);
        else blob(a,1.3f+g*1.6f,c,.81f*sat(1.7f-dt*.61f),false);
    }
    // Fine mist drifting away
    for(int i=0;i<180;i++){
        float x=R()*159-80,y=36-R()*81,z=R()*9;
        float dt=t-15-R()*4;
        if(dt<=0)continue;
        V p=cam.project({x+dt*3,y,z+dt*.71f});
        blob(p,(6+dt)*cam.f/p.z,{246,215,182},sat(dt*.88f)*.093f*sat((9-dt)*.15f),false);
    }
    // Soot behind the funnel
    for(int i=0;i<90;i++){
        V q=layers[8].motion[frame].apply({-60,0,24.8f});
        float dt=fmodf(i*.031f+t,2.79f);
        q.x-=dt*8;q.y-=dt*.5f;q.z+=sqrtf(dt)*6;
        V p=cam.project(q);
        blob(p,(1.6f+dt*3.28f)*cam.f/p.z,{49,45,53},.093f*sat(1-dt*.34f)*sat((15-t)*.38f),false);
    }
}
void grade(int frame){
    for(int y=0;y<H/4;y++)for(int x=0;x<W/4;x++){
        V color{};
        for(int i=0;i<4;i++)for(int j=0;j<4;j++){
            V c=im[4*y+i][4*x+j];color=color+c*sat((max({c.x,c.y,c.z})-177)/85);
        }
        b0[y][x]=color*(1/16.f);
    }
    for(int y=0;y<H/4;y++)for(int x=0;x<W/4;x++){
        V color{};
        for(int i=-10;i<=10;i++)color=color+b0[y][clamp(x+i,0,W/4-1)]*float(11-abs(i));
        b1[y][x]=color*(1/121.f);
    }
    for(int y=0;y<H/4;y++)for(int x=0;x<W/4;x++){
        V color{};
        for(int i=-8;i<=8;i++)color=color+b1[clamp(y+i,0,H/4-1)][x]*float(9-abs(i));
        b0[y][x]=color*(1/81.f);
    }
    float fade=sat(t*1.91f)*sat((24-t)*1.36f);
    for(int y=CROP;y<H-CROP;y++)for(int x=0;x<W;x++){
        float vignette=1-.117f*(sq((y-360)/350.f)+sq((x-640)/650.f));
        float noise=(int(hash32(y*W+x+frame*151311)&255)-128)*.023f;
        V c=im[y][x]+b0[y/4][x/4]*.246f;
        c=(c*V{1.054f,1.046f,1.04f}-V{3.6,4,2})*vignette+V{noise,noise,noise};
        auto quant=[&](float v){return (unsigned char)(fade*clamp(v,0.f,255.f)+.5f);};
        auto v=rgb[y][x];
        v[0]=quant(c.x);v[1]=quant(c.y);v[2]=quant(c.z);
    }
}
void render(int f){
    t=f/24.f;
    cam.setup(shots[f]);
    fill_n(*dz,W*H,1e5);fill_n(*rz,W*H,1e5);fill_n(*shadow,SS*SS,1e5);
    draw<true,false>(f);draw<false,false>(f);draw<false,true>(f);
    harbor(f);dust(f);grade(f);
}
void read(FILE* file,void* p,size_t n){if(fread(p,1,n,file)!=n){fprintf(stderr,"Bad cache. Re-run make.py and vault.py\n");exit(1);}}
int main(int argc,char**argv){
    mt19937 rand(49);
    for(auto &arr:tex)for(auto&x:arr)x=rng(rand);
    FILE*in=fopen("frames.bin","rb"); if(!in)return 1;
    for(auto&l:layers){
        float n;read(in,&n,4);l.m.resize(int(n));
        read(in,l.m.data(),sizeof(Tri)*l.m.size());read(in,l.motion,sizeof(l.motion));
    }
    read(in,shots,sizeof(shots));fclose(in);
    in=fopen("sky.bin","rb");if(!in)return 1;read(in,vault,sizeof(vault));fclose(in);
    if(argc>1){
        for(int i=1;i<argc;i++){
            int f=atoi(argv[i]);if(f<0||f>=LEN)continue;
            render(f);
            char name[64];sprintf(name,"still-%03d.ppm",f);FILE*out=fopen(name,"wb");
            fprintf(out,"P6\n%d %d\n255\n",W,H);fwrite(rgb,1,sizeof(rgb),out);fclose(out);
        }
    }else for(int f=0;f<LEN;f++){
        render(f);
        if(f%24==0)fprintf(stderr,"%d/%d\n",f,LEN);
        if(fwrite(rgb,1,sizeof(rgb),stdout)!=sizeof(rgb))return 1;
    }
}
