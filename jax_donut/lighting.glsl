// OpenGL normal maps and packed occlusion/roughness/metalness in linear space.
uniform sampler2D normalMap,armMap;
uniform bool mapped,night;
uniform int emission;
uniform int lampCount;
uniform vec4 lamps[24];
uniform vec3 lampColors[24];
vec3 nightSky(vec3 r) {
 vec2 st=vec2(atan(r.x,-r.z),r.y)*190.;
 float star=step(.994,hash2(floor(st)))*(1.-smoothstep(.02,.20,length(fract(st)-.5)));
 return mix(vec3(.19,.26,.47),vec3(.018,.042,.135),smoothstep(.0,.6,r.y))
    +star*.68+vec3(.10,.11,.17)*smoothstep(.48,.78,weather(st*.026));
}
vec3 normalAt(vec3 n,vec2 uv){
 vec3 x=dFdx(P),y=dFdy(P);
 vec2 a=dFdx(uv),b=dFdy(uv);
 float det=a.x*b.y-b.x*a.y;
 vec3 t=(x*b.y-y*a.y)*sign(det);
 if(dot(t,t)<1e-13)return n;
 t=normalize(t-n*dot(t,n));
 vec3 bitangent=normalize(cross(n,t))*sign(dot(cross(n,t),y*a.x-x*b.x)*det);
 vec3 m=texture(normalMap,uv).rgb*2.-1.;
 return normalize(n*m.z+.72*(t*m.x-bitangent*m.y));
}
const float PI=3.14159265;
vec3 brdf(vec3 base,vec3 n,vec3 v,vec3 l,vec3 arm){
 vec3 h=normalize(v+l);
 float nv=max(.001,dot(n,v)),nl=max(0.,dot(n,l)),nh=max(0.,dot(n,h));
 float r=max(.18,arm.g),a2=r*r*r*r,k=(r+1.)*(r+1.)*.125;
 float denom=nh*nh*(a2-1.)+1.;
 float D=a2/(PI*denom*denom);
 float G=nv/(nv*(1.-k)+k)*nl/(nl*(1.-k)+k);
 vec3 F0=mix(vec3(.04),base,arm.b);
 vec3 F=F0+(1.-F0)*pow(1.-clamp(dot(v,h),0.,1.),5.);
 return nl*((1.-F)*(1.-arm.b)*base/PI+D*G*F/max(.001,4.*nv*nl));
}
uniform sampler2DShadow localDepth;
float visibility(int i,vec3 n){
 vec3 d=P+n*.025-lamps[i].xyz;
 vec3 a=abs(d);
 int axis=a.x>=max(a.y,a.z)?0:(a.y>=a.z?1:2);
 float z=a[axis],far=lamps[i].w;
 if(z<.15)return 1.;
 int face=axis*2+(d[axis]<0.?1:0);
 vec2 st=(axis==0?d.zy:(axis==1?d.xz:d.xy))*.5/z+.5;
 vec2 dim=vec2(textureSize(localDepth,0));
 float tile=dim.x/12.;
 vec2 origin=vec2((i%2)*6+face,i/2)*tile;
 float slope=1.-abs(dot(normalize(d),n));
 float compare=far/(far-.1)*(1.-.1/max(.101,z-.018-z*(.003+.012*slope)));
 float sum=0.;
 for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
   vec2 q=origin+clamp(st*tile+vec2(x,y),vec2(.6),vec2(tile-.6));
   sum+=texture(localDepth,vec3(q/dim,compare));
 }
 return sum/9.;
}
vec3 illuminate(vec3 color,vec3 n,vec3 v,vec3 l,float shade,vec3 arm){
 vec3 base=pow(max(color,vec3(0.)),vec3(2.2));
 vec3 ambient=night?(domestic?vec3(.16,.115,.105):vec3(.045,.076,.18)):vec3(.29,.34,.42);
 ambient*=1.+.27*n.y;
 vec3 indirect=mix(base,vec3(.16)+.65*base,arm.b)*ambient*arm.r;
 vec3 radiance=indirect;
 if(!night)radiance+=brdf(base,n,v,l,arm)*vec3(3.45,3.02,2.54)*shade;
 else radiance+=brdf(base,n,v,normalize(vec3(.4,.8,-.5)),arm)*vec3(.11,.19,.45);
 for(int i=0;i<lampCount;i++){
   vec3 delta=lamps[i].xyz-P;
   float d2=dot(delta,delta);
   float falloff=max(0.,1.-d2/(lamps[i].w*lamps[i].w));
   if(falloff>0.)radiance+=visibility(i,n)*brdf(base,n,v,normalize(delta),arm)*lampColors[i]*falloff*falloff/(1.+d2);
 }
 if(night)radiance+=base*max(dot(n,v),0.)*(kind==3.?.46:.18)*exp(-.041*length(eye-P));
 radiance*=.72+.28*smoothstep(0.,.62,P.y);
 vec3 rgb=pow(max(radiance,vec3(0.)),vec3(1./2.2));
 rgb=min(rgb,vec3(.83))+.17*(1.-exp(-max(rgb-.83,vec3(0.))*5.88));
 if(night && domestic && length(vec3(abs(P.x)-5.5,P.y-7.83,P.z+2.7))<.49)rgb=vec3(1.,.88,.56);
 if(night && emission==1)rgb=vec3(1.,.72,.35)*(.17+.83*step(.39,hash2(floor(P.xz*.32)+floor(P.y/5.))));
 if(night && emission==2)rgb=vec3(1.,.72,.31);
 if(night && emission==3)rgb=mix(color,vec3(1.,.52,.11),.43);
 return mix(rgb,night?vec3(.14,.19,.36):vec3(.65,.83,1.),.33*smoothstep(22.,92.,length(eye-P)));
}
