#version 330
uniform sampler2D hdr,flow,bloom;
uniform vec2 pixels;
uniform float focus,aperture,exposure,shutter,fade;uniform int historic;
in vec2 v;out vec4 color;
void main(){
 vec3 q=texture(flow,v).xyz;
 float coc=min(5.5,abs(focus/max(.4,q.z)-1.)*aperture);
 vec2 mv=clamp(q.xy*shutter,vec2(-22),vec2(22));
 vec3 base=texture(hdr,v).rgb;
 if(dot(mv,mv)+coc*coc>.53){
  vec2 p=vec2(.86,.32)*coc;
  for(int i=0;i<6;i++){
   vec2 tap=(mv*(float(i)*.1667-.42)+p)/pixels;
   base+=texture(hdr,v+tap).rgb;
   p=mat2(-.69,.61,-.61,-.69)*p;
  }
  base*=.14285714;
 }
 vec3 a=texture(bloom,v).rgb;
 base=(base+.31*a)*exposure;
 base=base*(1.48*base+.08)/(base*(1.37*base+.48)+.184);
 base=pow(max(base,vec3(0)),vec3(.524));
 base=mix(vec3(dot(base,vec3(.2126,.7152,.0722))),base,1.17);
 if(historic==1)base=base*vec3(1.02,.96,.85)+vec3(.013,.016,.019);
 vec2 uv=v-.5;
 base*=1.023-.54*dot(uv,uv);
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
 color=vec4((base+.016*grain)*fade,1.);
}
