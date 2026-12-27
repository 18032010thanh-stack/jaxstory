import moderngl as gl,numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import *
from functools import lru_cache
W,H=720,1280
ctx=gl.create_standalone_context(backend='egl')
buf=ctx.simple_framebuffer((W,H));buf.use();ctx.enable(gl.DEPTH_TEST)
p=ctx.program(vertex_shader="""#version 330
in vec3 pos,norm;
in vec4 a,b,c,tint;
uniform mat4 camera;
out vec3 N,P,C;
out vec2 uv;
flat out float tag;
void main(){
 mat3 M=transpose(mat3(a.xyz,b.xyz,c.xyz));
 P=M*pos+vec3(a.w,b.w,c.w);
 N=normalize(transpose(inverse(M))*norm);
 C=tint.rgb;tag=norm.z>.05?tint.w:0.;
 uv=vec2(.5+pos.x,.5-pos.y);
 gl_Position=camera*vec4(P,1.);
}""",fragment_shader="""#version 330
uniform sampler2D art;
uniform float day;
uniform vec4 feet;
in vec3 N,P,C;
in vec2 uv;
flat in float tag;
out vec4 color;
void main(){
 vec3 base=abs(C);
 if(tag>0.){
 float k=tag-1.;
 vec4 layer=texture(art,(vec2(mod(k,12.),floor(k/12.))+uv)/12.);
 base=mix(base,layer.rgb,layer.a);
 }
 float key=max(0.,dot(N,normalize(vec3(-.55,.85,.65))));
 vec3 lighting=mix(vec3(.49,.55,.79),vec3(.78,.75,.74),day)+key*vec3(.39,.34,.24);
 lighting+=vec3(.58,.32,.09)*max(0.,1.-distance(P,vec3(1.,3.2,1.))/4.);
 lighting*=mix(vec3(.72,.79,1.),vec3(.935,.95,.99),day);
 if(P.y<.01 && N.y>.9){
 vec2 a=(P.xz-feet.xy)*vec2(.97,1.7);
 vec2 b=(P.xz-feet.zw)*vec2(.97,1.7);
 lighting*=.52+.48*smoothstep(0.,1.25,min(length(a),length(b)));
 }
 vec3 rgb=C.r<0.?base:base*lighting;
 rgb=mix(rgb,mix(vec3(.12,.16,.38),vec3(.99,.82,.66),day),smoothstep(6.,32.,-P.z)*.88);
 vec2 q=gl_FragCoord.xy/vec2(720,1280)-.5;
 color=vec4(rgb*(1.04-.36*dot(q,q)),1.);
}""")
V=[]
# beveled solid
for ax in range(3):
 for sign in [-1,1]:
  for i,j in [(0,0),(0,1),(1,0),(1,1),(2,0),(0,2),(2,2),(1,2),(2,1)]:
   for s,t in [(0,0),(0,1),(1,1),(0,0),(1,1),(1,0)]:
    r=[-.5,-.446,.446,.5]
    x=np.roll([r[i+s],r[j+t],sign*.5],ax)
    n=x-np.clip(x,-.446,.446)
    V.append([*(x-n+.054*n/np.linalg.norm(n)),*n])
inst=ctx.buffer(reserve=1600000)
vao=ctx.vertex_array(p,[(ctx.buffer(np.float32(V)),'3f 3f','pos','norm'),(inst,'4f 4f 4f 4f /i','a','b','c','tint')])
atlas=Image.new('RGBA',(3072,3072));tex=ctx.texture(atlas.size,4);tex.use()
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
tags=[]
def add(img):
 k=len(tags);assert k<144
 tex.write(img.tobytes(),viewport=(k%12*256,k//12*256,256,256));tags.append(k);return k+1
@lru_cache(None)
def label(txt,col='white'):
 img=Image.new('RGBA',(256,256));d=ImageDraw.Draw(img)
 lines=txt.split('|');n=min(160//len(lines),int(340/max(map(len,lines))))
 for i,l in enumerate(lines):d.text((128,128+(i-(len(lines)-1)/2)*n*1.35),l,fill=col,font=font(n),anchor='mm')
 return add(img)
@lru_cache(None)
def face(e,gaze,talk):
 img=Image.new('RGBA',(256,256));d=ImageDraw.Draw(img);ink='#170f20'
 def line(pts,w=6):d.line(pts,ink,w,joint='curve')
 def oval(x,y,w,h,c):d.ellipse((x-w,y-h,x+w,y+h),c,ink,5)
 for s in (-1,1):
  x=128+s*43;y=133
  if e in ('joy','sleep','blink') or e=='wink' and s==-1:
   line([(x+j,y+(1 if e=='joy' or e=='wink' else -1)*(j*j/46-5)) for j in range(-27,28)])
  else:
   r=36 if e in ('fear','shock','panic') else 30
   oval(x,y,r,r+3,'white')
   a=x+gaze*9;b=y+(8 if e=='sad' else -5 if e=='think' else 0)
   oval(a,b,10 if e=='panic' else 16,19,ink)
   d.ellipse((a-9,b-12,a-1,b-4),'white')
   if e in ('sad','fear','panic','worry'):line([(x-s*26,86),(x,95),(x+s*25,100)])
   elif e in ('angry','plan','doubt'):line([(x-s*29,116),(x+s*28,89 if e!='doubt' or s==1 else 115)],9)
   elif e in ('smug','tired'):line([(x-30,120),(x+30,120)],10)
   else:line([(x-16,88),(x+15,85)],5)
  if e in ('panic','cry'):d.polygon([(x+s*34,161),(x+s*25,189),(x+s*34,196),(x+s*43,188)],'#a8edff',ink,3)
 if e in ('joy','happy','panic') or talk:
  oval(128,199,33 if not talk else 21,21,'#420f24')
  d.ellipse((115,203,142,216),'#ff537a')
 elif e in ('wink','grin','plan'):
  d.polygon([(91,181),(125,190),(166,178),(152,205),(132,217),(113,214)],'white',ink,5)
 elif e in ('fear','worry'):line([(103,203),(113,194),(123,201),(132,192),(142,201),(152,196)])
 elif e=='shock':oval(128,198,9,11,ink)
 elif e in ('sad','cry','angry'):line([(110,204),(124,197),(137,197),(146,203)])
 elif e in ('sleep','blink','tired','neutral'):line([(117,198),(139,198)],4)
 else:line([(107,194),(124,199),(144,194),(153,186)],5)
 return add(img)
def T(x=0,y=0,z=0,Y=0,X=0,Z=0):
 a,b=cos(Y),sin(Y);c,d=cos(X),sin(X);e,f=cos(Z),sin(Z)
 return np.array([[a*e+b*d*f,-a*f+b*d*e,b*c,x],[c*f,c*e,-d,y],[-b*e+a*d*f,b*f+a*d*e,a*c,z],[0,0,0,1.]])
I=T();boxes=[];shadows=[]
@lru_cache(None)
def rgb(c):return [int(c[i:i+2],16)/255 for i in (0,2,4)]
def B(m,x,y,z,w,h,l,col,tag=0,Y=0,X=0,Z=0):
 r=m@T(x,y,z,Y,X,Z);r[:3,:3]*=(w,h,l)
 boxes.append([*r[:3].ravel(),*rgb(col),tag])
def unit(a):return a/np.linalg.norm(a)
def draw(eye,to,day,zoom=1):
 z=unit(np.subtract(eye,to));x=unit(np.cross([0,1,0],z));y=np.cross(z,x)
 view=I.copy();view[:3,:3]=[x,y,z];view[:3,3]=-view[:3,:3]@eye
 proj=np.array([[3.1*zoom,0,0,0],[0,3.1*zoom*W/H,0,0],[0,0,-1.002,-.1],[0,0,-1,0]])
 p['camera'].write(np.float32((proj@view).T).tobytes());p['day'].value=float(day)
 p["feet"].value=tuple(v for pair in (shadows+[(90,90)]*2)[:2] for v in pair);shadows.clear()
 buf.clear(.075+.48*day,.11+.68*day,.28+.66*day)
 inst.write(np.float32(boxes));vao.render(instances=len(boxes))
 boxes.clear()
 return Image.frombytes('RGB',(W,H),buf.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
