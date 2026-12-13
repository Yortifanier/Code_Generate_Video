in vec2 v;uniform mat3 invCam; uniform mat4 lastVP;
uniform sampler2D mirror;
layout(location=0) out vec4 color;
layout(location=1) out vec4 vel;
void main(){
 vec3 raw=invCam*vec3(v*2.-1.,1.);
 if(raw.z>=-.001)discard;
 float axisZ=-eye.z/raw.z;
 if(axisZ>1498.)discard;
 vec3 I=normalize(raw),P=eye+raw*axisZ;
 vec2 d=P.xy;
 vec2 f=texture(pattern,d*vec2(.014,.053)+vec2(time*.017,.032*time)).gb-.5;
 f+=texture(pattern,d*vec2(.038,.146)-vec2(.031*time,time*.069)).bg*.4-.2;
 float fres=.34+.57*pow(1.+I.z,4.);
 vec3 n=normalize(vec3(f*.32,1.));
 vec3 wave=texture(mirror,clamp(v+f*vec2(.016,.064),.002,.998)).rgb;
 vec3 water=historic==1?vec3(.031,.234,.225):vec3(.009,.151,.2);
 if(historic==1 && (abs(P.x)>36.||abs(P.y)>53.))water=vec3(.029,.116,.16);
 vec3 base=water*(1.+f.y*1.64)*(1.-night*.87);
 float spec=pow(max(0.,dot(reflect(I,n),SUN)),381.);
 vec3 res=mix(base,wave,fres)+spec*vec3(2.7,1.83,.91);
 bool sea=(abs(P.x)>36.||abs(P.y)>53.||historic==2);
 if(!sea){
   float c=texture(pattern,d*.123+f*.084-time*.012).b;
   float net=1.-smoothstep(.0,.074,abs(c-.5));
   res+=vec3(.02,.125,.104)*net*(1.-fres);
 }else{
   float edge=abs(P.x+40.);
   float foam=1.-smoothstep(0.,.47,abs(sin(.57*edge+time*.83+f.y*1.7)));
   res+=vec3(.61,.63,.59)*foam*(1.-smoothstep(.0,11.,edge+f.x*5.))*smoothstep(.0,.29,f.x+.12);
 }
 color=vec4(mix(res,horizon(),smoothstep(480.,1300.,axisZ)),1.);
 vec4 last=lastVP*vec4(P,1.);
 vel=vec4((v-(last.xy/last.w*.5+.5))*pixels,axisZ*length(raw),0.);
 gl_FragDepth=(1500.-525./axisZ)/1499.65;
}
