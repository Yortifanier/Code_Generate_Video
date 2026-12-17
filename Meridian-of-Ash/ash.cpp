// Ash • software film renderer for Blender's instanced imperial court
#include <bits/stdc++.h>
using namespace std;
using u32=uint32_t;
constexpr int W=1280,H=720,top=66,btm=H-top,N=W*H;
constexpr float PI=3.14159265f;
float T,rise,fall,disperse,fl;
float sat(float a){return min(1.f,max(0.f,a));}
float sm(float a){a=sat(a);return a*a*(3-2*a);}
float ease(float a,float b,float t){return sm((t-a)/(b-a));}
float sq(float a){return a*a;}
u32 mixbits(u32 a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;return a^(a>>16);}
float rn(u32 n){return float(mixbits(n)&65535)/65535;}
struct V {
 float x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 float len()const{return sqrtf(dot(*this));}
 V unit()const{return *this*(1.f/(len()+1.e-8f));}
};
V warm{1.15,.705,.37},sky{.37,.446,.52},ivory{1.18,.931,.651},red{.723,.096,.037},gold{1,.573,.189},iron{.08,.078,.091},floorC{.357,.211,.114},glow{1,.37,.077};
V shade(u32 i){return V{float(i>>16),float((i>>8)&255),float(i&255)}*(1/255.f);}
V lerp(V a,V b,float x){return a+(b-a)*x;}
V C,F,R,U,L,axis{0,0,1},halfvec;
struct Shot{V p,d;float roll,f,r;};
vector<Shot>shots;
float tex[1024][1024];
float n2(float x,float y) {
 int i=floorf(x),j=floorf(y);x-=i;y-=j;
 auto a=tex[j&1023],b=tex[(j+1)&1023];
 float p=a[i&1023],q=b[i&1023];
 return (p+(a[(i+1)&1023]-p)*x)*(1-y)+(q+(b[(i+1)&1023]-q)*x)*y;
}
float fbm(float x,float y){
 return n2(x,y)*.43+n2(2.11*x,2.11*y)*.26+n2(4.44*x,4.44*y)*.167+n2(8.99*x,8.99*y)*.086+n2(18.32*x,18.32*y)*.057;
}
V rgb[N];float depth[N];unsigned char pixels[N*3];
V project(V p){
 V d=p-C;float z=d.dot(F);
 if(z<.08)return {0,0,-1};
 float k=fl/z;
 return {W*.5f+d.dot(R)*k,H*.5f-d.dot(U)*k,k};
}
V fogColor{.889,.496,.214};
V fog(V color,float z){
 float a=z*(.00191f-.0008f*ease(7,15,T));
 return lerp(color,fogColor,a/(1+a));
}
void tri(V a,V b,V c,V color){
 if(min({a.z,b.z,c.z})<=0)return;
 int y0=max(top,(int)ceilf(min({a.y,b.y,c.y}))),y1=min(btm-1,(int)floorf(max({a.y,b.y,c.y})));
 if(y1<y0||max({a.x,b.x,c.x})<0||min({a.x,b.x,c.x})>=W)return;
 if(a.y>b.y)swap(a,b);if(b.y>c.y)swap(b,c);if(a.y>b.y)swap(a,b);
 if(c.y-a.y<.00001)return;
 V ac=(c-a)*(1.f/(c.y-a.y)),ab=(b-a)*(1.f/(b.y-a.y+1e-10f)),bc=(c-b)*(1.f/(c.y-b.y+1e-10f));
 for(int y=y0;y<=y1;y++){
  V p=a+ac*(y-a.y),q=y<b.y?a+ab*(y-a.y):b+bc*(y-b.y);
  if(p.x>q.x)swap(p,q);
  int begin=max(0,(int)ceilf(p.x)),end=min(W-1,(int)floorf(q.x));
  if(begin>end)continue;
  float dz=(q.z-p.z)/(q.x-p.x+1e-7f),z=p.z+(begin-p.x)*dz;
  for(int i=y*W+begin,last=y*W+end;i<=last;i++,z+=dz)
   if(z>depth[i]){rgb[i]=color;depth[i]=z;}
 }
}
void quad(V a,V b,V c,V d,V col){
 a=project(a);b=project(b);c=project(c);d=project(d);tri(a,b,c,col);tri(c,d,a,col);
}
void line(V a,V b,float radius,V col){
 a=project(a);b=project(b);
 if(a.z<=0||b.z<=0)return;
 V v=V{a.y-b.y,b.x-a.x,0}.unit()*max(.5f,radius*(a.z+b.z)*.5f);
 tri(a-v,a+v,b-v,col);tri(b-v,b+v,a+v,col);
}
void rect(V p,float w,float h,V c){
 int x0=max(0,(int)(p.x-w+.5f)),x1=min(W,(int)(p.x+w+.5f)),y0=max(top,(int)(p.y-h+.5f)),y1=min(btm,(int)(p.y+h+.5f));
 for(int y=y0;y<y1;y++)for(int i=y*W+x0;i<y*W+x1;i++)if(p.z>depth[i])rgb[i]=c,depth[i]=p.z;
}
struct Facet{V a,b,c;u32 color;};
struct Face{V a,b,c;V col,n,lit;};
vector<Face> mesh[5];
void prepare(){
 for(auto& item:mesh)for(Face& p:item){
  V n=p.n;
  float diffuse=max(0.f,n.dot(L)),spec=max(0.f,n.dot(halfvec));
  spec*=spec;spec*=spec;spec*=spec;
  float rim=sq(sq(1-fabs(n.dot(F))))*diffuse;
  p.lit=p.col*(V{.338,.334,.397}+warm*(1.17f*diffuse)+sky*(.25f+.36f*n.z))
       +ivory*(spec*spec*.29f+rim*.85f);
 }
}
void model(int idx,V p,float scale=1,float angle=0){
 V h=project(p);if(h.z<0)return;
 float dist=fl/h.z,co=cosf(angle)*scale,si=sinf(angle)*scale;
 auto tr=[&](V a){return project(p+V{a.x*co,a.y*scale-a.z*si,a.z*co+a.y*si});};
 for(auto& a:mesh[idx]){
  if(a.n.dot(F)>.73f&&angle==0)continue;
  tri(tr(a.a),tr(a.b),tr(a.c),fog(a.lit,dist));
 }
}
void skybox(){
 V sdir[3];
 float converge=ease(1,18,T),enlarge=1.f+.29f*ease(12,26,T);
 float off=.136f*(1-converge);
 for(int k=0;k<3;k++){
  float u=k-1;
  sdir[k]=V{.129f+u*.168f+.017f*sin(T*.18f)+.262f*ease(6,1,T),1.f,.204f+.035f*u+off*(k==1?-.54f:.6f)+.156f*ease(6,1,T)+.489f*ease(25,31,T)}.unit();
 }
 L=sdir[1];halfvec=(L-F).unit();
 fogColor=lerp(V{.897,.573,.346},V{.972,.412,.17},ease(14,28,T));
 for(int y=top;y<btm;y++){
  V v=F+U*((H*.5f-y)/fl);
  for(int x=0;x<W;x++){
   int i=x+y*W;V d=(v+R*((x-W*.5f)/fl)).unit();
   float ht=d.z,alt=max(.01f,ht),tint=ease(4,25,T);
   V col;
   if(ht<-.016){
    float dist=-C.z/ht;
    V p=C+d*dist;
    float px=p.x*.016f,py=p.y*.016f;
    float a=fbm(px,py),b=n2(px*47,py*64),ridge=fbm(px*.21f,py*.31f);
    float h=a*.65f+.093f*b+ridge*.57f;
    float road=min(fabsf(remainderf(p.x,46)),fabsf(remainderf(p.y,46)));
    h+=.24f*ease(2.7f,1.f,road);
    float occlusion=ease(-26,-1,p.y+rise*.98f)*(.31f+ease(15,275,rise)*.29f);
    V ground=lerp(floorC*1.63f,sky*.35f,occlusion);
    col=fog(ground*(h+.29f)+gold*(.04f*sm(1-road)),dist);
    float dust=fbm(px*.23f+T*.34f,py*.42f-T*.17f);
    col=lerp(col,fogColor,sat((dust-.39f)*1.76f)*(.3f+.39f*ease(15,28,T)));
   }else{
    float ang=atan2f(d.x,d.y),r=ang*8.1f+C.x*.0006f;
    float h=sm(alt*1.58f);
    float a=fbm(ang*2.82f+T*.016f,2+ht*11+T*.02f);
    float b=fbm(ang*8.46f-T*.043f,ht*42.f+a*3.f);
    float cloud=sm((a+b*.446f-.511f)*3.66f);
    col=lerp(fogColor*1.122f,V{.121,.165,.246},sqrtf(h));
    col=lerp(col,V{.169,.161,.186}+warm*.158f,cloud*.77f*sqrtf(h));
    col=col+warm*(.18f*sm((a-.516f)*5.f)*(1-cloud));
    for(int k=0;k<3;k++){
     V rel=d-sdir[k];
     float radius=(k==1?.096f:(k==2?.038f:.024f))*enlarge;
     float l=sqrtf(rel.dot(rel))/radius;
     float z=.44f/(.69f+l*l*.22f)+.45f/(.12f+abs(l-1)*16.f);
     V sunlight=lerp(warm,ivory,.66f*sm((1.2f-l)*2.f));
     col=col+sunlight*(z*(1.18f-.55f*cloud));
     if(l<1.016f){
      float texture=fbm(rel.x*98.f+T*.056f,rel.z*115.f);
      V disk=ivory*(2.15f+texture-1.05f*cloud);
      if(k==1){
       float cut=ease(10,23,T);
       float eclipse=sqrtf(sq(rel.x/radius-(1-cut)*2.35f)+sq(rel.z/radius));
       disk=lerp(disk,V{.169,.066,.049}+warm*(.1f*texture+.49f*sq(sq(eclipse))),ease(.95f,.936f,eclipse));
      }
      col=lerp(col,disk,ease(1.016f,.994f,l));
     }
    }
    if(ht<.186f){
     for(int m=0;m<4;m++){
      float vnoise=fbm(r*(1+m*.51f),m*41.5f);
      float ridge=(.204f-m*.039f)*(vnoise*.89f+.12f)-.011f-fabs(C.z)*.00012f;
      if(ht<ridge){
       float edge=sm((ridge-ht)*74);
       V rocky=lerp(fogColor,V{.14,.096,.109},.27f+m*.14f)+warm*((1-edge)*.071f+.077f*b);
       col=lerp(col,rocky,sm((ridge-ht)*777.f));
      }
     }
    }
    if(ht<.011f)col=lerp(col,fogColor,ease(.011f,-.016f,ht));
   }
   rgb[i]=col;
  }
 }
}
// The two faces of each flag are a single curved surface. A pulse is clocked
// along copper lanes. Gates on adjacent blocks run at opposite polarity.
float bit(int x,int y){
 int a=(x+5000)/20,b=y/20;
 float dx=(x%20+20)%20,dy=y%20;
 float path=dx+dy+20*a+20*b;
 float v=fabsf(remainderf(.0125f*path-.31f*T+.5f*((a^b)&1),1.f));
 float u=fabsf(remainderf((float(y)+abs(x))*.0075f-.61f*T,1.f));
 float v2=fabsf(remainderf(.0095f*float(x)+.4f*T,1.f));
 float pulse=min(u,.75f*v2);
 return sat(sm((.23f-v)*19.f)+sm((.057f-pulse)*38.f));
}
void signal(V p,float active,int x,int y){
 float a=.94f+sin(T*2.82f+x*.253f+y*.145f)*.06f;
 V mast=p+V{.37,.17,0},cap=mast+axis*(2.63f+.39f*active);
 line(mast,cap,.023,gold); // bronze shaft
 line(cap,cap+axis*.13,.038,ivory);
 V cloth=lerp(iron,ivory,active);
 V edge=lerp(red,gold,active);
 V A=cap-axis*.07;
 int n=(p-C).len()<14?26:4;
 for(int i=0;i<n;i++){
  float u=(i+1.f)/n;
  V B=cap+V{1.23f*u,.29f*u+u*.24f*sin(T*5+x+.7f*y-7*u),-.07f+.055f*sin(T*6-6*u+y)};
  float light=.75f+.26f*cos(T*5+x+.7f*y-7*u)+.069f*sin(T*4+x+.98f*y-32*u);
  V H=axis*(.78f*a);
  quad(A,B,B-H,A-H,fog(cloth*light,(p-C).len()));
  if(n>4){
      line(A,B,.017,edge);line(A-H,B-H,.017,edge);
      line(A-H*.075f,B-H*.075f,.005f,edge*.97f);
      line(A-H*.925f,B-H*.925f,.005f,edge*.97f);
      if(i==1||i==24)line(B,B-H,.005f,edge);
     }
  A=B;
 }
}
void court(){
 // 250 x 300 blocks of 20 x 20. Beyond the individual silhouette limit,
 // a continuous flag field is used for each block.
 for(int by=0;by<300;by++){
  float ty=46*by+23;
  if(ty-C.y>2700)break;
  for(int bx=-125;bx<125;bx++){
   float tx=46*bx+23;
   V tile{tx,ty,rise};
   V h=project(tile);if(h.z<0&&(tile-C).len()>48)continue;
   float dist=(tile-C).len();
   if(dist>2750.f || (dist>64&&(h.x<-38*h.z||h.x>W+38*h.z||h.y<top-70*h.z||h.y>btm+70*h.z)))continue;
   if(dist>1170&&T<24.7){
    float u=bit(bx*20+10,by*20+10);
    V v=tile+axis*1.5f,dx{20,0,0},dy{0,20,0};
    quad(v-dx-dy,v+dx-dy,v+dx+dy,v-dx+dy,fog(lerp(iron,ivory,u*.82f),dist*1.36f));
    continue;
   }
   if(dist>970&&T>=24.7)continue;
   if((bx%3==0&&by%4==1)||(by==0&&bx%4==3)){
    V g={tx-22,ty-5,rise+disperse*rn(bx+by*123)*42};
    model(2,g,by==0?1.16:.69,disperse*.56);
   }
   int step=dist>630.f?2:1;
   for(int iy=0;iy<20;iy+=step)for(int ix=0;ix<20;ix+=step){
    int x=20*bx+ix,y=20*by+iy;
    int id=(x+2500)+5000*y;
    V p{tx-19+ix*2,ty-19+iy*2,rise};
    float jitter=rn(id*11);
    if(fall>0){
     float loose=fall*(.1f+.9f*jitter);
     float fracture=disperse*(.36f+rn(id)*.63f)*(.12f+.88f*rn(id+19));
     p.z+=loose*(2+sin(.033f*p.y+T*3+float(bx)))+fracture*143+(rn(bx+by*73)-.5f)*22*fall;
     p.x+=(rn(id+23)-.5f)*(1.f*loose+45*fracture);
     p.y+=(rn(id+71)-.5f)*(1.3f*loose+42*fracture);
    }
    V a=project(p+axis*1.34f);
    if(a.z<=0||a.x<-3*a.z||a.x>W+3*a.z||a.y<top-4*a.z||a.y>btm+4*a.z)continue;
    float pulse=bit(x,y),z=fl/a.z;
    V cc=lerp(iron,ivory,pulse);
    bool finale=T>=26.f;
    // The backlit void opens progressively around the eclipse.
    if(finale){
      float clear=ease(26,29.5f,T)*ease(.51f,.06f,((p-C).unit()-L).len());
      if(jitter<clear*1.36f)continue;
      if(rn(id+7198)<ease(25,30,T)*.80f)continue;
    }
    if(z<(finale?108.f:50.f)){
     model(z<11?0:1,p,1,disperse*.61f);
     if(!finale||rn(id+142)>ease(25,28,T))signal(p,pulse,x,y);
     if(rise<.5f){
      V d=V{-L.x,-L.y,0}*2.6f,h={.33,0,.0};
      quad(p-h,p+h,p+h+d,p-h+d,fog(V{.121,.084,.068},z));
     }
    }else if(finale|| (z<580&&T>=22.3f)){
     V head=p+V{0,.31f*disperse,1.84f};
     V q=p+axis*.72f;
     V shade=fog(iron*.76f,z*.61f);
     line(p,head,.186f,shade);
     if(z<440){
       line(q,p+V{.33f,.01f,.05f},.103f,shade);
       line(q+axis*.32f,q+V{.5f,.41f,.71f},.1f,shade);
       line(q+axis*.49f,q+V{-.5f,.32f,.35f},.1f,shade);
     }
     if(!finale||rn(id+142)>ease(25,28,T)){
      V b=head+V{.38,.16,.67f+.51f*pulse},f=b+V{1.31,.34,.02};
      line(p+V{.38,.16,.31},b,.02f,shade);
      quad(b,f,f-axis*.84,b-axis*.84,fog(cc,z*.69f));
     }
    }else if(z<176){
     V head=p+axis*1.79;
     line(p,head,.237f,fog(iron*(1+jitter),z));
     V b=head+V{.34,.14,.90f+.49f*pulse};
     line(p+V{.38,.16,0},b,.037f,fog(gold*.51f,z));
     V f=b+V{1.34,.35,.1f*sin(T*5+ix)};
     quad(b,f,f-axis*.86,b-axis*.86,fog(cc,z));
    }else{
     float h=a.z*step;
     V above=project(p+axis*2.33f);
     V color=fog(cc*(.68f+jitter*.16f),z*.8f);
     if(z<630)rect(a,h*.337f,h*.49f,fog(iron,z));
     rect(above,h*.817f,h*(.46f+.23f*fabsf(F.z)),color);
    }
   }
  }
 }
}
void lift(){
 for(int b=-24;b<=24;b++){
  float x=46*b;
  for(int y=0;y<=7;y++){
   V p{x,46.f*y,rise};
   float lift=disperse*rn(b+23*y)*85;
   if((p-C).len()>670)continue;
   V a=p+V{0,0,lift};
   line(a,a+axis*10.4,.075f,fog(gold,(p-C).len()));
   V fabric=a+axis*9.8f;
   for(int k=0;k<8;k++){
    V end=a+V{.55f*(k+1),.4f*sin(.9f*k+T*5+b),9.8f+.11f*sin(T*7+1.f*k)};
    V dr=axis*(1.89+.25f*sin(T*3+.95f*k));
    quad(fabric,end,end-dr,fabric-dr,fog(red*(.87f+.32f*cos(.9f*k+T*5+b)),(p-C).len()));
    line(fabric,end,.037f,gold);
    fabric=end;
   }
   model(3,a+V{1.6,-.36,fall*rn(13*b+9*y)*41},1.15,.85f*fall);
  }
 }
 for(int i=0;i<160;i++){
  float u=rn(113*i+7),y=rn(17*i+96);
  V a{(u-.5f)*498,-6-y*144,0};
  a.z=rise*ease(.15f+y*.31f,.6f+y*.46f,fall)*(.94f+.28f*rn(i+4));
  if(T<17||a.z<2||a.z<rise-178)continue;
  if(T>=26){
    a.x=(u-.5f)*360+T*.36f;
    a.y=25-y*100;
    a.z=rise-22+rn(57*i)*104+disperse*92.f;
  }
  bool big=i%29==1;
  model(big?2:i%4==0?3:1,a,big?.75f:1.2f,.71f*sin(i+T*.7f)*fall);
 }
}
// Inertial grains and an upward moving near-camera plume.
void dust(){
 for(int i=1;i<13750;i++){
  float x=(rn(53*i)-.5f)*586, y=rn(51*i)*682-260;
  float w=rn(i*11),j=rn(i*7);
  float h=fmodf(340*w+rise*(.33f+j*.92f),390.f);
  V p{x+T*1.72f,y+T*.62f,h};
  if(i<1200&&T<6)p={rn(i*16)*21.f-4.f+T*.7f,rn(i*66)*20.f+T*.1f,w*6.f+T*.1f};
  V a=project(p);
  if(a.z<.7f||a.x<0||a.x>W-1||a.y<top||a.y>=btm)continue;
  float rad=min(4.f,a.z*(T<6?.0026f:.047f))*(j+.2f);
  V c=(i%2==0?gold:iron)*(1.25f*j);
  int k=int(a.x)+int(a.y)*W;
  if(rad<.72f){if(depth[k]<a.z)rgb[k]=lerp(rgb[k],c,rad);continue;}

  if(rad>1.2f&&T>6)line(p,p+V{.08f,.01f,.12f*fall},.04f,c);
  else rect(a,rad*.74f,rad,c);
 }
}
constexpr int M=4,SW=W/M,SH=H/M;
V bloom[SW*SH],scratch[SW*SH];
void grade(int f){
 memset(bloom,0,sizeof bloom);
 for(int y=top;y<btm;y++)for(int x=0;x<W;x++){
  int i=y*W+x;
  auto& c=rgb[i];
  if(depth[i]>0){
   if(depth[i]>43){
    float u=x*.086f+T*.03f,v=y*.14f;
    c=c*(.93f+.16f*n2(u,v));
   }
   int k=1+min(3,int(depth[i]*.023f));
   float occ=0;
   if(x>=k&&x<W-k&&y>top+k&&y<btm-k){
    for(int j:{i-k,i+k,i-W*k,i+W*k})occ+=depth[j]>depth[i]*1.003f;
    c=c*(1.f-.073f*occ);
   }
  }
  int j=(y/M)*SW+x/M;
  bloom[j]=bloom[j]+c*(sat(c.x-.59f)/16.f);
 }
 for(int pass=0;pass<3;pass++){
  for(int y=0;y<SH;y++){
   V sum{};
   for(int x=-7;x<SW;x++){
    if(x+7<SW)sum=sum+bloom[y*SW+x+7];
    if(x-8>=0)sum=sum-bloom[y*SW+x-8];
    if(x>=0)scratch[y*SW+x]=sum*(1/15.f);
   }
  }
  for(int x=0;x<SW;x++){
   V sum{};
   for(int y=-7;y<SH;y++){
    if(y+7<SH)sum=sum+scratch[(y+7)*SW+x];
    if(y-8>=0)sum=sum-scratch[(y-8)*SW+x];
    if(y>=0)bloom[y*SW+x]=sum*(1/15.f);
   }
  }
 }
 float fade=ease(0,.95,T)*ease(31.98f,30.66f,T);
 for(int y=top;y<btm;y++)for(int x=0;x<W;x++){
  int i=x+y*W;V c=rgb[i],b=bloom[(y/M)*SW+x/M];
  if(x>0&&x<W-1){
   V m=rgb[i+1]+rgb[i-1]+rgb[i+W]+rgb[i-W];
   float l=fabsf(m.x-4*c.x);
   c=lerp(c,m*.25f,.46f*sm(l*1.7f));
  }
  c=c+b*.25f;
  float vign=1.04f-.46f*(sq(float(x)/W-.5f)+sq(float(y)/H-.5f));
  float grain=(rn(i+f*1000)-.5f)*.023f;
  auto curve=[&](float s){
   float a=max(.0f,s*vign+grain);
   a=1.f-1.f/(1.f+a*(.65f+1.46f*a));
   return (unsigned char)(sat(a*1.099f+.022f)*fade*255.f);
  };
  pixels[i*3]=curve(c.x);pixels[i*3+1]=curve(c.y);pixels[i*3+2]=curve(c.z+.015f);
 }
}
int main(int argc,char** argv){
 ifstream geom("prototypes.bin",ios::binary),camera("camera.txt");
 for(auto &group:mesh){
  int n=0;geom.read((char*)&n,4);if(n<1)return 4;
  for(int i=0;i<n;i++){
   Facet a;geom.read((char*)&a,sizeof a);
   group.push_back({a.a,a.b,a.c,shade(a.color),(a.b-a.a).cross(a.c-a.a).unit(),{}});
  }
 }
 for(int i=0;i<768;i++){
  Shot s;camera>>s.p.x>>s.p.y>>s.p.z>>s.d.x>>s.d.y>>s.d.z>>s.roll>>s.f>>s.r;
  if(!camera)return 5;
  shots.push_back(s);
 }
 for(int j=0;j<1024;j++)for(int i=0;i<1024;i++)tex[j][i]=rn(i+j*1024);
 vector<int> frame;
 for(int i=1;i<argc;i++)frame.push_back(atoi(argv[i]));
 if(frame.empty())for(int i=0;i<768;i++)frame.push_back(i);
 for(int f:frame){
  T=f/24.f;
  Shot s=shots.at(f);C=s.p;fl=W/s.f;F=s.d.unit();R=F.cross(axis).unit();U=R.cross(F);
  V r=R*cosf(s.roll)+U*sinf(s.roll);R=r;U=R.cross(F);
  rise=s.r;fall=ease(16,28,T);disperse=ease(22,32,T);
  memset(depth,0,sizeof depth);
  skybox();prepare();court();lift();dust();grade(f);
  if(argc==1)fwrite(pixels,1,sizeof pixels,stdout);
  else{
   FILE* out=fopen(("still"+to_string(f)+".ppm").c_str(),"wb");
   fprintf(out,"P6\n%d %d\n255\n",W,H);
   fwrite(pixels,1,sizeof pixels,out);fclose(out);
  }
  if(f%24==0)cerr<<f<<" / 768\n";
 }
}
