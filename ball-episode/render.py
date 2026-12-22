"""Headless renderer for the locked 1,004-frame episode."""
import argparse, math, subprocess, time
from bisect import bisect_right
from pathlib import Path
import moderngl as gl
import numpy as np
from PIL import Image

import core as C
import story, ui

ROOT=Path(__file__).parent
ASSETS=ROOT/'assets'
OUT=ROOT/'out'
PROOFS=(0,25,71,108,123,142,186,222,303,379,458,530,591,610,627,657,669,695,727,775,826,854,911,950,995)

VERT='''#version 330
in vec3 p;
in vec3 n;
in vec2 uv;
in vec3 rgb;
in float kind;
uniform mat4 model,vp;
uniform mat3 nm;
out vec3 world,N,color;
out vec2 tc;
out float flag;
void main(){vec4 q=model*vec4(p,1); world=q.xyz; N=nm*n; tc=uv; color=rgb;flag=kind;gl_Position=vp*q;}
'''
FRAG='''#version 330
in vec3 world,N,color;
in vec2 tc;
in float flag;
uniform vec3 eye,pigment;
uniform sampler2D image;
uniform int mode,matkind;
uniform float night,warm;
out vec4 frag;
void main(){
 vec3 base=color*pigment;
 float k=max(flag,float(matkind));
 if(mode==4){
  float a=(1.-smoothstep(.04,.64,length(tc-.5)))*.25;frag=vec4(.29,.24,.26,a);return;
 }
 if(mode!=0){
  vec4 q=texture(image,tc);
  if(mode==2)base=mix(base,q.rgb,q.a);
  else {if(q.a<.42)discard;base*=q.rgb;}
  if(mode==3){frag=vec4(base,1.);return;}
 }
 if(k>1.5&&k<2.5){
  vec2 st=world.xz*vec2(1.,1.46)/2.95;
  float tile=mod(floor(st.x)+floor(st.y),2.);
  vec2 f=abs(fract(st)-.5);
  base=mix(vec3(.93,.88,.80),vec3(.72,.79,.87),tile);
  base=mix(base,vec3(.71,.70,.68),smoothstep(.475,.495,max(f.x,f.y))*.38);
 }
 if(k>2.5&&k<3.5){
  float grain=sin(world.x*42.+sin(world.z*13.)*.45)*.012;
  float groove=smoothstep(.471,.5,abs(fract(world.x*2.85)-.5));
  float seam=smoothstep(.492,.50,abs(fract(world.z*.66+floor(world.x*2.85)*.321)-.5));
  base*=.97+grain-groove*.07-seam*.055;
 }
 vec3 n=normalize(N),l=normalize(vec3(-.46,.79,.48));
 float key=max(dot(n,l),0.);
 float rim=max(dot(n,normalize(vec3(.75,.64,-.35))),0.);
 float fill=max(dot(n,normalize(vec3(.41,.31,.86))),0.);
 float spec=pow(max(dot(n,normalize(normalize(eye-world)+l)),0.),34.);
 vec3 lit=mix(vec3(.67,.68,.70)+key*vec3(.32,.28,.23)+rim*vec3(.11,.13,.17)+fill*.1,
              vec3(.45,.49,.65)+key*vec3(.28,.22,.19)+rim*vec3(.14,.16,.22)+fill*.11,night);
 vec3 col=base*lit*mix(vec3(1),vec3(1.035,.99,.95),warm)+.135*spec;
 if(k>.5&&k<1.5)col=base*1.035;
 float fog=smoothstep(14.,65.,distance(world,eye))*.39;
 frag=vec4(clamp(mix(col,mix(vec3(.86,.89,.92),vec3(.47,.53,.68),night),fog),0.,1.),1.);
}
'''

def unit(a):
    return a/max(1e-9,np.linalg.norm(a))

def camera(eye,focus,aspect,fov):
    e=np.array(eye,dtype=float)
    z=unit(e-np.array(focus)); x=unit(np.cross([0,1,0],z)); y=np.cross(z,x)
    v=np.eye(4); v[:3,:3]=np.vstack((x,y,z)); v[:3,3]=-v[:3,:3]@e
    q=1/math.tan(math.radians(fov)/2)
    a=.09;b=180
    return np.array([[q/aspect,0,0,0],[0,q,0,0],[0,0,-(b+a)/(b-a),-2*b*a/(b-a)],[0,0,-1,0]])@v

def rgb(code):
    return tuple(x/255 for x in bytes.fromhex(code))

def arrays(verts,faces,normals=None,uv=None):
    v=np.asarray(verts)
    ids=np.asarray([(p[0],p[i],p[i+1]) for p in faces for i in range(1,len(p)-1)])
    tri=v[ids]
    if normals is None:
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        n/=np.maximum(1e-8,np.linalg.norm(n,axis=1,keepdims=True))
        n=np.repeat(n,3,axis=0)
    else:
        n=np.asarray(normals)[ids].reshape(-1,3)
    uv=np.zeros((len(n),2)) if uv is None else np.asarray(uv)[ids].reshape(-1,2)
    return np.asarray(np.concatenate((tri.reshape(-1,3),n,uv,np.tile([1,1,1,0],(len(n),1))),axis=1),dtype='f')

def cube():
    v=[(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]
    return arrays(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(1,2,6,5),(0,4,7,3)])

def sphere():
    v=[]; nn=[]; f=[]
    sides=24;rings=16
    for i in range(rings+1):
        y=math.cos(i*math.pi/rings);r=math.sin(i*math.pi/rings)
        for j in range(sides):
            a=j*math.tau/sides
            n=(math.cos(a)*r,y,math.sin(a)*r)
            nn.append(n);v.append(tuple(.5*g for g in n))
    for i in range(rings):
        for j in range(sides):
            a=i*sides+j;b=i*sides+(j+1)%sides
            f.append((a,b,b+sides,a+sides))
    return arrays(v,f,nn)

def lathe(profile):
    v=[];ns=[];fs=[]
    sides=48
    for (r0,y0),(r1,y1) in zip(profile,profile[1:]):
        start=len(v); dr=r1-r0;dy=y1-y0
        length=max(.0001,math.hypot(dy,dr))
        for r,y in ((r0,y0),(r1,y1)):
            for j in range(sides):
                a=math.tau*j/sides
                x,z=math.cos(a),math.sin(a)
                v.append((x*r,y,z*r));ns.append((x*dy/length,-dr/length,z*dy/length))
        for j in range(sides):
            a=start+j;b=start+(j+1)%sides
            fs.append((a,b,b+sides,a+sides))
    return arrays(v,fs,ns)

def plane():
    return arrays([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[(0,1,2,3)],uv=[(0,1),(1,1),(1,0),(0,0)])

class Renderer:
    def __init__(self,width,height):
        self.w=width; self.h=height
        self.ctx=gl.create_standalone_context(backend='egl')
        self.pg=self.ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.pg['image'].value=0
        self.fb={}; self.vaos={};self.tex={};self.portraits={}
        self.blank=self.ctx.texture((1,1),4,b'\xff\xff\xff\xff')
        self.forms={'cube':cube(),'orb':sphere(),'panel':plane(),
                    'cyl':lathe([(0,-.5),(.5,-.5),(.5,.5),(0,.5)]),
                    'bucket':lathe([(0,.045),(.86,.045),(.94,.085),(1.13,1.51),(1.23,1.52),(1.25,1.64),
                                    (1.20,1.70),(1.05,1.70),(1.02,1.58),(.78,.19),(0,.19)])}
        print(self.ctx.info['GL_RENDERER'],flush=True)

    def mesh(self,key,fn):
        if key not in self.vaos:
            data=self.ctx.buffer(np.ascontiguousarray(fn(),dtype='f').tobytes())
            self.vaos[key]=self.ctx.vertex_array(self.pg,[(data,'3f 3f 2f 3f 1f','p','n','uv','rgb','kind')])
        return self.vaos[key]

    def mesh_shape(self,k):
        k='cube' if k=='soft' else k
        return self.mesh(k,lambda:self.forms[k])

    def mesh_set(self,k):
        def build():
            a=np.load(ASSETS/'mesh'/f'{k}.npy')
            return np.concatenate((a[:,:6],np.zeros((len(a),2)),a[:,6:]),axis=1)
        return self.mesh(k,build)

    def texture(self,key,image,dynamic=False):
        if dynamic and key in self.tex:
            self.tex.pop(key).release()
        if key not in self.tex:
            im=image.convert('RGBA')
            tx=self.ctx.texture(im.size,4,im.tobytes())
            tx.repeat_x=False;tx.repeat_y=False
            tx.build_mipmaps();tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            self.tex[key]=tx
        return self.tex[key]

    def tex_file(self,path):
        key=str(path)
        if key in self.tex:
            return self.tex[key]
        with Image.open(path) as im:
            return self.texture(key,im)

    def draw(self,vao,m,mode=0,material=0,color=(1,1,1),tx=None):
        self.pg['model'].write(m.T.astype('f').tobytes())
        normal=np.linalg.inv(m[:3,:3])
        self.pg['nm'].write(normal.astype('f').tobytes())
        self.pg['mode'].value=mode
        self.pg['matkind'].value=material
        self.pg['pigment'].value=tuple(color)
        (self.blank if tx is None else tx).use(0)
        vao.render()

    def actor(self,who,part,m,face):
        a=story.asset_rig(who)[part]
        def build():
            v=np.asarray(a['verts'])*[-1,1,-1]
            base=a.get('normals')
            n=np.asarray(base)*[-1,1,-1] if base and len(base)==len(v) else None
            return arrays(v,a['faces'],n,a.get('uvs'))
        path=ASSETS/'avatars_classic'/who/a['texture']
        mode=1;color=(1,1,1)
        if part=='Head':
            mode=2;color=a.get('color',(.91,.7,.55))
            express={'grin':'grin','cheer':'happy','upset':'sad','determined':'stern','yawn':'yawn','sleep':'sleep','shock':'shock'}.get(face)
            if express and (ASSETS/'faces'/f'{express}.png').exists():
                path=ASSETS/'faces'/f'{express}.png'
        self.draw(self.mesh((who,part),build),m,mode=mode,color=color,tx=self.tex_file(path))

    def screen(self,label,feed):
        if label=='rec':
            return self.texture(label,ui.rec(feed or self.cover),True)
        if label=='watch':
            return self.texture(label,ui.watching(feed or self.cover),True)
        if label.startswith('upload:'):
            return self.texture('upload',ui.upload(int(label.partition(':')[2]),self.portraits['jax'],self.cover),True)
        if label in self.tex:
            return self.tex[label]
        if label=='vlog':
            im=ui.simple_vlog(self.portraits['theo'])
        elif label=='try':
            im=Image.new('RGB',(480,280),'#fff1d8')
            d=ui.ImageDraw.Draw(im)
            ui.text(d,(240,79),'TRY',63,anchor='mm')
            ui.text(d,(240,190),'47',133,'#ca222b',anchor='mm')
        elif label.startswith('ring'):
            im=ui.ring(int(label[4:]),self.portraits['jax'])
        elif label.startswith('kai-'):
            im=ui.profile(label[4:],self.portraits['jax'])
        else:
            im=ui.studio_screen(label,self.portraits,self.cover)
        return self.texture(label,im)

    def render(self,shot,w,h,feed=None,skip=False):
        if (w,h) not in self.fb:
            self.fb[w,h]=self.ctx.simple_framebuffer((w,h),components=4)
        fb=self.fb[w,h];fb.use()
        self.ctx.viewport=(0,0,w,h)
        night=shot.light=='night'
        fb.clear(*((.35,.46,.61,1) if night else (.87,.90,.93,1)))
        self.ctx.enable(gl.DEPTH_TEST)
        self.ctx.disable(gl.BLEND | gl.CULL_FACE)
        self.pg['vp'].write(camera(shot.eye,shot.focus,w/h,shot.fov).T.astype('f').tobytes())
        self.pg['eye'].value=shot.eye
        self.pg['night'].value=float(night)
        self.pg['warm'].value=float(shot.scene=='dining_room')
        if shot.scene!='portrait':
            self.draw(self.mesh_set(shot.scene),C.I)
        self.ctx.enable(gl.BLEND)
        self.ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        for k,b,m,s,x in shot.objects:
            if k=='cyl' and b[1]==2:
                self.draw(self.mesh_shape('panel'),m@C.X(-math.pi/2)@C.scale(s[0]*1.15,s[2]*1.15,1),mode=4)
        self.ctx.disable(gl.BLEND)
        for k,b,m,s,x in shot.objects:
            if k=='cast':
                who,part=b
                self.actor(who,part,m,x)
            elif k=='panel':
                if not skip:
                    self.draw(self.mesh_shape(k),m@C.scale(s[0],s[1],1),mode=3,tx=self.screen(b,feed))
                else:
                    self.draw(self.mesh_shape(k),m@C.scale(s[0],s[1],1),color=(.13,.19,.25))
            elif b[1]!=2:
                self.draw(self.mesh_shape(k),m@C.scale(*s),material=b[1],color=rgb(b[0]))
        raw=fb.read(components=3,alignment=1)
        return Image.frombytes('RGB',(w,h),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    def viewfinder(self,f):
        n=bisect_right(story.CUTS,f)
        s=story.build(n,f,'bottom' if n==10 else 'full')
        shot=story.Shot(s.scene,(-1.37,4.69,10.85),(.28,2.42,-.23),40,s.light,
                        [obj for obj in s.objects if obj[0]!='panel'],[])
        return self.render(shot,322,330,skip=True)

    def initialize(self):
        for who in ('jax','theo','kai','zoe'):
            C.character(who,C.T(),0,'smile',turn=.10,shadow=False)
            shot=story.finish('portrait',(0,4.60,4.95),(0,4.35,0),31)
            self.portraits[who]=self.render(shot,272,272,skip=True)
        self.cover=self.viewfinder(610)
        OUT.mkdir(exist_ok=True)
        self.cover.save(OUT/'cover.png')

    def frame(self,f):
        w=self.w;h=self.h
        n=bisect_right(story.CUTS,f)
        feed=None
        if 5<=n<=10:
            feed=self.viewfinder(f)
        elif n==13:
            feed=self.viewfinder(590+(f-745)%51)
        if n in (10,11):
            top=self.render(story.build(n,f,'top'),w,h//2)
            bottom=self.render(story.build(n,f,'bottom'),w,h//2,feed)
            im=Image.new('RGB',(w,h))
            im.paste(top,(0,0)); im.paste(bottom,(0,h//2))
            ui.ImageDraw.Draw(im).rectangle((0,h//2-3*w//540,w,h//2+3*w//540-1),fill='#fff9eb')
        else:
            im=self.render(story.build(n,f),w,h,feed)
        return ui.decorate(im,f)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=1080)
    parser.add_argument('--proof',action='store_true')
    parser.add_argument('--shard',type=int,default=0)
    parser.add_argument('--shards',type=int,default=1)
    a=parser.parse_args()
    start=time.monotonic()
    w=a.width; h=w*16//9
    renderer=Renderer(w,h)
    renderer.initialize()
    if a.proof:
        folder=OUT/'proof'
        folder.mkdir(exist_ok=True)
        for f in PROOFS:
            renderer.frame(f).save(folder/f'F{f:04}.jpg',quality=94)
        print('Proofs ready',round(time.monotonic()-start,1),flush=True)
        return
    first=1004*a.shard//a.shards
    end=1004*(a.shard+1)//a.shards
    output=OUT/f'segment-{a.shard:02d}.mp4'
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
         '-video_size',f'{w}x{h}','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-an','-threads','2','-c:v','libx264','-preset','veryfast','-crf','17','-colorspace','bt709',
         '-color_trc','bt709','-color_primaries','bt709','-g','60','-video_track_timescale','30000','-movie_timescale','30000',str(output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            for f in range(first,end):
                proc.stdin.write(renderer.frame(f).tobytes())
                if (f-first)%30==0:
                    print(f'Frame {f} of {end-1}; elapsed {time.monotonic()-start:.1f}s',flush=True)
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg segment failed')
    print('Finished',output.name,'frames',end-first,'seconds',round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    main()
