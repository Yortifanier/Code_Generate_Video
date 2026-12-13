#version 330
out vec2 v;
void main(){
 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(v*2.-1.,1.,1.);
}
