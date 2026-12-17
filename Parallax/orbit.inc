// Orbital tracking camera. A (x,y,z) spherical normal faces towards +z in
// screen space. The scribe constellation below uses the same rotation.
float wrap(float v){return frag(v+.5)-.5;}
float cx,cy,rad,roll,spin,ct,st;
float board(float x,float y){
    int u=int(x+8192),v=int(y+8192);
    float i=(x+8192)-u,j=(y+8192)-v;
    auto n=[](int a,int b)->float{return atlas[(a&2047)+((b&2047)<<11)].d*(1.f/255);};
    return mix(mix(n(u,v),n(u+1,v),i),mix(n(u,v+1),n(u+1,v+1),i),j);
}
V local(V n){return {ct*n.x+st*n.y,ct*n.y-st*n.x,n.z};}
V world(V n){return {ct*n.x-st*n.y,ct*n.y+st*n.x,n.z};}
V position(V q,float height=1.f){return V{cx,cy,0}+world(q)*(height*rad);}
void cosmos(){
    float drift=tm*14+.1f*rad;
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        float x=i*.63f+drift,y=j*.82f+.13*i;
        float n=noise(x,y);
        float d=bell((y-325)*.008f+(n-.5)*1.5);
        float g=sq(n)*d;
        pixels[j*W+i]=V{.014,.017,.027}+V{.022,.045,.09}*g+V{.039,.014,.004}*d;
    }
    seed=219;
    for(int k=0;k<5650;k++){
        float x=frag(R()-drift*.00023f)*W,y=R()*H;
        float c=.66f*sq(sq(R()));
        V color=mix(V{.95,.71,.4},V{.37,.62,.97},R());
        dot(x,y,color*(c+.01));
        if(k<31)glow(x,y,1.04,.94,color*(c*2+.09));
    }
    V center{cx,cy};
    float dz=.7f+.22f*sinf(tm*.76f);
    V lamp=center+V{-.81f,-.572f}*(rad+dz*16);
    float str=(.09+1.15*bell((tm-29)*1.48)+.64*bell((tm-37.92)*1.29))*sm(40.1,39,tm);
    if(lamp.x>0&&lamp.y>0)flare(lamp.x,lamp.y,2.21,V{.93,.71,.34}*str);
}
void globe(){
    float coat=sm(25.76,31.35,tm);
    float write=sm(30.43,37.32,tm);
    float fold=sm(38.96,41.14,tm);
    
    float op=sm(41.27,41.03,tm);
    V light=V{-.8f,-.509f,.18f}.norm();
    float cx0=cosf(roll),cy0=sinf(roll);
    float feather=max(63.f,rad*.25f);
    int x0=max(0,int(cx-rad-feather)),x1=min(W-1,int(cx+rad+feather)),y0=max(0,int(cy-rad-feather)),y1=min(H-1,int(cy+rad+feather));
    for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
        int ix=j*W+i;
        float x=(i-cx)/rad,y=(j-cy)/rad;
        float r2=x*x+y*y;
        float r=sqrtf(r2);
        float dist=(r-1)*rad;
        float atmosphere=(bell(dist/(2.3f+rad*.017f))+.15f*bell(dist/(10.f+rad*.087f)))*sm(feather,feather*.37f,dist);
        float power=sat(.3f-.67f*x-.39f*y);
        V radiance=mix(ice,gold,.97f*write);
        if(dist>.52f){
            pixels[ix]+=radiance*(atmosphere*(.12f+power*.49f)*op);
            continue;
        }
        float z=sqrtf(max(0.f,1-r2));
        V worldn{x,y,z};
        V n{cx0*x+cy0*y,cy0*x-cx0*y,z};
        float l=sat(worldn.dot(light));
        float u=atan2f(n.x,n.z)/(pi*2)+spin, v=asinf(clamp(n.y,-1.f,1.f))/pi+.5f;
        float cellx=(u+.001f)*2048,celly=v*1024;
        RGBA p=tex(cellx,celly);
        float cloud=noise(cellx*2+tm*.89f,celly*2-817);
        float land=sm(97,147,p.b);
        float mountains=sm(145,213,p.b);
        V sea=mix(V{.007,.037,.083},V{.046,.27,.37},sm(44,118,p.b));
        V earth=mix(sea,mix(V{.172,.125,.073},V{.54,.279,.131},mountains),land);
        earth=earth*(.45f+.8f*sat((p.c-87)*.017f));
        earth=mix(earth,V{.89,.878,.827},sm(.55,.89,cloud));
        float sparks=sm(.79,.96,p.a/255.f)*sm(100,122,p.b)*sm(164,135,p.b);
        earth=earth*(.059+1.33*l)+gold*(sparks*1.19*(1-l));
        earth+=V{.034,.249,.51}*(sq(1-z)*(.13+1.31*power));
        // Curved specular band reflected in the moving mercury sheet.
        V ref=worldn*(2*z)-V{0,0,1};
        float horizon=ref.y+.24*ref.x-.61*sinf(.44*tm)*ref.z;
        float strip=sm(.87,.01,abs(horizon));
        V alloy=mix(V{.015,.021,.041},V{.18,.295,.437},strip)*(.44+.6*l);
        alloy=alloy*(.11+.86*sm(-.08,.04,horizon));
        alloy+=V{1,.618,.323}*(bell((horizon+.028)*45)*.86f+bell((horizon-.131)*67)*.36f);
        alloy+=ice*(bell((horizon-.053)*38)*.48+bell((horizon+.062)*45)*.126);
        float reflectedNoise=noise(ref.x*826.f+tm*1.9f,ref.y*511.f);
        alloy+=ice*(.044f*reflectedNoise*strip+.47f*shine(reflectedNoise,6));
        alloy+=V{1,.391,.11}*shine(ref.dot(light),6)*.87f;
        alloy+=white*(3.91*shine(ref.dot(light),9)+.4*shine(ref.dot(light*(-1.f)),7));
        float k=.5f+.38f*n.x-.12f*n.y+.07f*(cloud-.5f);
        float edge=coat*1.42f-.25f-k;
        float metal=sm(-.07,.03,edge);
        V color=mix(earth,alloy,metal)+ice*(1.83*bell(edge*94));
        float track=n.y*.385f+n.x*.14f+.5f+.044f*sinf(9*n.x+tm*1.77);
        float etch=write*1.5f-.25f-track;
        float boardUVx=cellx*1.52f,boardUVy=celly*1.52f;
        float dc=min(1.42f,145.f/rad);
        float c=.5f*board(boardUVx,boardUVy)+.125f*(board(boardUVx+dc,boardUVy+dc)+board(boardUVx-dc,boardUVy+dc)+board(boardUVx+dc,boardUVy-dc)+board(boardUVx-dc,boardUVy-dc));
        float tracks=sm(0,.056f,etch);
        float rough=sat(.39+sin(n.y*32+tm*6)*.13+.51*l);
        float cpu=sm(.14,.94,c);
        float pulse=bell(wrap(n.y*2.42f+n.x*.86f-tm*.51f)*11);
        float bus=bell(wrap(boardUVx/512.f)*134)+bell(wrap(boardUVy/256.f)*104);
        float align=sm(.026,.003,abs(wrap(boardUVx/128)));
        V circuit=V{.011,.027,.054}*(.43+rough)+alloy*.193;
        circuit+=gold*(rough*.54*cpu+c*c*(.75+pulse*1.9));
        circuit+=ice*(bus*(.68+1.49*pulse)+pulse*align*.49);
        circuit+=gold*(pulse*c*.21);
        color=mix(color,circuit,tracks);
        color+=gold*(bell(etch*120)*(.47+3*c*c));
        color+=radiance*(atmosphere*(.2f+.69*power));
        color+=blue*sq(sq(1-z))*.22;
        color+=gold*(fold*2*cpu);
        color+=white*(sq(fold)*.21f);
        pixels[ix]=mix(pixels[ix],color,sat(.52f-dist)*op);
    }
}
void scribes(){
    seed=371;
    float power=sm(29.64,31.42,tm)*sm(39.44,38.45,tm);
    if(!power)return;
    const int ships=1200;
    for(int i=0;i<ships;i++){
        float ny=2.f*(i+.5f)/ships-1.f;
        float a=i*2.39996323f-spin*pi*2+tm*.09f;
        float r=sqrtf(1-ny*ny);
        V q{r*sinf(a),ny,r*cosf(a)};
        float elev=.065f+.037f*R();
        V p=position(q,1+elev);
        if(q.z<0&&sq(p.x-cx)+sq(p.y-cy)<sq(rad+1))continue;
        if(p.x<-140||p.x>W+140||p.y<-140||p.y>H+140)continue;
        V p0=position(q),dir=world(V{q.z,0,-q.x});
        float shimmer=(.6f+.4f*sin(tm*5+a*13))*(.46+R()*.67)*power;
        streak(p,p0,ice*(shimmer*.53f),.14f);
        dot(p.x,p.y,white*(2.88f*shimmer));
        dot(p0.x,p0.y,gold*(1.07f*shimmer));
        if(i%4==0)glow(p.x,p.y,1.06f,.9,blue*(shimmer*.82f));
        streak(p,p-dir*(.042f*rad),blue*shimmer*.73,0);
        if(i%5==1)glow(p0.x,p0.y,2.f,1.3f,gold*(shimmer*1.32f));
    }
    // A short crossing convoy, projected through the same foreground lens.
    cam={0,-10,0};camdir={0,1,0};right={1,0,0};up={0,0,1};lens=790;
    for(int i=0;i<11;i++){
        float time=(tm-30.5f-i*.39f)/3.23f;
        if(time<0||time>1)continue;
        float sc=.49+.56*R();
        V pt{-10+21*time,1+R()*8,-2.5f+time*5.7f+R()*2.6f};
        float a=(.2+sinf(i+tm*.7)*.42f);
        float cof=sm(0,.14,time)*sm(1,.85,time);
        Axes rot({-.61f,a,-.76f});
        object(5,pt,{-.61f,a,-.76f},sc*cof);
        for(int s:{-1,1}){
           V h=project(pt+rot({s*.89f,0,.09f})*(sc*cof));
           glow(h.x,h.y,6,3,ice*(.97*cof));
           streak(h,h+V{-53,12,0}*(cof*sc),blue*(cof*.95),.06);
        }
        V g=project(pt+rot({0,0,-.133f})*(sc*cof));
        V target{cx+(g.x-cx)*.74f,cy+(g.y-cy)*.74f};
        if(sq(target.x-cx)+sq(target.y-cy)<sq(rad)){
           streak(g,target,gold*2.2f*cof,.42f);
           glow(target.x,target.y,6,4,gold*(1.6f*cof));
        }
    }
}
void collapse(){
    float amp=sm(38.59,39.36,tm)*sm(42.12,41.04,tm);
    float ratio=sm(39.16,41.09,tm);
    seed=342;
    for(int k=0;k<13&&amp>0;k++){
        int seg=350;
        float radius=(k+5)*(1-ratio)*29+2;
        V last;
        for(int i=0;i<=seg;i++){
           float a=i*2*pi/seg;
           V p=V{radius*cosf(a),radius*sinf(a),0}.rot(0,k*.18f+tm*.66f).rot(2,k*.291f-tm*1.49f);
           p=p+V{cx,cy,0};
           if(i&&!(p.z<0&&sq(p.x-cx)+sq(p.y-cy)<rad*rad))streak(last,p,(k%3?gold:blue)*(.55f*amp));
           last=p;
        }
    }
    if(amp>0)for(int k=0;k<2004;k++){
        float q=R(),a=R()*pi*2+tm*.43;
        float d=frag(q-.94f*ratio);
        float l=rad+d*553;
        V n{cosf(a),sinf(a)};
        V p=V{cx,cy}+n*l;
        streak(p,p+n*(1+ratio*sq(d)*58),mix(gold,blue,R())*(amp*R()),.01);
    }
    if(tm>39){
        float beat=sm(39.5,41.1,tm)*(.85f+.15f*cosf(tm*8));
        flare(cx,cy,2.9f*bell((tm-41.1)*4.3)+.35f,ice*(beat*1.14f));
        glow(cx,cy,1.1f+.37f*cosf(tm*4),1.2f,white*beat*3.5f);
    }
}
void orbit(){
    float pull=1-sm(25,29.46,tm);
    float approach=sm(30.11,33.52,tm)*sm(37.56,33.64,tm);
    float pullEnd=sm(38.93,41.13,tm);
    rad=(213.f+1248*pull*pull+271*approach+27*sm(29,36,tm))*(1-.998f*pullEnd);
    cx=640-207*pull-134*approach+39*sinf(tm*.84f)*sm(40,38,tm);
    cy=270+pull*rad*.96+142*approach;
    roll=-1.47f*pull+.27f-.63f*approach+.6*pullEnd;
    spin=(tm-25)*.019f;
    ct=cosf(roll);st=sinf(roll);
    cosmos();globe();scribes();collapse();
}
