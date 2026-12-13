in vec2 v;uniform mat3 invCam; uniform mat4 lastVP;
uniform sampler2D mirror;
uniform vec4 ferries[4];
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
 vec3 water=historic==1?vec3(.043,.31,.306):vec3(.009,.151,.2);
 if(historic==1 && (abs(P.x)>54.5||abs(P.y)>66.))water=vec3(.029,.116,.16);
 vec3 base=water*(1.+f.y*1.64)*(1.-night*.87);
 float spec=pow(max(0.,dot(reflect(I,n),SUN)),381.);
 vec3 res=mix(base,wave,fres)+spec*vec3(2.7,1.83,.91);
 if(historic==0 && abs(P.x)<34.){
  for(int i=0;i<4;i++){
   vec4 b=ferries[i]; vec2 gap=b.xy-P.xy;float l=dot(gap,b.zw)-4.75;float x=abs(dot(gap,vec2(-b.w,b.z)));
   float fr=abs(x-(1.61+l*.21+f.y));
   float foam=smoothstep(.0,5.,l)*(1.-smoothstep(6.,31.,l))*(1.-smoothstep(.1,1.42,fr));
   res+=vec3(.42,.7,.77)*foam*(.64+f.x*1.55);
  }
 }
 if(historic==1)res+=vec3(.07,.17,.18)*smoothstep(.12,.43,f.y);
 color=vec4(mix(res,horizon(),smoothstep(480.,1300.,axisZ)),1.);
 vec4 last=lastVP*vec4(P,1.);
 vel=vec4((v-(last.xy/last.w*.5+.5))*pixels,axisZ*length(raw),0.);
 gl_FragDepth=(1500.-525./axisZ)/1499.65;
}
