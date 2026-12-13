#version 330
in vec2 v;out vec4 color;
uniform sampler2D source;
uniform vec2 offset;
uniform int extract;
void main(){
 vec3 c=vec3(0);
 for(int i=-4;i<=4;i++){
  vec3 p=texture(source,v+float(i)*offset).rgb;
  if(extract==1)p=max(p-.92,vec3(0));
  c+=p*(5.-abs(float(i)))*.04;
 }
 color=vec4(c,1.);
}
