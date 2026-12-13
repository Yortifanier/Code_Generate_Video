// Stellar break-up and emissive gas. Every call evaluates all 1,500,000
// trajectories from their initial conditions, so arbitrary frame seeks work.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
constexpr int W=1280, H=720, N=1500000;
constexpr float pi=3.14159265359f;
struct V {
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float a)const{return {x*a,y*a,z*a};}
    V unit()const{return *this*(1/std::sqrt(x*x+y*y+z*z));}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
inline float sq(float x){return x*x;}
inline float lerp(float a,float b,float t){return a+(b-a)*t;}
inline float sat(float x){return std::max(0.f,std::min(1.f,x));}
inline float sm(float x){return x*x*(3.f-2.f*x);}
inline float ease(float t,float a,float b){return sm(sat((t-a)/(b-a)));}
unsigned seed=0x76b945b5u;
inline float random01(){
    seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
    return float(seed>>8)*(1.f/16777216.f);
}
inline float rng(){return 2.f*random01()-1.f;}
inline float gauss(){return (rng()+rng()+rng())*.61f;}
V rand3(){return {gauss(),gauss(),gauss()};}
V direction(){
    float a=rng()*pi, z=rng(), d=std::sqrt(1.f-z*z);
    return {d*std::cos(a),d*std::sin(a),z};
}

// A wrapped 3D field determines coherent instabilities on each shock front.
float lattice[64*64*64];
inline float node(int x,int y,int z){return lattice[(x&63)+((y&63)<<6)+((z&63)<<12)];}
float noise(V p){
    int x=std::floor(p.x),y=std::floor(p.y),z=std::floor(p.z);
    float a=sm(p.x-x), b=sm(p.y-y), c=sm(p.z-z);
    auto row=[&](int v,int w){return lerp(node(x,v,w),node(x+1,v,w),a);};
    return lerp(lerp(row(y,z),row(y+1,z),b),lerp(row(y,z+1),row(y+1,z+1),b),c);
}
float fbm(V v){
    return noise(v)+.59f*noise(v*2.05f)+.36f*noise(v*4.26f)+
           .19f*noise(v*8.41f)+.093f*noise(v*18.5f);
}
struct Particle{
    V origin,velocity,curve;
    float delay, emission;
};
std::vector<Particle> cloud;
constexpr int fronts=1190000, jets=1495500;
void init(){
    if(!cloud.empty()) return;
    cloud.resize(N);
    for(auto &v:lattice) v=rng();
    const V axis=V{.897f,-.39f,.21f}.unit();
    for(int i=0;i<fronts;i++){
        int layer = i<520000?0:i<940000?1:2;
        V n=direction();
        V h=n*(layer==0?3.1f:layer==1?4.3f:2.5f)+V{15,21,11}*float(layer);
        V stir={noise(h),noise(h+V{11,14,19}),noise(h+V{18,13,1})};
        V q=h+stir*.74f;
        float f=fbm(q), g=fbm(q*2.81f), w=fbm(q*5.13f);
        float ridge=1.f/(1.f+sq(4.f*g));
        float velocity, flux, delay, curl;
        if(layer==0){
            // Corrugated, dense contact discontinuity, buckled by hot plumes.
            velocity=.758f+.218f*f+.104f*g+.048f*w+.029f*gauss();
            flux=.75f+.43f*w+.35f*f+.87f*ridge;
            curl=.14f;
            delay=.145f+.042f*stir.y;
        }else if(layer==1){
            // Later, denser and hotter gas with a shorter mean free path.
            velocity=.414f+.123f*g+.073f*w+.06f*f+.061f*gauss();
            flux=1.02f+.46f*w+.57f*ridge+.39f*g;
            curl=.23f;
            delay=.192f+.057f*stir.x;
        }else{
            // A fast, very thin, comparatively smooth forward shock.
            velocity=1.046f+.09f*f+.021f*g+.011f*w+.006f*gauss();
            flux=.73f+.36f*w+.24f*g+.41f*ridge;
            curl=.064f;
            delay=.098f+.026f*stir.z;
        }
        V bend=n.cross(stir)*curl+axis.cross(n)*(.042f*ridge);
        // Each particle gets its own speed, time of launch and heat.
        cloud[i]={n*(.988f+.009f*gauss()),n*std::max(.081f,velocity),bend,
                 delay+.012f*gauss(),std::max(.095f,flux)*(.25f+1.5f*random01())};
    }
    // Jets have a common outflow axis but locally distinct spreads and curl.
    V ray{},twist{};
    float reach=0,width=0,light=0;
    for(int i=fronts;i<N;++i){
        if(!(i%250)||i>=jets){
            ray=direction();
            if(random01()<.43f) {
                ray=(axis*(rng()>0?1.f:-1.f)+rand3()*(.12f+random01()*.39f)).unit();
            }
            reach=.44f+1.24f*sq(random01());
            width=.0022f+.031f*sq(random01());
            twist=ray.cross(rand3())*.069f;
            light=.42f+sq(random01())*1.16f;
        }
        float speed=reach*(.027f+.99f*random01());
        V n=(ray+rand3()*width).unit(), v=n*speed;
        V curve=twist*(.4f+.67f*speed)+rand3()*(width*.21f);
        float emission=light*(1.2f-.41f*speed)*(.27f+random01()*1.46f);
        if(i>=jets-50000&&i<jets){
            // Ionized equatorial sheet crossing the expanding shells.
            float a=random01()*2.f*pi;
            n=V{std::cos(a),.148f*std::sin(a)+.128f*std::cos(a),std::sin(a)}.unit();
            v=n*(1.456f+.075f*std::sin(9.f*a)+.026f*gauss())+rand3()*.011f;
            curve=axis.cross(n)*.028f;
            emission=1.32f+.83f*std::sin(12.f*a)+.22f*gauss();
        }
        if(i>=jets) {
            emission=.27f+23.f*std::pow(random01(),7.3f);
            v=n*(.26f+1.94f*random01());
        }
        cloud[i]={n*(.976f+.012f*gauss()),v,curve,
                  .126f+.074f*random01(),emission};
    }
}

struct Field{
    int w,h;
    std::vector<float> f;
    Field(int x,int y):w(x),h(y),f(x*y){}
    void clear(){std::fill(f.begin(),f.end(),0.f);}
    void splat(float x,float y,float value){
        int i=int(x),j=int(y);
        if(x<0||y<0||(unsigned)i>=unsigned(w-1)||(unsigned)j>=unsigned(h-1))return;
        float a=x-i,b=y-j;
        float*p=f.data()+i+j*w;
        p[0]+=value*(1-a)*(1-b);
        p[1]+=value*a*(1-b);
        p[w]+=value*(1-a)*b;
        p[w+1]+=value*a*b;
    }
    void reduce(const Field &a){
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            const float *p=a.f.data()+2*(i+j*a.w);
            f[i+j*w]=(p[0]+p[1]+p[a.w]+p[a.w+1])*.25f;
        }
    }
    void smooth(){
        std::vector<float> tmp(f.size());
        for(int y=0;y<h;y++){
            auto p=f.data()+w*y;
            auto q=tmp.data()+w*y;
            for(int i=2;i<w-2;i++){
                q[i]=.0625f*(p[i-2]+4.f*p[i-1]+6.f*p[i]+4.f*p[i+1]+p[i+2]);
            }
            q[0]=q[1]=q[2];q[w-1]=q[w-2]=q[w-3];
        }
        for(int y=0;y<h;y++){
            int a=std::max(0,y-2)*w,b=std::max(0,y-1)*w,c=w*y,
                d=std::min(h-1,y+1)*w,e=std::min(h-1,y+2)*w;
            for(int i=0;i<w;i++){
                f[c+i]=.0625f*(tmp[a+i]+4.f*tmp[b+i]+6.f*tmp[c+i]+4.f*tmp[d+i]+tmp[e+i]);
            }
        }
    }
    inline float read(float x,float y)const{
        x=std::min(float(w-1)-.001f,std::max(0.f,x));
        y=std::min(float(h-1)-.001f,std::max(0.f,y));
        int i=x,j=y;
        const float*p=f.data()+i+j*w;
        return lerp(lerp(p[0],p[1],x-i),lerp(p[w],p[w+1],x-i),y-j);
    }
};
Field fine(W,H),mid(W/2,H/2),bloom(W/8,H/8),fog(W/16,H/16),quarter(W/4,H/4);
uint32_t heat[8192];
void palette(){
    for(int i=0;i<8192;i++){
        float x=i/512.f;
        int r=std::round(255.f*(1.f-std::exp(-1.68f*x)));
        int g=std::round(255.f*(1.f-std::exp(-(.125f*x+.148f*sq(x)))));
        int b=std::round(255.f*(1.f-std::exp(-(.091f*x+.0245f*sq(x)))));
        heat[i]=(uint32_t(r)<<24)|(b<<16)|(g<<8)|r; // premultiplied RGBA
    }
}
} // namespace

extern "C" int project_blast(uint32_t *out,float cx,float cy,float r,float t,float u){
    init(); palette(); fine.clear();
    cx*=.8f;cy*=.8f;r*=.8f;
    const float lift=ease(u,.012f,.202f), fade=ease(u,.12f,.63f);
    const float angle=.14f*u+.12f*std::sin(t*.083f);
    const float sa=std::sin(angle),ca=std::cos(angle);
    const float pitch=.19f*std::sin(.11f*t),sb=std::sin(pitch),cb=std::cos(pitch);
    const float spike=1.f/(1.f+sq((u-.234f)*24.f));
    const float scale=(r*r)/(150.f*150.f);
    const float intensity=(.043f+.064f*fade+.124f*u*u)*scale;
    const float pulse=.044f*std::sin(u*13.f)*(1.f-u);
    int visible=0;
    for(int i=0;i<N;i++){
        const Particle &p=cloud[i];
        // Free expansion after ignition with smooth initial acceleration.
        // Bending and expansion follow separate clocks.
        float d=std::max(0.f,u-p.delay);
        float travel=3.64f*sq(d)/(.061f+d);
        float curl=travel*(1.02f-.58f*d);
        V v=p.origin*(1.f+pulse)+p.velocity*travel+p.curve*curl;
        float X=v.x*ca-v.y*sa, Y=v.x*sa+v.y*ca;
        float Z=v.z*cb+Y*sb;
        Y=Y*cb-v.z*sb;
        float perspective=8.6f/(8.6f-Z);
        float dx=X*r*perspective,dy=Y*r*perspective;
        float x=cx+dx, y=cy+dy;
        if(i<jets){
            if(x<1||x>=W-1||y<1||y>=H-1)continue;
        } else if(x< -68||x>=W+68||y< -68||y>=H+68)continue;
        // Rays through the back hemisphere are blocked by the photosphere.
        if(Z<0 && dx*dx+dy*dy<r*r*sq(1.f-ease(u,.17f,.31f)))continue;
        visible++;
        float energy=intensity*p.emission*perspective;
        if(i<jets){
            fine.splat(x,y,energy);
        }else{
            float inv=1.f/(std::sqrt(dx*dx+dy*dy)+.05f);
            float step=1.16f*inv*ease(u,.145f,.32f);
            float light=ease(u,.166f,.328f)*(.255f+fade*.39f);
            float speed=std::sqrt(p.velocity.x*p.velocity.x+p.velocity.y*p.velocity.y);
            float stretch=std::min(2.5f,.13f+speed*perspective*.96f);
            int span=int(3.5f+stretch*(3.7f+.53f*p.emission+3.6f*fade));
            for(int a=0;a<span;a++){
                float f=1.f-float(a)/span;
                fine.splat(x-dx*step*a,y-dy*step*a,
                           light*p.emission*f*f*f);
            }
        }
    }
    // Glow is derived from the same density field as the fine particles.
    mid.reduce(fine);mid.smooth();
    quarter.reduce(mid);quarter.smooth();
    bloom.reduce(quarter);bloom.smooth();
    fog.reduce(bloom);fog.smooth();fog.smooth();
    float breadth=1.f+.414f*u*u;
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        float dx=(i-cx)/r,dy=(j-cy)/r;
        float rad2=dx*dx+dy*dy;
        float radius=std::sqrt(rad2);
        float x=i+.5f,y=j+.5f;
        float gas=.26f*fine.f[i+j*W]+.55f*mid.read(x*.5f-.5f,y*.5f-.5f)
                 +.49f*quarter.read(x*.25f-.5f,y*.25f-.5f)
                 +.58f*bloom.read(x*.125f-.5f,y*.125f-.5f)
                 +.48f*fog.read(x*.0625f-.5f,y*.0625f-.5f);
        // Limb emission, expanding photosphere, coronal and lens glow.
        float interior=1.f/(1.f+sq(sq(rad2/(breadth*breadth))));
        float edge=1.f/(1.f+sq((radius-breadth)*7.f));
        float flare=(.19f+spike*2.45f+fade*.56f)/(1.f+sq(16.f*(dy+.059f*dx))+.21f*sq(dx));
        float corona=(.19f+.13f*fade+.54f*spike)/(1.f+rad2*.52f);
        float core=(2.21f+8.1f*ease(u,.168f,.39f)+spike*7.7f)*interior;
        float streak=(.12f+spike*4.6f+fade*1.79f)/(1.f+sq(92.f*(dy+.059f*dx))+.09f*sq(dx*dx));
        // Limb brightening of a thin, fast, hot layer outside the diffuse shock.
        float shell=1.f+4.87f*sq(std::max(0.f,u-.073f))/(.064f+std::max(0.f,u-.073f));
        float dr=radius-shell+.029f*dx-.05f*dy;
        float limb=0.f;
        if(std::abs(dr)<.35f) {
            float distance=std::abs(dr);
            V h={5.7f*dx/shell,5.7f*dy/shell,u};
            float f=noise(h),g=noise(h*3.94f);
            dr+=.043f*f+.013f*g+.006f*noise(h*12.38f);
            float opacity=.51f+.34f*g-.29f*f;
            limb=ease(u,.125f,.27f)*std::max(.04f,opacity)/(1.f+sq(dr*66.f));
            limb+=ease(u,.14f,.29f)*.116f/(1.f+sq((dr+.027f)*10.f));
            limb*=1.f-ease(distance,.15f,.35f);
        }
        float lit=gas+core+streak+limb+edge*(.21f+.41f*spike)+corona+flare;
        int k=std::min(8191,int(512.f*lit*lift));
        out[i+j*W]=heat[k];
    }
    return visible;
}
