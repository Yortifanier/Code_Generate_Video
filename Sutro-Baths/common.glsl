uniform vec3 eye,SUN;
uniform float night,time;
uniform vec2 pixels;
uniform sampler2D pattern;
uniform int historic;
vec3 lightColor(){
 return mix(vec3(1.62,1.30,.94),vec3(.14,.23,.47),night);
}
vec3 zenith(){return mix(vec3(.117,.312,.445),vec3(.005,.010,.044),night);}
vec3 horizon(){return mix(vec3(.93,.829,.657),vec3(.063,.049,.162),night);}
vec3 skyLight(vec3 dir){
 float sun=max(0.,dot(SUN,dir));
 vec3 z=mix(horizon(),zenith(),smoothstep(-.06,.59,dir.z));
 z+=vec3(.87,.139,.12)*sin(night*3.14)*pow(max(0.,1.-dir.z),3.)*.76;
 return z+pow(sun,14.)*lightColor()*.55*(1.-night);
}
vec3 haze(vec3 rgb,vec3 ray,float dist){
 float f=1.-exp(-dist*(historic==1?.0029:.0041));
 vec3 mist=mix(vec3(.32,.43,.545),vec3(.042,.057,.162),night);
 mist+=pow(max(0.,dot(ray,SUN)),4.)*lightColor()*.32;
 mist+=sin(night*3.14)*vec3(.52,.088,.123);
 return mix(rgb,mist,min(1.,f*f*.79+f*.41));
}
