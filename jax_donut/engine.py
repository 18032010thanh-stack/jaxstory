import os
os.environ.setdefault('LP_NUM_THREADS','4')
import moderngl as gl, numpy as np, cv2, math, json,random
from math import sin,cos,pi,radians,sqrt
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageColor
cv2.setNumThreads(1)
ctx=gl.create_standalone_context(backend='egl')
I=np.eye(4,dtype='f')
def T(x=0,y=0,z=0):
 m=I.copy();m[:3,3]=(x,y,z);return m
def S(x,y=None,z=None):
 m=I.copy();m[0,0]=x;m[1,1]=x if y==None else y;m[2,2]=x if z==None else z;return m
def rot(d,i,j):
 c,s=cos(radians(d)),sin(radians(d));m=I.copy();m[i,i]=m[j,j]=c;m[i,j]=-s;m[j,i]=s;return m
def X(d):return rot(d,1,2)
def Y(d):return rot(d,2,0)
def Z(d):return rot(d,0,1)
def unit(v):return v/np.linalg.norm(v)
def look(pos,at):
 z=unit(np.array(pos)-at);x=unit(np.cross([0,1,0],z));v=I.copy();v[:3,:3]=[x,np.cross(z,x),z];return v@T(*-np.array(pos))
def camera(at,width,yaw=0,elev=0,roll=0,lens=.5):
 global eye,VP
 eye=(T(*at)@Y(yaw)@X(-elev)@T(0,0,width/lens))[:3,3]
 p=np.array([[2/lens,0,0,0],[0,1.125/lens,0,0],[0,0,-1.00067,-.100033],[0,0,-1,0]],dtype='f')
 VP=p@Z(roll)@look(eye,at)
L=unit(np.array([-0.38,1.0,0.48]))
light=S(.017,.017,-.012)@look(L*30+[0,6,-8],[0,6,-8])
vs='''#version 330
in vec3 pos,norm;in vec2 uv;
uniform mat4 vp,model;
out vec3 P,N,localPos;out vec2 tc;
void main(){vec4 p=model*vec4(pos,1);gl_Position=vp*p;P=p.xyz;localPos=pos;N=transpose(inverse(mat3(model)))*norm;tc=uv;}'''
fs='''#version 330
in vec3 P,N,localPos;in vec2 tc;
uniform vec3 eye,col;
uniform mat4 light;
uniform sampler2D tex;
uniform sampler2D mirrorMap;
uniform bool reflecting, domestic;
uniform sampler2DShadow sh;
uniform float kind;
out vec4 f;
float hash2(vec2 p){
 vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
float skyNoise(vec2 p){
 vec2 u=fract(p),i=floor(p);
 u=u*u*(3.-2.*u);
 return mix(mix(hash2(i),hash2(i+vec2(1,0)),u.x),
            mix(hash2(i+vec2(0,1)),hash2(i+1.),u.x),u.y);
}
float weather(vec2 p){
 return .58*skyNoise(p)+.26*skyNoise(2.13*p+8.)+.11*skyNoise(4.4*p)+.05*skyNoise(9.*p);
}
vec3 skyDay(vec3 r){
 float y=r.y;
 vec3 blue=mix(vec3(.53,.82,1.),vec3(.045,.41,.89),smoothstep(-.04,.56,y));
 vec2 p=vec2(atan(r.x,-r.z)*4.6,y*13.)+vec2(8.2,13.);
 float a=weather(p);
 float base=weather(p+vec2(.06,.32));
 float mass=smoothstep(.545,.57,a)*smoothstep(-.025,.10,y);
 float sun=smoothstep(.0,.16,a-base);
 vec3 cloud=mix(vec3(.82,.90,.99),vec3(1.,.992,.955),sun);
 return mix(blue,cloud,mass);
}
void main(){
 if(reflecting && P.y < -1.225)discard;
 vec3 n=normalize(N),v=normalize(eye-P),l=normalize(vec3(-.38,1.,.48));
 vec2 uv=tc;
 if(kind<=-6.){
  uv=abs(n.y)>.6?P.xz:vec2(abs(n.x)>.6?P.z:P.x,P.y);
  uv/=kind==-6.?10.:(kind==-7.?4.4:2.6);
 }
 if(kind==-2.)uv=P.xz/12.;
 if(kind==-5.)uv=vec2(abs(n.x)>.5?P.z:P.x,P.y)/6.;
 if(kind==2.)uv=fract(uv);
 if(kind==3.)uv=clamp(uv,0.001,.999);
 vec4 t=texture(tex,uv);
 vec3 c=mix(col,t.rgb*col,t.a);
 if(kind==3.)c=mix(col,t.rgb,t.a);
 if(kind==1. && max(abs(P.x),abs(P.z))>64.9){f=vec4(night?nightSky(-v):skyDay(-v),1);return;} if(kind==1. && night && emission==4){f=vec4(.085,.15,.32,1);return;} if(kind==1.){f=vec4(c*vec3(.84,.82,.85),1);return;}
 if(kind>=4.){
  vec3 ray=reflect(-v,n);
  float k=ray.y+.45*ray.x;
  float strip=abs(fract((ray.x+.35*ray.y)*1.47)-.5);
  float glare=1.-smoothstep(.03,.12,strip);
  float glint=pow(max(dot(ray,normalize(vec3(-.27,.54,.82))),0.),62.);
  vec3 silver=mix(vec3(.15,.14,.21),vec3(.96,.96,.99),.48+.43*sin(8.*k+1.));
  float band=pow(max(0.,cos(16.*k+.35)),24.);
  silver+=.32*glare+.28*glint+.24*band;
  silver=mix(silver,silver*vec3(.7,.9,1.15),.26+.22*sin(11.*ray.y));
  silver+=vec3(.22,.08,.03)*pow(max(0.,sin(k*10.)),6.);
  if(kind==6.){
   // Model the reflected pavilion behind the small table of the stone.
   vec3 r=refract(-v,n,1./1.765);
   vec2 loc=localPos.xy+vec2(.083,0.);
   vec2 q=loc+.105*r.xy;
   float wedge=floor((atan(q.y,q.x)+3.141593)*2.864789);
   float rad=length(q);
   float tri=floor(5.*rad+.62*sin(wedge*3.14159+1.57));
   float facet=fract(sin(wedge*12.21+tri*34.71)*452.99);
   float flash=pow(max(0.,sin(9.*ray.x+7.*ray.y+facet*16.)),8.);
   float ridge=pow(max(0.,cos(48.*rad+facet*4.+k*3.)),4.);
   float value=clamp(.09+.46*facet+.39*sin(11.*k+facet*3.)+.4*flash,0.,1.);
   vec3 gem=mix(vec3(.29,.002,.065),vec3(1.22,.006,.112),value);
   gem+=vec3(.27,.022,.038)*ridge+vec3(.95,.35,.21)*flash;
   gem+=vec3(1.5,1.17,1.29)*glint+vec3(.87,.61,.47)*band*.63;
   gem+=vec3(.28,.012,.21)*pow(1.-abs(dot(n,v)),2.);
   f=vec4(gem,1.);
  }
  else if(kind==4.)f=vec4(col*silver,1.);
  else {
   float red=.61+.32*sin(10.*k+2.)+.28*glare;
   float fire=.5+.5*cos(17.*ray.y+9.*ray.x+P.y*13.);
   vec3 gem=mix(vec3(.37,.001,.057),vec3(1.35,.026,.081),red*.75+.24*fire);
   gem+=vec3(.31,.085,.095)*band+vec3(1.1,.86,.67)*glint;
   f=vec4(gem,1.);
  }
  return;
 }
 if(kind==-3.){
  float u=fract((P.x-.42*P.y)*.18+.76*v.x);
  float sheen=.08+.1*(1.-smoothstep(.03,.056,abs(u-.35)))+.07*(1.-smoothstep(.005,.013,abs(u-.45)));
  f=vec4(.75,.9,1.,sheen);return;
 }

 if(kind==-5.){
  vec2 surface=vec2(abs(n.x)>.5?P.z:P.x,P.y);
  float tint=skyNoise(surface*1.4)*.045+hash2(floor(surface*29.))*.042;
  float course=mod(P.y,.77);
  float line=1.-smoothstep(.006,.018+fwidth(P.y),course);
  float eave=mod(7.-P.y,5.);
  float ao=mix(.71,1.,smoothstep(0.,1.12,eave));
  c*=ao*(.967+tint-.075*line);
 }else if(kind==-4.){
  // Water shading below uses the same light and shadow map as the quay.
 }else if(kind<0. && kind>-6.){
  float grain=fract(sin(dot(floor(P.xz*58.),vec2(27.19,31.11)))*1234.91);
  c+=.036*(grain-.5);
  if(kind==-1.){
   vec2 a=P.xz/vec2(2.25,1.45);
   a.x+=.5*mod(floor(a.y),2.);
   vec2 edge=abs(fract(a+.5)-.5);
   vec2 line=1.-smoothstep(vec2(.001),fwidth(a)+.003,edge);
   c*=1.-.27*max(line.x,line.y);
   c*=1.-.032*fract(sin(dot(floor(a),vec2(11.,7.)))*347.);
   c*=.84+.16*smoothstep(-3.,-1.9,P.z);
  }
 }
 vec3 arm=vec3(1.,.79,0.);
 if(mapped){
  arm=texture(armMap,uv).rgb;
  vec3 bump=normalAt(n,uv);
  n=normalize(mix(n,bump,kind==-2.?.55:1.));
  if(kind==-2.)c*=1.17;
 }
 vec3 q=(light*vec4(P+n*.009,1)).xyz*.5+.5;
 float d=dot(n,l);float shade=1.;
 if(all(lessThan(abs(q.xy-.5),vec2(.497)))){
 q.z-=.00032+.00055*(1.-abs(d));
 shade=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 shade+=texture(sh,q+vec3(float(i),float(j),0.)*.00029)/9.;
 }
 if(kind==-4.){
  vec2 cell=P.xz*vec2(.71,2.65);
  cell.y+=.24*sin(cell.x*1.7);
  vec2 id=floor(cell);
  float k=hash2(id+step(1.,fract(cell.x)+fract(cell.y))*11.);
  float wave=skyNoise(cell*vec2(.69,1.25))-.5;
  vec2 screen=gl_FragCoord.xy/vec2(textureSize(mirrorMap,0));
  vec2 wobble=vec2(.012*wave,.018*wave+.011*(k-.5));
  vec3 mirror=texture(mirrorMap,clamp(screen+wobble,.002,.998)).rgb;
  float shore=1.-smoothstep(0.,5.,P.z-16.);
  vec3 base=mix(vec3(.018,.46,.57),vec3(.09,.79,.73),shore);
  base*=.92+.15*k+.23*wave;
  float glancing=pow(1.-abs(v.y),2.);
  vec3 water=mix(base,mirror,.23+.41*glancing);
  water*=mix(vec3(.48,.62,.76),vec3(1.),shade);
  float crest=fract(cell.y+.12*k);
  float line=smoothstep(.65,.9,hash2(id))*smoothstep(.76,.94,crest);
  float foam=1.-smoothstep(.02,.17,abs(P.z-16.-.13*wave));
  water+=vec3(.51,.78,.79)*(.56*line+.38*foam)*(.3+.7*shade);
  if(night)water=mix(water*vec3(.13,.21,.35),mirror,.56);
  f=vec4(water,1.);return;
 }
 f=vec4(illuminate(c,n,v,l,shade,arm),1.);
}'''
from pathlib import Path
fs=fs.replace('void main(){',Path(__file__).with_name('lighting.glsl').read_text()+'\nvoid main(){')
prog=ctx.program(vertex_shader=vs,fragment_shader=fs)
dp=ctx.program(vertex_shader='''#version 330
in vec3 pos;uniform mat4 model,vp;
void main(){gl_Position=vp*model*vec4(pos,1);}''',fragment_shader='#version 330\nvoid main(){}')
prog['mirrorMap']=2;prog['tex']=0;prog['sh']=1;prog['light'].write(light.T.tobytes());dp['vp'].write(light.T.tobytes())
shadow=ctx.depth_texture((4096,4096));shadow.repeat_x=shadow.repeat_y=False
sf=ctx.framebuffer(depth_attachment=shadow)
prog['normalMap']=3;prog['armMap']=4
from point_shadows import ShadowAtlas
atlas_depth=ShadowAtlas(ctx)
prog['localDepth']=5
pbr_maps={}
def surface(key,normal,arm):
 for suffix,src in [('n',normal),('a',arm)]:
  name=str(src)
  if name not in texs:
   texture(name,Image.open(src).convert('RGB'))
   texs[name].repeat_x=texs[name].repeat_y=True
 pbr_maps[key]=(str(normal),str(arm))

def lighting(mode,lights):
 if mode not in ('day','night') or len(lights)>24:raise ValueError(mode)
 atlas_depth.lights=list(lights)
 prog['night'].value=mode=='night'
 positions=np.zeros((24,4),'f');colors=np.zeros((24,3),'f')
 for i,(xyz,radius,energy) in enumerate(lights):
  positions[i]=[*xyz,radius];colors[i]=energy
 prog['lamps'].write(positions.tobytes());prog['lampColors'].write(colors.tobytes())
 prog['lampCount'].value=len(lights)
emissions={rgbcode:i for i,colors in enumerate([[],['69979e','5799bf','214564'],['fff4b0','ffbe41'],['ff482a','f74726','ffb71e'],['97ddff']]) for rgbcode in colors}
texs={}; meshes={};queue=[]
def texture(name,img,mips=True):
 img=img.convert('RGBA');t=ctx.texture(img.size,4,img.tobytes())
 if mips:t.build_mipmaps()
 t.repeat_x=t.repeat_y=False
 texs[name]=t
texture('',Image.new('RGBA',(1,1),'white'))
def geo(name,pos,nor,uv,ind):
 a=np.hstack([np.array(i).reshape(-1,s) for i,s in zip((pos,nor,uv),(3,3,2))]).astype('f')
 b=ctx.buffer(a);idx=ctx.buffer(np.array(ind,'i'))
 meshes[name]=ctx.vertex_array(prog,[(b,'3f 3f 2f','pos','norm','uv')],idx),ctx.vertex_array(dp,[(b,'3f 20x','pos')],idx)
 atlas_depth.register(meshes[name],a[:,:3])
def grid(name,a):
 a=np.array(a);h,w=a.shape[:2]
 ids=[(k,k+1,k+w,k+w,k+1,k+w+1) for i in range(h-1) for j in range(w-1) for k in [i*w+j]]
 geo(name,a[:,:,:3],a[:,:,3:6],a[:,:,6:],ids)
def cube():
 V=[];N=[];U=[];idx=[]
 for m in [I,Y(90),Y(180),Y(-90),X(90),X(-90)]:
  k=len(V)
  for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:
   V.append((m@[x*.5,y*.5,.5,1])[:3]);N.append(m[:3,2]);U.append([.5+x*.5,.5-y*.5])
  idx.extend([k,k+1,k+2,k,k+2,k+3])
 geo('box',V,N,U,idx);geo('plane',V[:4],N[:4],U[:4],idx[:6])
cube()
def lathe(name,profile,segments,face=False):
 arr=[]
 for r,y,nr,ny in profile:
  row=[]
  for a in np.linspace(-pi,pi,segments+1):
   row.append([sin(a)*r,y,cos(a)*r,sin(a)*nr,ny,cos(a)*nr,.5+a/(2.20 if face else 2*pi),.5-y/(1.24 if face else 1)])
  arr.append(row)
 grid(name,arr)
lathe('head',[(0,-.65,0,-1),(.48,-.65,0,-1),(.58,-.62,.62,-.78),(.65,-.55,.94,-.38),(.665,-.47,1,0),(.665,.47,1,0),(.65,.55,.94,.38),(.58,.62,.62,.78),(.48,.65,0,1),(0,.65,0,1)],64,True)
lathe('cyl',[(0,-.5,0,-1),(.5,-.5,0,-1),(.5,-.5,1,0),(.5,.5,1,0),(.5,.5,0,1),(0,.5,0,1)],48)
lathe('ball',[(cos(a)*.5,sin(a)*.5,cos(a),sin(a)) for a in np.linspace(-pi/2,pi/2,15)],24)
@lru_cache(None)
def rgb(s):return tuple(x/255 for x in ImageColor.getrgb('#'+s))
def draw(g,m,c='ffffff',tex='',kind=0,cast=True):queue.append((meshes[g],m.T.tobytes(),rgb(c),tex,kind,cast))
def box(m,w,h,d,c,tex='',kind=0,cast=True):draw('box',m@S(w,h,d),c,tex,kind,cast)
def ball(m,w,h,d,c):draw('ball',m@S(w,h,d),c)
def cyl(m,w,h,d,c):draw('cyl',m@S(w,h,d),c)
def flat(m,w,h,tex):draw('plane',m@T(0,0,-.5)@S(w,h,1),'ffffff',tex,1,False)
def setup(w):
 global W,H,fbo,zbuf
 W=w;H=w*16//9;zbuf=ctx.depth_texture((W,H));fbo=ctx.framebuffer([ctx.texture((W,H),3)],zbuf)
 ctx.enable(gl.DEPTH_TEST)
def render(water_height=None):
 prog['domestic'].value=any(t.startswith('cc-modern_ceiling_lamp') for _,_,_,t,_,_ in queue)
 atlas_depth.draw(queue,dp)
 dp['vp'].write(light.T.tobytes())
 sf.use();sf.clear(depth=1.)
 mod=dp['model']
 for va,m,c,t,k,cast in queue:
  if cast:mod.write(m);va[1].render()
 if water_height is not None:
  reflection=ctx.texture((W,H),3)
  reflection.repeat_x=reflection.repeat_y=False
  flip=T(0,2*water_height,0)@S(1,-1,1)
  prog['reflecting'].value=True
  paint(VP@flip,(flip@np.append(eye,1))[:3],True)
  reflection.write(fbo.read(components=3,alignment=1),alignment=1)
  reflection.use(2)
 prog['reflecting'].value=False
 paint(VP,eye,False)
 if water_height is not None:reflection.release()
 queue.clear()
 image=np.frombuffer(fbo.read(components=3,alignment=1),np.uint8).reshape(H,W,3)
 # Paired depth samples cancel planar slopes and reject distant silhouettes.
 depth=.100033/(2.00067-2*np.frombuffer(zbuf.read(),np.float32).reshape(H,W))
 z=depth[::2,::2].copy()
 occ=np.zeros_like(z)
 for r in (3,9,18):
  pad=cv2.copyMakeBorder(z,r,r,r,r,cv2.BORDER_REPLICATE)
  def diff(y,x):
   delta=z-pad[r+y:r+y+len(z),r+x:r+x+z.shape[1]]
   return np.clip(delta/(.025*r+.03),-1,1)*np.clip(1.12-abs(delta)*.64,0,1)
  for dy,dx in [(r,0),(0,r),(r,r),(r,-r)]:
   occ+=np.maximum(0,diff(dy,dx)+diff(-dy,-dx))
 ao=cv2.resize(cv2.GaussianBlur(occ,(5,5),1.15),(W,H))
 ao*=np.clip((40.-depth)/12.,0.,1.)  # exclude sky panels and distant scenery from screen-space AO
 return (image*(1-np.minimum(.32,ao*.056))[:,:,None]).astype('uint8')[::-1].copy()
def material_key(t,k):
 if not t and k==-5 and 'wall' in pbr_maps:return 'wall'
 if not t and k==-2 and 'asphalt' in pbr_maps:return 'asphalt'
 return t

def paint(view,position,reflection):
 glow={rgb(k):val for k,val in emissions.items()}
 texs[''].use(3);texs[''].use(4)
 fbo.use();fbo.clear(.77,.85,.97)
 atlas_depth.depth.use(5)
 shadow.use(1);prog['vp'].write(view.T.tobytes());prog['eye'].value=tuple(position)
 mod=prog['model'];col=prog['col'];kind=prog['kind'];prev=None
 for va,m,c,t,k,cast in sorted(queue,key=lambda a:a[4]==-3):
  if reflection and k==-4:continue
  if k==-3:
   ctx.enable(gl.BLEND)
   ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
  prog['emission'].value=glow.get(c,0)
  t=material_key(t,k)
  if t!=prev:
   texs[t].use(0);prev=t
   prog['mapped'].value=t in pbr_maps
   if t in pbr_maps:
    normal,arm=pbr_maps[t]
    texs[normal].use(3);texs[arm].use(4)
  mod.write(m);col.value=c;kind.value=k;va[0].render()
 ctx.disable(gl.BLEND)
