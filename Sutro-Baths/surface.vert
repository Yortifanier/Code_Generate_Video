#version 330
in vec3 pos,normal,albedo; in vec2 tc; in float material; in vec4 bounce;
uniform mat4 model,VP,shadowVP,lastMVP;
out vec3 P,N,pigment,Lspace;out vec4 indirect,prior;out vec2 uv;flat out int part;
void main(){
 vec4 p=model*vec4(pos,1); P=p.xyz; N=mat3(model)*normal;
 indirect=bounce; pigment=albedo;uv=tc;part=int(material+.5);
 gl_Position=VP*p;prior=lastMVP*vec4(pos,1);Lspace=(shadowVP*p).xyz*.5+.5;
}
