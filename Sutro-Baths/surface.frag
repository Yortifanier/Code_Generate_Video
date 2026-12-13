in vec3 P,N,pigment,Lspace;
in vec4 indirect,prior; in vec2 uv; flat in int part;
layout(location=0) out vec4 outColor;
layout(location=1) out vec4 outFlow;
uniform sampler2DShadow shadows;
uniform int mir;
float shadow(vec3 N){
 if(any(greaterThan(abs(Lspace.xy-.5),vec2(.499))))return .91;
 float bias=(.00021+.00058*(1.-abs(dot(SUN,N))));
 return texture(shadows,vec3(Lspace.xy,Lspace.z-bias));
}
void main(){
 if(mir==1 && P.z<-.02)discard;
 vec3 I=P-eye;float dist=length(I);I/=dist;
 vec3 n=normalize(N);if(dot(I,n)>0.)n=-n;
 vec3 reflected=reflect(I,n);
 float fres=pow(1.-abs(dot(n,I)),4.);
 vec3 k=pigment*pigment;
 vec3 emit=vec3(0);
 float rough=.58,metal=.08;
 if(part==1){metal=.35;rough=.34;}
 if(part==2||part==3){emit=pigment*2.17;rough=.19;}
 if(part==5){
  vec2 q=uv/vec2(.474,.837);
  vec2 grid=abs(fract(q)-.5);
  vec2 aa=clamp(fwidth(q)*.72,.008,.40);
  vec2 joint=smoothstep(vec2(.46)-aa,vec2(.48)+aa,grid);
  float pane=1.-max(joint.x,joint.y);
  float dirt=.43+.28*texture(pattern,(floor(q)+.5)/256.).x+.25*texture(pattern,P.xy*.024+P.z*.019).g;
  float inside=step(eye.x,60.)*step(-36.,eye.x)*step(abs(eye.y),53.38)*step(eye.z,18.0);
  vec3 lamp=mix(vec3(.47,.75,.84),vec3(1.84,1.64,1.35),clamp(dot(I,SUN)*1.15+.24,0.,1.));
  emit=k*dirt*pane*(.19+inside*1.69)*lamp;
  k*=.14+.50*pane*dirt;metal=.38;rough=.23;
 }
 if(part==7){
  vec2 w=uv*vec2(.038,.28);
  k*=.74+.39*texture(pattern,w).g+.087*texture(pattern,w*vec2(.7,8.)).b;
  k*=.68+.32*smoothstep(0.,.047,fract(uv.y*3.91));rough=.47;
 }
 if(part==8){
  float l=texture(pattern,P.xy*.033+P.zz*.04).g;
  k*=.59+.51*l+.45*texture(pattern,P.xy*.19+P.zz*.21).b;
  if(P.z<1.2)k*=.49+.51*smoothstep(.09,.95,P.z);
 }
 if(part==9){
  vec2 tiles=fract(uv*vec2(2.5,2.5));
  k*=.67+.33*smoothstep(0.,.05,min(tiles.x,tiles.y));metal=.17;rough=.46;
 }
 if(part==6){ // masonry joints
  vec2 q=uv*vec2(3.,7.);q.x+=mod(floor(q.y),2.)*.5;
  vec2 f=fract(q);
  k=mix(k*1.43,k*(.83+texture(pattern,(floor(q)+.5)/256.).x*.27),smoothstep(.0,.072,min(f.x,f.y)));
 }
 float sunlit=max(dot(n,SUN),0.)*shadow(n);
 vec3 sky=skyLight(reflected);
 vec3 ibl=sky*mix(.16,.69,smoothstep(-.17,.49,reflected.z))*(.62+.38*indirect.a);
 vec3 fill=mix(vec3(.21,.25,.31),vec3(.51,.62,.78),n.z*.5+.5);
 vec3 ambient=fill*(.36+.64*indirect.w)*mix(.74,.148,night);
 vec3 diffuse=k*(ambient+indirect.rgb*(.24-.135*night)+lightColor()*sunlit);
 float spec=pow(max(0.,dot(reflected,SUN)),mix(218.,25.,rough));
 vec3 rgb=mix(diffuse,ibl*(k*.69+.28),metal*(.65+fres*.67)) +emit;
 rgb+=lightColor()*spec*(metal*1.77+.08)*sunlit;
 if(historic==1 && P.z>=0.&&P.z<4.)rgb+=vec3(.012,.071,.085)*(4.-P.z)*max(-n.z,.17);
 if(historic==1 && P.z<4.4 && abs(P.x)<36. && abs(P.y)<54.){
   float c=texture(pattern,(P.xy+P.z*.51)*.102+time*.016).b;
   float caustic=1.-smoothstep(.0,.091,abs(c-.45));
   rgb+=vec3(.02,.165,.17)*caustic*(.94-.2*P.z)*(.81-n.z*.41);
 }
 outColor=vec4(haze(rgb,I,dist),1.);
 outFlow=vec4((gl_FragCoord.xy/pixels-(prior.xy/prior.w*.5+.5))*pixels,dist,0);
}
