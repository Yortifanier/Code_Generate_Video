uniform sampler2D wind,earth,picture,dist;
uniform vec3 eye,sun;
uniform mat3 camera;
uniform float height,t,focal;
uniform int stage;
in vec2 uv;
out vec4 frag;
const vec2 px=vec2(1./1280.,1./720.);
float sat(float v){return clamp(v,0.,1.);}
float len2(vec2 d){return dot(d,d);}
vec3 air(vec3 ray){
    vec3 sky=mix(vec3(.68,.62,.56),vec3(.077,.225,.52),smoothstep(-.12,.74,ray.z));
    vec2 q=ray.xy/(.12+max(ray.z,0.))*.22+vec2(.24+t*.002,.05);
    vec4 clouds=texture(wind,q);
    vec3 cloud=vec3(.99,.936,.88)*clouds.g*clouds.g;
    sky=mix(sky,cloud,clamp(clouds.r*1.19,0.,1.));
    if(stage==1){
        float d=t-10.;
        vec2 coords=vec2(uv.x*.76,uv.y*.45+t*.146);
        vec4 banks=texture(wind,coords);
        vec3 white=vec3(1.,.89,.80);
        float u=smoothstep(-.09,.46,ray.z+.09*d);
        sky=mix(mix(white,vec3(.044,.123,.394),u),white*banks.g,banks.r);
    }
    return sky;
}
vec3 space(vec3 ray){
    vec3 col=vec3(.0011,.0016,.003);
    float sparkle=textureLod(wind,ray.zy*.84,0.).a;
    col+=vec3(.09)*smoothstep(.972,1.,sparkle);
    if(stage==2){
        float x=uv.x-.43;
        float limb=.69-(t-15.)*.028-x*.15-x*x*.26;
        float h=limb-uv.y;
        float rim=exp(-38.*abs(h));
        col+=vec3(.057,.129,.62)*exp(-33.*abs(h));
        if(h>0.){
            vec2 q=vec2(x*.5,1.1*sqrt(h)+t*.014);
            vec4 m=texture(wind,q*.57);
            vec4 m2=texture(wind,q*vec2(.83,1.97)+.2);
            vec3 sea=vec3(.043,.121,.265)*(1.-.49*h);
            vec3 haze=vec3(.88,.77,.80);
            vec3 cloud=vec3(.96,.937,.918)*pow(m.g,1.4);
            col=mix(sea,cloud,sat(m.r+m2.r*.37-.28));
            col=mix(col,haze,.50*exp(-6.*h));
            col+=vec3(.96,.71,.55)*(.36*exp(-len2(vec2(uv.x-.98,h-.22))*17.));
        }
        return col+vec3(.34,.33,.46)*rim;
    }
    // The tether's axis fixes the apparent centre of the planet.
    float r=.216;
    vec2 p=vec2(-ray.y,ray.z)/r;
    float a=length(p);
    if(a>1.){
        return col+vec3(.031,.158,.47)*exp(-160.*(a-1.))*sat(.66+.63*p.x);
    }
    float z=sqrt(max(0.,1.-dot(p,p)));
    float u=atan(p.x,z)*.159155+.73-.0018*(t-21.);
    float v=.53-asin(clamp(p.y,-1.,1.))*.31831;
    vec4 albedo=texture(earth,vec2(u,v));
    float d=dot(vec3(p,z),normalize(vec3(.92,.26,.14)));
    float limb=pow(1.-z,3.);
    vec3 lit=albedo.rgb*albedo.rgb*max(.002,d)*1.34;
    lit+=vec3(.66,.20,.037)*albedo.a*sat(.31-d);
    lit+=vec3(.031,.194,.635)*limb*sat(.63+d);
    lit+=vec3(.055,.025,.012)*exp(-13.*abs(d))*sat(p.y+.1);
    return lit+.001;
}
float linearZ(vec2 coord){return .10001/(1.0001-texture(dist,coord).x);}
float occlusion(float z){
    float acc=0.;
    for(int i=0;i<8;i++){
        float f=float(i);
        vec2 radius=px*(2.+mod(f*5.,9.));
        float dz=z-linearZ(uv+vec2(cos(2.399*f),sin(2.399*f))*radius);
        acc+=smoothstep(.0005,.008,dz/z)*(1.-smoothstep(.02,.081,dz/z));
    }
    return 1.-acc*.068;
}
vec3 plume(vec3 ray,float stop,vec2 loc){
    vec2 axis=loc-eye.xy;
    float travel=dot(axis,ray.xy)/max(dot(ray.xy,ray.xy),.001);
    if(travel>stop+.09 || travel<0.)return vec3(0);
    float h=height-3.67-(eye.z+ray.z*travel);
    if(h<-.03 || h>32.)return vec3(0);
    float r=length(ray.xy*travel-axis);
    if(r>5.)return vec3(0);
    float power=smoothstep(4.3,4.87,t);
    float pulse=texture(wind,vec2(loc.x+t*.138,h*.074-t*1.47)).b;
    float radius=.431+.027*h+.13*(pulse-.5);
    float axial=exp(-.105*h)*smoothstep(31.,19.,h)*power;
    float core=exp(-pow(r/radius,2.2))*(2.3+2.*pulse);
    float glow=exp(-r/(radius*1.71));
    vec3 hot=mix(vec3(6.,3.2,1.3),vec3(.52,.17,.048),smoothstep(0.,10.,h));
    return (core*hot+glow*vec3(1.49,.68,.246))*axial;
}
void main(){
    vec3 view=normalize(vec3((uv-.5)*vec2(1.,.5625),-focal));
    vec3 ray=camera*view;
    vec4 steel=textureLod(picture,uv,1.);
    float z=linearZ(uv);
    vec3 col=steel.rgb*occlusion(z);
    if(steel.a<.998) col+=(1.-steel.a)*(stage<2?air(ray):space(ray));
    if(stage<3 && t>4.29){
        float stop=z/(-view.z);
        for(int j=0;j<4;j++){
            vec2 loc=vec2((j%2==0?-9.:9.),(j<2?-2.65:2.65));
            col+=plume(ray,stop,loc);
        }
        if(stage==0){
            vec4 noise=texture(wind,uv*.55+vec2(t*.03,t*.062));
            float fog=smoothstep(4.44,5.68,t)*(1.-smoothstep(7.,9.9,t));
            float energy=sat((.39-uv.y)*2.+noise.b*.35);
            col=mix(col,vec3(1.33,.867,.48)*(noise.g+.31),fog*energy*sat(stop*.053));
        }
        if(stage==1){
            float density=smoothstep(10.,11.53,t)*(1.-smoothstep(11.75,14.1,t));
            vec4 bank=texture(wind,uv*.5+vec2(.1,.15*t));
            col=mix(col,vec3(.95,.88,.83)*bank.g,(bank.r*.42+.43)*density);
        }
    }
    vec3 halo=textureLod(picture,uv,3.5).rgb*.046+textureLod(picture,uv,5.).rgb*.042;
    col+=halo;
    col*=1.02-.64*len2(uv-.5);
    col=max(vec3(0),col*.86);
    col=clamp((col*(2.51*col+.03))/(col*(2.43*col+.59)+.14),0.,1.);
    col=pow(col,vec3(.46));
    float grain=textureLod(wind,uv*vec2(.625,.3515625)+fract(t*.25),0.).a;
    col+=(grain-.5)*.012;
    frag=vec4(col*smoothstep(0.,.62,t)*(1.-smoothstep(28.6,30.,t)),1.);
}
