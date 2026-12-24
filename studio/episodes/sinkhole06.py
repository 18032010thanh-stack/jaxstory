"""One planar street painting, baked from the actual eye through a displaced rock mesh."""
from engine import *
from pathlib import Path

DIR=Path('../studio/library/ep06v2/stone')
H,E=4.62,3.61
SIZE=3072
EXTENT=12
MATS=('concrete_pavement_02','cliff_side','rock_face_04','rubble')

@lru_cache(None)
def scan(mat,channel):
    return np.asarray(Image.open(DIR/(MATS[mat]+'_'+channel+'_1k.jpg')).convert('RGB'))

def rough(a):
    # Fracture bands at multiple scales, continuous at the azimuth seam.
    return .049*np.sin(5*a+.7)+.038*np.sin(8*a)+.029*np.cos(13*a-1)+.018*np.cos(22*a)+.011*np.sin(35*a)+.009*np.sin(69*a+.8)+.004*np.sin(140*a)

def lip(a):
    k=1+rough(a)
    return 2.87*np.cos(a)*k,3.48*np.sin(a)*k

def coords(x,z):
    return (int(SIZE*(.5+x/EXTENT)),int(SIZE*(.5+z/EXTENT)))

def pavers():
    # Hairline cracks wander along the daylight side of displaced chips.
    base=np.tile(scan(0,'diff'),(3,3,1))
    occ=np.tile(scan(0,'ao')[:,:,0],(3,3))
    base=cv2.convertScaleAbs(base,alpha=1.12,beta=20)
    texture("paving",Image.fromarray(np.clip(base*(.84+.16*occ[:,:,None]/255.),0,255).astype("uint8")))
    mask=np.zeros((SIZE,SIZE),np.uint8)
    rng=random.Random(731)
    def fracture(x,z,a,d,w):
        while d>0 and w>.29:
            t=min(d,rng.uniform(.022,.11))
            b=a+rng.uniform(-.67,.67)
            u,v=x+t*cos(b),z+t*sin(b)
            cv2.line(mask,coords(x,z),coords(u,v),255,round(w),cv2.LINE_AA)
            if rng.random()<.19 and w>2.7:fracture(u,v,b+rng.choice([-1,1])*.97,d*.48,w*.55)
            d-=t
            w*=.918
            x,z=u,v
    for i in range(38):
        a=i*2*pi/38+rng.uniform(-.03,.03)
        x,z=lip(a)
        fracture(x*.966,z*.966,a,rng.uniform(.24,1.29),rng.uniform(2,8))
    shadow=cv2.GaussianBlur(mask,(13,13),2)
    hi=np.maximum(0,np.roll(mask,2,axis=0).astype('int16')-mask)
    tone=.84+.16*occ/255.0-.40*mask/255.-.46*shadow/255.+.24*hi/255.
    return np.clip(base*tone[:,:,None],0,255).astype('uint8')

def strata():
    # Radial layers with genuine undercuts. Each band carries material UVs.
    n=768
    a=np.linspace(0,2*pi,n+1)[None,:]
    x,z=lip(a)
    starts=np.stack([x[0],z[0]],-1)
    radius=1
    d0=0
    for depth,scale,mat,steps,light in [
            (.048,.979,3,4,1.20),(.27,.976,3,12,.94),(.35,1.03,2,6,.41),
            (.83,1.014,2,30,.95),(.98,.927,1,12,1.14),(1.26,.928,1,19,.99),
            (1.47,1.01,2,12,.73),(2.54,1.04,1,52,1.09),(2.66,.91,1,12,1.29),
            (3.18,.922,1,25,1.12),(3.49,1.06,2,10,.71),(4.95,1.11,2,40,1.03),
            (5.38,.94,1,12,1.26),(6.37,.97,1,18,1),(6.8,1.17,2,8,.61),
            (9.05,1.19,1,35,.95),(9.44,1.04,1,8,1.19),(10.4,1.06,1,9,1),
            (12,1.24,2,8,.73),(17,1.16,1,24,.89),(32,1.48,2,25,.82),(71,1.6,2,14,.68)]:
        v=np.linspace(0,1,steps+1)[:,None]
        d=d0+(depth-d0)*v
        t=np.minimum(1,d/.83)
        y=-d-t*(.19*np.sin(4*a+.34*d)+.061*np.sin(11*a+1.1*d)+.07*np.cos(6*a-1.6*d)+.05*np.sin(30*a))
        u=(a/pi)*2.5+.029*np.sin(.77*d)
        b=-y*.235+np.sin(a*6)*.032
        noise=scan(mat,'disp')[(b*1024).astype(int)%1024,(u*1024).astype(int)%1024,0]/255.-.5
        k=radius+(scale-radius)*v+t*(.081*np.sin(5*a+d*.8)+.04*np.cos(16*a+.89*d)
                       +.036*np.sin(8*a-.58*d)+.024*np.cos(35*a+d*.42))
        # Large fractures travel across strata. A finer scan breaks up the faces.
        broken=scan(2,'disp')[((d*.42+.05*np.sin(2*a))*1024).astype(int)%1024,(a[0]*1401).astype(int)%1024,0]/255.-.47
        k+=.13*noise*np.sin(pi*v)+t*.137*broken
        y+=.31*broken*t+.19*t*np.sin(2*a-.56*d)
        end=np.stack([x*k,z*k],-1)
        end[0]=starts
        starts=end[-1]
        yield np.stack([end[:,:,0],y,end[:,:,1],u,b,np.full_like(y,mat),np.full_like(y,light)],-1)
        d0,radius=depth,scale

def jagged():
    # A disconnected group of real shadow-casting chips on top of the broken rim.
    rng=random.Random(65)
    for i in range(310):
        a=rng.random()*2*pi
        x,z=lip(a)
        offset=(rng.random()**2)*.166
        r=rng.uniform(.022,.124)*(1-offset*3)
        rows=[]
        for h,k in [(-.35,.87),(.41,1),(.83,.56),(.91,0)]:
            ring=[]
            for j in range(7):
                t=2*pi*j/6
                dx,dz=r*k*cos(t),r*.72*k*sin(t)
                ring.append([x*(1+offset)+dx,r*h,z*(1+offset)+dz,.32+dx,.5+dz+h*.04,3,.94])
            rows.append(ring)
        yield np.array(rows)

def pipe(start,end,r,material=4):
    # Hollow cylinder with a rolled lip. All components are projected with the rocks.
    a,b=np.array(start),np.array(end)
    d=unit(b-a)
    u=unit(np.cross(d,[0,1,0]))
    v=np.cross(d,u)
    rings=[]
    for l,k,col in [(0,1,.8),(.82,1,.95),(.84,1.13,1),(.95,1.13,1.17),
                   (.97,1,1),(1,1,1.15),(1,.78,1.52),(.88,.78,.15),(.03,.78,.055),(.02,0,.02)]:
        ring=[]
        for t in np.linspace(0,2*pi,41):
            p=a+l*(b-a)+r*k*(u*cos(t)+v*sin(t))
            ring.append([*p,t/(2*pi),l,material,col])
        rings.append(ring)
    return np.array(rings)

def outcrops():
    rng=random.Random(162)
    for i in range(770):
        a=rng.uniform(0,2*pi)
        x,z=lip(a)
        h=rng.choice([.34,1.05,2.88,5.54,9.9,14.2,19.9])
        r=rng.uniform(.064,min(.82,h*.32))
        y=-h+rng.uniform(-.48,.48)*h**.55
        y=min(y,-r-.05)
        xx=x*(1.028+h*.013)
        zz=z*(1.028+h*.013)
        rings=[]
        uv=rng.random()
        m=rng.choice([1,2,2])
        tint=rng.uniform(.78,1.25)
        for t,k in [(-1,.18),(-.51,.82),(.32,1),(.86,.62),(.96,0)]:
            row=[]
            for j in range(8):
                ang=2*pi*j/8
                dx,dz=r*k*cos(ang),r*k*sin(ang)
                row.append([xx+dx, y+.82*r*(t+rng.uniform(-.12,.12)),zz+dz,
                            uv+.31*dx+.18*dz,uv-.26*r*t+.19*dz,m,tint])
            rings.append(row+[row[0]])
        yield np.array(rings)

def geometry():
    yield from strata()
    yield from jagged()
    yield from outcrops()
    yield pipe((-2.95,-.64,-1.63),(-1.21,-.76,-.99),.208)
    yield pipe((2.94,-1.78,-2.31),(1.42,-1.85,-1.48),.133)
    for i in range(4):
        yield pipe((.26+.31*i,-.23,-4.08),(.32+.28*i,-.3-.18*sin(2*i),-2.65-.29*cos(4*i)),.027)
    # Ground outside the cut masks light and any buried surfaces.
    arcs=np.linspace(0,2*pi,769)
    x,z=lip(arcs)
    rows=[]
    for k in [1.,1.51,2.11,4.9,25]:
        rows.append(np.stack([x*k,x*0,z*k,.5+x*k/EXTENT,.5+z*k/EXTENT,x*0+5,x*0+1],-1))
    yield np.array(rows)

def buffers():
    pieces=[]
    indices=[]
    base=0
    for patch in geometry():
        h,w=patch.shape[:2]
        pieces.append(patch.reshape((-1,7)))
        left=np.arange(w*(h-1)).reshape(-1,w)[:,:-1].ravel()+base
        indices.append(left[:,None]+[0,1,w,w,1,w+1])
        base+=h*w
    return ctx.buffer(np.concatenate(pieces).astype('f')),ctx.buffer(np.concatenate(indices).astype('i'))

VS='''#version 330
in vec3 pos;
in vec4 data;
out vec3 world;
out vec4 attr;
uniform vec2 mark;
void main(){
    world=pos;attr=data;
    float w=(mark.x-pos.y)/mark.x;
    vec2 plane=pos.xz+vec2(0,mark.y)*(w-1.);
    gl_Position=vec4(plane/6.,.82*w-1.72,w);
}'''
FS='''#version 330
in vec3 world;
in vec4 attr;
uniform sampler2D scans[5];
uniform sampler2DShadow sun;
out vec4 frag;
void main(){
 int mat=int(attr.z+.5);
 vec2 uv=attr.xy;
 vec4 ink=texture(scans[1],uv);
 if(mat==2)ink=texture(scans[2],uv);
 if(mat==3)ink=texture(scans[3],uv*vec2(3.0,4.0));
 if(mat==4)ink=texture(scans[2],uv*.54);
 if(mat==5)ink=texture(scans[4],uv);
 vec3 c=ink.rgb*(.56+.44*ink.a);
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));
 vec3 eye=vec3(0,4.62,3.61);
 if(dot(n,eye-world)<0.)n=-n;
 vec3 L=normalize(vec3(-.97,1.,.29));
 vec2 uvSun=(world.xz-world.y*vec2(-.97,.29))/18.+.5;
 float d=max(-world.y,0.);
 float direct=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
    direct+=texture(sun,vec3(uvSun+vec2(i,j)*(.00037+d*.00049),.02-world.y/40.-.00053))/9.;
 if(mat==5){frag=vec4(c*(.69+.31*direct),1.);return;}
 if(mat==4)c=vec3(.38,.238,.155)*(.36+ink.r*1.6);
 else if(mat==1)c=mix(c,vec3(dot(c,vec3(.3,.6,.1))),.5);
 float key=max(0.,dot(n,L));
 float ao=.67+.33*n.y;
 vec3 bounce=mix(vec3(.72,.73,.79),vec3(.29,.48,.78),smoothstep(.32,5.8,d));
 vec3 light=bounce*ao+direct*(.16+key*.72)*vec3(1.,.95,.82);
 float att=exp(-.106*d);
 vec3 rock=c*light*att*attr.w;
 float fog=(1.-exp(-.32*d))*exp(-.14*d);
 rock+=vec3(.062,.16,.22)*fog+vec3(.009,.017,.035);
 frag=vec4(rock,1.);
}'''

@lru_cache(None)
def bake():
    buf,idx=buffers()
    depth=ctx.depth_texture((3072,3072))
    depth.repeat_x=depth.repeat_y=False
    sf=ctx.framebuffer(depth_attachment=depth)
    sf.use()
    sf.clear(depth=1.)
    d=ctx.program(vertex_shader="""#version 330
    in vec3 pos;
    void main(){
      vec2 plane=pos.xz-pos.y*vec2(-.97,.29);
      gl_Position=vec4(plane/9.,-.96-pos.y/20.,1.);
    }""",fragment_shader='#version 330\nvoid main(){}')
    ctx.vertex_array(d,[(buf,'3f 16x','pos')],idx).render()
    out=ctx.simple_framebuffer((SIZE,SIZE))
    out.use()
    out.clear(.012,.018,.037)
    shader=ctx.program(vertex_shader=VS,fragment_shader=FS)
    shader['mark'].value=H,E
    shader['scans'].value=tuple(range(5))
    shader['sun'].value=5
    depth.use(5)
    surface=pavers()
    sources=[]
    for i in range(5):
        if i==4:
            t=ctx.texture((SIZE,SIZE),3,surface.tobytes())
        else:
            pix=np.dstack([scan(i,'diff'),scan(i,'ao')[:,:,0]])
            t=ctx.texture((1024,1024),4,pix.tobytes())
        t.build_mipmaps()
        t.use(i)
        sources.append(t)
    ctx.vertex_array(shader,[(buf,'3f 4f','pos','data')],idx).render()
    projected=Image.frombytes('RGB',(SIZE,SIZE),out.read(components=3,alignment=1))
    engine_fbo=__import__('engine').fbo
    engine_fbo.use()
    for obj in sources+[out,sf,depth,idx,buf]:obj.release()
    texture('sinkhole',projected)
    return projected
