// Geometrized units c=G=1. The apparent shadow radius is the unit of length.
// Every impact parameter has a unique null geodesic in Schwarzschild space.
// Restrict that ray to its own plane. The first integrals of motion give
// u'' = -u + 3 M u², u=1/r, u(0)=0, u'(0)=1/b for an observer at infinity.
// Integrate in double precision once and re-use the rotational symmetry.
// The heat, atmospheric scattering and film response are artistic choices.
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
namespace {
constexpr double PI=3.14159265358979323846;
constexpr double M=1.0/5.196152422706632;
constexpr float si=.063f, ci=.9980135f; // observer ~3.6 degrees above the disk
constexpr int K=224, N=K*3, B=8320, A=8192, R=8192;
struct Orbit { float u[N+2]; };
struct Vis { float cs,sn; };
struct Tex { float tx, amp, speed; };
struct Angle { float phi, a; };
static Orbit geo[B];
static Vis sky[B];
static Tex gas[R];
static Angle angles[A+1];
static bool ready=false;
inline float clamp(float a){return std::max(0.f,std::min(a,1.f));}
inline float smooth(float x){x=clamp(x); return x*x*(3-2*x);}
inline float mix(float a,float b,float t){return a+(b-a)*t;}
inline float index(float b){
    if(b<.8f) return b*1024;
    if(b<1.3f) return 819.2f+(b-.8f)*8192;
    if(b<4) return 4915.2f+(b-1.3f)*768;
    return std::min(8318.f,6988.8f+(b-4)*32);
}
inline double impact(int i){
    if(i<819.2) return i/1024.;
    if(i<4915.2) return .8+(i-819.2)/8192;
    if(i<6988.8) return 1.3+(i-4915.2)/768;
    return 4+(i-6988.8)/32;
}
inline double f(double u){return u*(3*M*u-1);}
void init() {
    const double h=PI/K;
    for(int i=1;i<B;++i){
        const double b=impact(i);
        double u=0, v=1/b;
        Orbit &ray=geo[i];
        for(int j=1;j<=N+1;++j) {
            double k1=v, p1=f(u);
            double k2=v+h*.5*p1, p2=f(u+h*.5*k1);
            double k3=v+h*.5*p2, p3=f(u+h*.5*k2);
            double k4=v+h*p3, p4=f(u+h*k3);
            double u0=u;
            u+=h*(k1+2*(k2+k3)+k4)/6;
            v+=h*(p1+2*(p2+p3)+p4)/6;
            if(u<=0) { // escape with fractional last step
                double alpha=h*(j-1+u0/(u0-u))-PI;
                sky[i]={float(std::cos(alpha)),float(std::sin(alpha))};
                break;
            }
            if(u>=.5/M) {std::fill(ray.u+j,ray.u+N+2,2.65f);break;} // event horizon
            ray.u[j]=u;
        }
    }
    for(int i=0;i<=A;++i) {
        double ny=2.*i/A-1.;
        double phi=std::atan2(si,ci*ny);
        double ang=std::atan2(std::cos(phi)/ci,std::sqrt(std::max(0.,1.-ny*ny))*std::sin(phi));
        angles[i]={float(phi*K/PI),float(ang*(1024./(2*PI)))};
    }
    for(int i=0;i<R;++i){
        double u=(i+.5)/R; // inverse disk radius
        double rr=1/u;
        double k=6*M*u;
        float brightness=smooth((1-k)*15)*smooth((u-.069)*13) * std::pow(k,3.64)
                         * std::pow(std::max(0.,1.-std::sqrt(k)),.30);
        gas[i]={float(std::log(rr)*485),brightness*15.7f,float(std::sqrt(M*u*u*u))};
    }
    ready=true;
}
inline float lookup(const Orbit& g, int j, float f) {return mix(g.u[j],g.u[j+1],f);}
inline float readGas(const float *map, float x,float y) {
    int i=(int)x,j=(int)y;
    float u=x-i,v=y-j;
    i&=1023;j&=2047;
    const float *p=map+(j*1025+i);
    float a=mix(p[0],p[1],u),b=mix(p[1025],p[1026],u);
    return mix(a,b,v);
}
inline float emit(float u, const float *map, float a,float dop,float t) {
    if(u<.069f || u>.86603f) return 0;
    Tex g=gas[int(u*R)];
    // Thin orbital flow. Differential rotation follows Omega=sqrt(M/r^3).
    // Reset texture shear smoothly by cross-rolling two noise fields.
    float boost=1+g.speed*dop;
    float s=1/(boost*boost);
    float time=t*.27f;
    float frac=time-std::floor(time);
    float b1=a+8192.f+(frac+.25f)*g.speed*1970.f;
    float b2=b1-g.speed*1970.f;
    float a1=readGas(map,b1,g.tx);
    float a2=readGas(map,b2,g.tx);
    float w=clamp(frac*2-0.5f); w=w*w*(3-2*w);
    float v=mix(a1,a2,w);
    return g.amp*s*(.085f+v*v);
}
inline uint32_t bgread(const uint32_t *sky, float x, float y) {
    int ix=(int)x,iy=(int)y;
    unsigned u=(unsigned)((x-ix)*256),v=(unsigned)((y-iy)*256);
    ix&=4095; iy&=2047;
    const uint32_t *p=sky+iy*4097+ix;
    unsigned i=p[0],j=p[1],k=p[4097],l=p[4098];
    constexpr uint32_t rb=0xff00ff, g=0x00ff00;
    unsigned top=(((i&rb)*(256-u)+(j&rb)*u)>>8)&rb;
    unsigned bottom=(((k&rb)*(256-u)+(l&rb)*u)>>8)&rb;
    unsigned green1=(((i&g)*(256-u)+(j&g)*u)>>8)&g;
    unsigned green2=(((k&g)*(256-u)+(l&g)*u)>>8)&g;
    return ((((top*(256-v)+bottom*v)>>8)&rb)|(((green1*(256-v)+green2*v)>>8)&g));
}
struct Blur {
    int w,h,scale;
    std::vector<float> a;
    Blur(int W,int H,int s): w((W+s-1)/s+2),h((H+s-1)/s+2),scale(s),a(w*h) {}
    void filter(float k, float norm) {
        for(int i=0;i<w*h;++i) a[i]*=norm;
        for(int y=0;y<h;++y) {
            float *p=a.data()+w*y;
            for(int x=1;x<w;++x) p[x]+=k*(p[x-1]-p[x]);
            for(int x=w-2;x>=0;--x) p[x]+=k*(p[x+1]-p[x]);
        }
        for(int y=1;y<h;++y)
            for(int i=y*w;i<(y+1)*w;++i) a[i]+=k*(a[i-w]-a[i]);
        for(int y=h-2;y>=0;--y)
            for(int i=y*w;i<(y+1)*w;++i) a[i]+=k*(a[i+w]-a[i]);
    }
    inline float read(int x,int y)const{
        float u=(x+.5f)/scale+.5f,v=(y+.5f)/scale+.5f;
        int ix=(int)u,iy=(int)v;
        const float *p=a.data()+iy*w+ix;
        return mix(mix(p[0],p[1],u-ix),mix(p[w],p[w+1],u-ix),v-iy);
    }
};
inline int film(float x) {return int(255.9f*x/(1.f+x));}
}
extern "C" void trace(uint32_t *out, int w, int h, const uint32_t *skyMap,const float *disk,
                      float t, float cx, float cy, float radius, float spin) {
    if(!ready) init();
    const float C=std::cos(spin),S=std::sin(spin),iv=1/radius;
    const float roll=t*.045f;
    const float ss=std::sin(roll),cc=std::cos(roll);
    float ux=5724+154*std::sin(t*.18),uy=2660+130*std::cos(t*.085);
    std::vector<float> l(w*h);
    Blur small(w,h,4),med(w,h,16),large(w,h,64);
    for(int y=0;y<h;++y) {
        float dy=(y+.5f-cy)*iv;
        for(int x=0;x<w;++x) {
            const int ix=y*w+x;
            float dx=(x+.5f-cx)*iv;
            float X=dx*C+dy*S,Y=dy*C-dx*S;
            float b=std::sqrt(dx*dx+dy*dy+1e-10f);
            float ib=1/b,ny=Y*ib;
            float ij=index(b); int i=(int)ij; float ir=ij-i;
            if(b>1) {
                Vis a=sky[i],v=sky[i+1];
                float cs=mix(a.cs,v.cs,ir),sn=mix(a.sn,v.sn,ir);
                float d=b*radius/w*.82f;
                float s=1900*(cs*d-sn)/std::sqrt(1+d*d)*ib;
                out[ix]=bgread(skyMap,ux+(cc*dx+ss*dy)*s,uy+(cc*dy-ss*dx)*s);
            } else out[ix]=0;
            float power=0;
            if(b>.058f && b<14.6f) {
                // Each half-turn in the geodesic plane may cross the disk.
                float iy=std::max(0.f,std::min((float)A-.001f,(1+ny)*(A/2)));
                int ia=(int)iy;
                Angle z=angles[ia],zz=angles[ia+1];
                float phi=mix(z.phi,zz.phi,iy-ia);
                int j=(int)phi;
                float f=phi-j;
                float a=mix(z.a,zz.a,iy-ia); if(X<0) a=512-a;
                float dop=X*ci;
                auto u=[&](int offset){
                    return mix(lookup(geo[i],j+offset,f),lookup(geo[i+1],j+offset,f),ir);
                };
                float u0=u(0);
                // Two anisotropic texture levels resolve the foreshortened foreground.
                power=emit(u0,(ny>0?disk+2049*1025:disk),a,dop,t);
                if(ny>0) power*=smooth((.8660254f-u0)*std::min(15.f,4.f+.042f*radius));
                if(b>.88f && b<2.6f) {
                    float trans=smooth((u0-.075f)*6)*smooth((.866f-u0)*20);
                    float sec=emit(u(K),disk,a+512,dop,t)*.61f;
                    if(b<1.1f) sec+=.68f*emit(u(2*K),disk,a,dop,t);
                    power+=(1-trans*.84f)*sec;
                }
                // Unresolved higher-order paths form a narrow asymptotic ring.
                float q=(b-1.f)*std::min(228.f,radius*1.12f);
                power+=(.77f-.26f*X)/(1+q*q);
            }
            l[ix]=power;
            small.a[(1+y/4)*small.w+1+x/4]+=std::min(power,6.f);
        }
    }
    for(int j=1;j<small.h-1;++j)
        for(int i=1;i<small.w-1;++i)
            med.a[(1+(j-1)/4)*med.w+1+(i-1)/4]+=small.a[j*small.w+i];
    for(int j=1;j<med.h-1;++j)
        for(int i=1;i<med.w-1;++i)
            large.a[(1+(j-1)/4)*large.w+1+(i-1)/4]+=med.a[j*med.w+i];
    small.filter(.53f,1/16.f);
    med.filter(.66f,1/256.f);
    large.filter(.64f,1/4096.f);
    for(int y=0;y<h;++y)
        for(int x=0;x<w;++x) {
            int i=y*w+x;
            uint32_t bg=out[i];
            float d=l[i];
            float glow=small.read(x,y)*.24f+med.read(x,y)*.105f+large.read(x,y)*.044f;
            float lum=d+glow;
            float toe=lum/(lum+.039f);lum*=toe; d*=toe;glow*=toe;
            float vignette=1.05f-.35f*((x*1.f/w-.5f)*(x*1.f/w-.5f)+(y*1.f/h-.5f)*(y*1.f/h-.5f));
            float vis=vignette*.91f/(1.f+lum*1.8f);
            int red=film(lum*6.26f)+int(((bg>>16)&255)*vis)+2;
            int green=film((d+.59f*glow)*2.39f)+int(((bg>>8)&255)*vis)+4;
            int blue=film((d+.44f*glow)*.95f)+int((bg&255)*vis)+10;
            out[i]=0xff000000u|(std::min(red,255)<<16)|(std::min(green,255)<<8)|std::min(blue,255);
        }
}
