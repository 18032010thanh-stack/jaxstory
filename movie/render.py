import os,sys,pickle,subprocess,random,math,zipfile,time
assert os.environ.get('GITHUB_ACTIONS')=='true'
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import numpy as np, moderngl as gl
from math import *
from functools import lru_cache
ctx=gl.create_standalone_context(backend='egl',libegl='libEGL.so.1',libgl='libGL.so.1')
W,H=810,1440
ctx.enable(gl.DEPTH_TEST)
pr=ctx.program(vertex_shader="""#version 330
in vec3 vp,vn,vc;
in vec2 vt,vr;
uniform mat4 world,cam,light;
out vec3 N,P,C,S;
out vec2 uv,R;
void main(){
 vec4 p=world*vec4(vp,1.);
 P=p.xyz;N=transpose(inverse(mat3(world)))*vn;uv=vt;C=vc;R=vr;
 gl_Position=cam*p;S=(light*p).xyz*.5+.5;
}""",fragment_shader="""#version 330
in vec3 N,P,C,S;
in vec2 uv,R;
uniform sampler2D tex;
uniform sampler2DShadow shade;
uniform vec3 eye;
out vec4 rgb;
void main(){
 vec4 a=texture(tex,vec2(uv.x,1.-uv.y));vec3 c=mix(C,a.rgb,a.a);
 vec3 n=normalize(N),v=normalize(eye-P),l=normalize(vec3(-.55,-.66,1.));
 float d=max(dot(n,l),0.),s=0.;
 for(int j=0;j<8;j++){
 float q=float(j)*2.4;
 s+=texture(shade,vec3(S.xy+vec2(cos(q),sin(q))*(.00065+.00024*float(j)),S.z-.00075-.00085*(1.-d)))/8.;
 }
 float rim=pow(1.-max(0.,dot(n,v)),3.);
 vec3 fill=vec3(.676,.687,.752)+.1*n.z+.09*max(0.,-n.y);
 vec3 lum=fill+vec3(.397,.356,.28)*d*(.18+.82*s);
 float spec=pow(max(0.,dot(normalize(l+v),n)),mix(102.,16.,R.x));
 vec3 col=c*lum+rim*vec3(.23,.205,.19)*(.7+.5*n.z)+spec*.17*s+R.y*c*.42;
 if(R.x<.28)col+=.25*rim+.32*spec;
 if(R.x<0.)col=c;
 col=mix(vec3(dot(col,vec3(.27,.63,.1))),col,1.09);
 rgb=vec4(col,1);
}""")
dp=ctx.program(vertex_shader="""#version 330
in vec3 vp;uniform mat4 m;
void main(){gl_Position=m*vec4(vp,1.);}""",fragment_shader="""#version 330
void main(){}""")
def unit(v):return v/np.linalg.norm(v)
def view(eye,target,roll=0):
 z=unit(np.array(eye)-target);x=unit(np.cross([0,0,1],z));y=np.cross(z,x)
 m=np.eye(4);m[:3,:3]=[x*cos(roll)+y*sin(roll),y*cos(roll)-x*sin(roll),z];m[:3,3]=-m[:3,:3]@eye
 return m
def send(p,n,m):p[n].write(m.T.astype('f').tobytes())
light=np.diag([.105,.105,-.041,1.])@view([0,0,3],np.array([.55,.66,2]))
send(pr,'light',light)
shadow=ctx.depth_texture((1536,1536));shadow.compare_func='<=';shadow.repeat_x=shadow.repeat_y=False
sf=ctx.framebuffer(depth_attachment=shadow);pr['shade']=1
fb=ctx.simple_framebuffer((W,H),components=3)
@lru_cache(maxsize=85)
def texture(path):
 im=Image.open(path).convert('RGBA') if path else Image.new('RGBA',(2,2))
 tex=ctx.texture(im.size,4,im.tobytes());tex.build_mipmaps();tex.repeat_x=tex.repeat_y=False
 return tex
def vertex(v):
 b=ctx.buffer(v.tobytes())
 return ctx.vertex_array(pr,[(b,'3f 3f 2f 3f 2f','vp','vn','vt','vc','vr')]),ctx.vertex_array(dp,[(b,'3f 40x','vp')])
def frame(data,va):
 num,eye,target,h,bank,poses,preview=data;target=np.array(target)
 k=2*np.linalg.norm(eye-target)/h
 cam=np.array([[k*H/W,0,0,0],[0,k,0,0],[0,0,-1.003,-.2],[0,0,-1,0.]])@view(eye,target,radians(bank))
 sf.use();sf.clear()
 for (_,z),(m,path) in zip(va,poses):
  if m is not None:send(dp,'m',light@m);z.render()
 fb.use();fb.clear(.75,.84,.96);shadow.use(1)
 send(pr,'cam',cam);pr['eye']=tuple(eye)
 for (a,_),(m,path) in zip(va,poses):
  if m is not None:send(pr,'world',m);texture(path).use(0);a.render()
 pic=Image.frombytes('RGB',(W,H),fb.read(components=3,alignment=1),'raw','RGB',0,-1)
 if preview:
  x,y,w=map(int,preview);h=int(w*.58)
  pic.paste(pic.crop((0,469,W,939)).resize((w,h)),(x-w//2,y-h//2))
 return pic
for k in range(100):
 img=Image.open('assets/sub-v2/ring'+str(min([0,8,16,25,34,42,50,58,65,72,79,84,89,93,96,98,99],key=lambda i:abs(k-i)))+'.png')
 from PIL import ImageOps
 av=ImageOps.fit(Image.open('out/Jax-portrait.png'),(273,273))
 mask=Image.new('L',av.size);ImageDraw.Draw(mask).ellipse((0,0,272,272),255)
 img.paste(av,(150,140),mask)
 img.save('out/load%d.png'%k)
for done in [0,1]:
 pic=Image.open('out/Jax'+str(done)+'.png').convert('RGB');p=ImageDraw.Draw(pic)
 p.rounded_rectangle((61,586,921,719),radius=60,fill='#141425' if not done else '#c7bdb1')
 p.text((491,647),'SUBSCRIBED' if done else 'SUBSCRIBE',font=ImageFont.truetype('input/Montserrat-800.ttf',64),anchor='mm',fill='white' if not done else 'black')
 pic.save('out/sub'+('done' if done else '')+'.png')
@lru_cache(None)
def font(s):return ImageFont.truetype('input/Montserrat-900.ttf',s)
def decorate(im,num,i):
 d=ImageDraw.Draw(im);t=num/30
 def txt(x,y,s,size,col='white'):
  d.text((x,y+4),s,font=font(size),anchor='mm',fill='#161322',stroke_width=max(2,size//9),stroke_fill='#161322')
  d.text((x,y),s,font=font(size),anchor='mm',fill=col,stroke_width=max(2,size//10),stroke_fill='#140d18')
 txt(405,138,'When you have 0 subscribers',40)
 if 16.24<=t<23.28:
  d.ellipse((52,209,75,232),fill='#ff1644' if num%26<19 else '#932639');txt(130,219,'REC',32)
  if t<17.98:txt(405,1136,'BUBBLE GUM CHALLENGE',42,'#ffdc35')
  if 19.4<=t<20.02:
   txt(608,429,'POP!',int(92-32*(t-19.4)),'#ffdd28')
   if t<19.62:
    for j in range(12):
     a=j*2*pi/12
     r=113+400*(t-19.4)
     d.line((242+cos(a)*r,601+sin(a)*r,242+cos(a)*(r+31),601+sin(a)*(r+31)),fill='#fff1c3',width=5)
  if t>22.94:
   for j in range(52):
    ang=j*2.4;r=min(415/(abs(cos(ang))+.001),734/(abs(sin(ang))+.001))
    d.line((405+cos(ang)*r*.83,720+sin(ang)*r*.83,405+cos(ang)*r*1.15,720+sin(ang)*r*1.15),fill='white',width=3)
 if 31.18<t<32.55:
  click=31.82
  u=max(0,min(1,(t-31.23)/.55))
  u=u*u*(3-2*u)
  pressed=click<=t<click+.15
  d.rounded_rectangle((188,1015,622,1125),54,fill='#af1126' if pressed else '#ed1227',outline='white',width=6)
  txt(386,1069,'SUBSCRIBE',43)
  d.rounded_rectangle((215,1154,595,1178),11,fill='white')
  if t>=click:
   d.rounded_rectangle((218,1157,218+373*min(1,(t-click)/.69),1175),8,fill='#ff2f29')
  x=int(688-166*u);y=int(1322-243*u)
  if pressed:
   d.ellipse((x-27,y-33,x+29,y+23),outline='#ffe58e',width=5)
   y+=7
  d.polygon([(x,y),(x,y+59),(x+14,y+48),(x+24,y+69),(x+34,y+63),
             (x+24,y+43),(x+44,y+42)],fill='white',outline='#100c16',width=4)
  d.polygon([(405,1214),(387,1214),(387,1192),(423,1192),(423,1214),
             (441,1214),(405,1248)],fill='#ff2135',outline='white',width=4)
 for tm in [13.23,15.24,24.61,32.56,33.64]:
  if 0<t-tm<1.25:
   random.seed(int(tm*100))
   for j in range(55):
    x=random.choice([1,-1])*random.uniform(200,410)+405+sin(j+t*8)*24
    y=(random.random()*1630+650*(t-tm))%1630
    d.line((x,y,x+sin(t*15+j)*14,y+cos(j+t*8)*14),fill=random.choice(['#fff748','#ff3756','#2feaff','#fc89cb','white']),width=7)
 return im
DRAFT=len(sys.argv)>1
keyframes=[3,17,34,61,92,119,151,186,227,265,292,333,365,390,397,405,449,465,502,541,584,612,649,676,703,719,746,772,795,820,888,917,950,955,987,1034,1066,1083,1117,1148,1181,1214]
sheet=Image.new('RGB',(1080,2240))
if not DRAFT:
 pipe=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','810x1440','-r','30','-i','-','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','out/silent.mp4'],stdin=subprocess.PIPE)
for i in [1,2,3,4,235,544,626,655,691,8,9]:
 models,frames=pickle.load(open('out/scene%d.pkl'%i,'rb'));va=[vertex(v) for v in models]
 for item in frames:
  n=item[0]
  if DRAFT and n not in keyframes:continue
  im=decorate(frame(item,va),n,i)
  if n in keyframes:
   j=keyframes.index(n);sheet.paste(im.resize((180,320)),(j%6*180,j//6*320))
  if not DRAFT:pipe.stdin.write(im.tobytes())
 print('Completed shot',i,flush=True)
sheet.save('out/check.jpg',quality=92)
if not DRAFT:
 pipe.stdin.close();assert pipe.wait()==0
 subprocess.run(['python3','movie/sound.py'],check=True)
if not DRAFT:
 subprocess.run(['ffmpeg','-v','error','-xerror','-i','out/EP01.mp4','-f','null','-'],check=True)
 probe=subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json','out/EP01.mp4'])
 import json
 video,audio=json.loads(probe)['streams']
 assert (video['width'],video['height'],video['r_frame_rate'],video['nb_frames'])==(1080,1920,'30/1','1224')
 assert audio['codec_type']=='audio' and audio['channels']==2 and abs(float(audio['duration'])-40.8)<.03
with zipfile.ZipFile('frames.zip','w') as z:
 z.write('out/check.jpg','check.jpg')
 if not DRAFT:z.write('out/EP01.mp4','EP01.mp4')
