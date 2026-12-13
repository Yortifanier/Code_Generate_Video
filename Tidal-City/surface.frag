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
 if(part==2){emit=pigment*(1.75+night*2.76);rough=.24;}
 if(part==3){rough=.13;metal=.56;}
 if(part==4){
  vec2 grid=uv/vec2(1.46,3.31);
  vec2 a=fract(grid);
  float b=texture(pattern,(floor(grid)+vec2(17.,-42.)*fract(P.x*.04+P.y*.03-grid.x*.07))/256.).r;
  float tile=texture(pattern,(floor(grid)+.5)/256.).x;
  float frame=smoothstep(.008,.069,min(a.x,1.-a.x))*smoothstep(.06,.17,min(a.y,1.-a.y));
  float lit=smoothstep(.62,.83,tile);
  vec3 window=mix(vec3(1.,.51,.18),vec3(.38,.84,1.),step(.835,tile));
  emit=window*(.051+night*1.25)*lit*frame*(.18+.85*tile);
  emit*=mix(.28,1.,step(.088,a.y));
  k*=.34+.47*frame+tile*.36;
  metal=.23+.31*frame; rough=.21;
  if(a.y<.036)k=mix(k,vec3(.36,.38,.36),.5);
 }
 if(part==5){ // glazed panels and ribbed translucent skylights
  emit=k*.74;metal=.21;rough=.2;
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
 outColor=vec4(haze(rgb,I,dist),1.);
 outFlow=vec4((gl_FragCoord.xy/pixels-(prior.xy/prior.w*.5+.5))*pixels,dist,0);
}
