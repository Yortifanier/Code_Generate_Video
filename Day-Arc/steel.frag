uniform vec3 eye,sun,offset;
uniform float height,t;
uniform int stage;
uniform mat4 shadow0,shadow1;
uniform sampler2DShadow map0,map1;
uniform sampler2D wind;
in vec3 normal,point;
in vec4 base;
in vec2 spec;
out vec4 frag;

float shadow(sampler2DShadow tex,mat4 transform,vec3 p,vec3 n,float bias){
    vec3 l=(transform*vec4(p+n*bias,1.)).xyz*.5+.5;
    if(max(abs(l.x-.5),abs(l.y-.5))>.498 || abs(l.z-.5)>.5)return 1.;
    l.z-=.00023;
    return texture(tex,l);
}
void main(){
    vec3 v=normalize(eye-point),n=normalize(normal);
    if(dot(n,v)<0.)n=-n;
    vec3 q=point-offset;
    float key=stage==0 || stage==3? shadow(map0,shadow0,point,n,stage==3?.061:.033):1.;
    if(stage!=3) key*=shadow(map1,shadow1,point-vec3(0,0,height),n,.012);
    float ndl=max(0.,dot(n,sun)), ndv=max(0.,dot(n,v));
    float fres=pow(1.-ndv,4.);
    float metallic=spec.x, roughness=spec.y;
    vec3 reflected=reflect(-v,n);
    vec2 uv=vec2(q.x-.67*q.y,q.z-.73*q.y);
    vec4 grit=texture(wind,uv*.044);
    vec3 body=base.rgb*(.86+.14*grit.b+.09*grit.a);
    float gloss=pow(max(0.,dot(sun,reflected)),mix(170.,12.,roughness));
    float halo=pow(max(0.,dot(normalize(v+sun),n)),14.);
    vec3 sky=stage==0?vec3(.138,.176,.255):vec3(.078,.119,.226);
    vec3 light=vec3(1.,.843,.655);
    if(stage>0)light=vec3(1.,.96,.92);
    float env=stage==0?.52+.37*n.z:.51-.32*n.z;
    vec3 c=body*sky*env;
    c+=key*light*ndl*(body*(stage==0?1.75:2.1)+mix(vec3(.57),body,metallic)*(4.*gloss+.26*halo));
    c+=mix(vec3(.34),body,metallic)*sky*((.21+.72*fres)*smoothstep(-.5,.74,reflected.z));
    if(stage==0){
        c+=body*vec3(.20,.085,.036)*max(0.,-n.z);
        float d=length(point-eye);
        c=mix(c,vec3(.51,.51,.54),.059*smoothstep(30.,83.,d));
        if(point.z<.13)c*=.53+.47*grit.g;
    }
    if(stage!=3){
        vec3 delta=vec3(9.,2.65,height-4.8)-vec3(abs(point.xy),point.z);
        float e=smoothstep(4.34,4.94,t)*(.93+.07*sin(t*33.));
        c+=e*vec3(1.,.41,.103)*(body+.17)*(19./(dot(delta,delta)+2.))*(.28+.72*max(0.,-n.z));
    }
    c*=stage==3?.68:(stage==0&&offset.z==0.?.62:.81);
    if(base.a>.5)c+=base.rgb*6.;
    frag=vec4(c,1.);
}
