in vec2 v;uniform mat3 invCam;
layout(location=0) out vec4 color;
layout(location=1) out vec4 vel;
void main(){
 vec3 ray=normalize(invCam*vec3(v*2.-1.,1.));
 vec3 sky=skyLight(ray);
 vec2 uv=ray.xy/max(ray.z+.065,.04)*.069+time*vec2(.0008,-.00024);
 vec3 field=texture(pattern,uv).rgb;
 float noise=field.g*.72+field.b*.28;
 float cloud=smoothstep(.46,.69,noise)*smoothstep(-.05,.18,ray.z);
 sky=mix(sky,mix(vec3(1.32,1.11,.94),vec3(.129,.11,.224),night),cloud*.77);
 float sun=max(0.,dot(ray,SUN));
 sky+=lightColor()*(smoothstep(.99967,.99982,sun)*4.+.73*pow(sun,126.)+.86*pow(sun,600.))*(1.-night);
 sky+=vec3(.43,.58,.87)*step(.995,texture(pattern,ray.xy*3.1).x)*night;
 color=vec4(sky,1.);vel=vec4(0.,0.,1000.,0.);
}
