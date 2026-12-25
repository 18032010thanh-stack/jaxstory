"""Y up. All public pose data is in world units, degrees and absolute frames."""
from math import sin, cos, radians, degrees, atan2, sqrt, pi, hypot
import numpy as np
from library.jax20 import actor

def T(x=0,y=0,z=0):
    m=np.eye(4,dtype='f')
    m[:3,3]=x,y,z
    return m

def S(x,y=None,z=None):
    return np.diag([x,x if y is None else y,x if z is None else z,1]).astype('f')

def rotation(d,i,j):
    m=T()
    c,s=cos(radians(d)),sin(radians(d))
    m[i,i]=m[j,j]=c
    m[i,j],m[j,i]=-s,s
    return m

def X(d): return rotation(d,1,2)
def Y(d): return rotation(d,2,0)
def Z(d): return rotation(d,0,1)
def pt(m,*v): return (m@np.array([*(v or (0,0,0)),1.]))[:3]

def phase(f,a,b):
    t=max(0,min(1,(f-a)/(b-a)))
    return t*t*(3-2*t)

def key(f,*pairs):
    value=pairs[0][1]
    for (a,x),(b,y) in zip(pairs,pairs[1:]):
        if f<=b:
            t=phase(f,a,b)
            return np.asarray(x)*(1-t)+np.asarray(y)*t if isinstance(x,(tuple,list,np.ndarray)) else x+(y-x)*t
        value=y
    return value

def walk(f,a,b,strides=3):
    return 25*sin((f-a)*pi*2*strides/(b-a)) if a<f<b else 0

def pose(who,x,z,yaw=0,face='smile',arms=(0,0),out=(0,0),turn=0,nod=0,
         roll=0,leg=0,y=3,sit=False,tilt=0,scale=1,lean=0):
    m=T(x,y,z)@Z(lean)@Y(yaw)@X(tilt)@S(scale)
    return dict(who=who,m=m,e=face,arms=arms,out=out,turn=turn,nod=nod,
                roll=roll,leg=leg,sit=sit)

def head(p):
    return p['m']@T(0,1.5 if p['who']=='j' else 1.6,0)@Y(p['turn'])@X(p['nod'])@Z(p['roll'])

def limb(p,i):
    if i in p.get('arm_pose',{}): return p['arm_pose'][i]
    s=2*i-1
    return p['m']@T(1.5*s,.58,0)@Z(s*p['out'][i])@X(-p['arms'][i])@T(0,-.58,0)

def palm(p,i,*offset):
    return pt(limb(p,i),*(offset or (0,-.78,0)))

def look(p,target):
    v=np.linalg.inv(p['m'][:3,:3])@(np.asarray(target)-pt(head(p)))
    p['turn']=float(np.clip(degrees(atan2(v[0],v[2])),-78,78))
    p['nod']=float(np.clip(-degrees(atan2(v[1],hypot(v[0],v[2]))),-54,52))
    return p

def push(f,who='a',x=0,z=0,side=-1):
    # Horizontal arm ends on outer shoulder. Follow through, release, recoil.
    d=key(f,(0,0),(5,.38),(18,2.55),(35,2.24))
    load=key(f,(0,0),(5,.38),(18,-.7))
    j=pose('j',x-side*d,z+phase(f,5,18)*.68,face='wow' if f<9 else 'panic' if f<29 else 'sad',
           arms=(12+56*phase(f,5,17),25+41*phase(f,5,22)),out=(29*phase(f,5,16),21*phase(f,5,16)),
           turn=side*38,lean=side*key(f,(5,0),(16,18),(35,0)),leg=walk(f,6,35,1))
    a=90-81*phase(f,6,28)
    r=pose(who,x+side*(3.58-load),z+1.5,-90*side,'cool',(0,a) if side<0 else (a,0))
    return j,r

def cam(at,w,yaw,elev,reason,lens=.5):
    return dict(at=at,width=w,yaw=yaw,elev=elev,lens=lens,reason=reason)

def optics(c): return {k:v for k,v in c.items() if k!='reason'}

def line_matrix(a,b):
    v=np.subtract(b,a)
    return T(*np.mean([a,b],0))@Y(degrees(atan2(v[0],v[2])))@X(degrees(atan2(hypot(v[0],v[2]),v[1])))

ink='192740'
cream='fff1d1'
gold='ffbb36'
mint='49dfc0'
red='e53a51'
steel='476282'

class Stage:
    def __init__(self,camera,people):
        import engine
        from library import friends
        self.e=engine
        self.box=engine.box
        self.ball=engine.ball
        self.cyl=engine.cyl
        if camera is not None: engine.camera(**optics(camera))
        for spec in people.values(): actor(**spec)

    def bar(self,a,b,d,c):
        length=float(np.linalg.norm(np.subtract(b,a)))
        if length>1e-5: self.cyl(line_matrix(a,b),d,length,d,c)

    def plaque(self,m,w,h,text,bg=ink,fg=cream):
        from PIL import Image, ImageDraw
        from art import font
        name='A2'+repr((w,h,text,bg,fg))
        if name not in self.e.texs:
            width=max(128,min(1024,round(160*w/h)))
            im=Image.new('RGB',(width,160),'#'+bg)
            draw=ImageDraw.Draw(im)
            f=font(100)
            size=int(min(114,92*width/max(1,draw.textlength(text,font=f))))
            draw.text((width/2,77),text,font=font(max(7,size)),anchor='mm',fill='#'+fg)
            self.e.texture(name,im)
        self.e.flat(m,w,h,name)

    def plant(self,x,z,y=0,scale=3):
        from library.backlot import kit
        kit('pottedPlant',T(x,y,z)@S(scale))

    def drink(self,x,y,z):
        from library.tabletop import prop
        prop('soda-can',T(x,y,z)@S(2.15))

    def desk(self,x,z,w,h,d):
        self.box(T(x,h-.12,z),w,.24,d,'e2a667','wood',2)
        for i in [-1,1]:
            for j in [-1,1]:
                self.box(T(x+i*(w/2-.2),(h-.24)/2,z+j*(d/2-.18)),.18,h-.24,.18,ink)

    def planks(self,w,depth,center=0,y=0):
        for i in range(depth):
            self.box(T(0,y-.1,center-depth/2+i+.5),w,.2,.989,
                     ('dba97c','d29567','e5b181','dea876')[i%4],'wood',2,False)

    def seat(self,m,c=steel):
        self.box(m@T(0,1.42,0),3,.23,2.4,c)
        self.box(m@T(0,2.43,-1.12),3,2,.23,c)
        for x in (-1.2,1.2):
            for z in (-.94,.94): self.box(m@T(x,.65,z),.13,1.3,.13,ink)

    def home(self,compact=False):
        self.planks(22,18)
        self.box(T(0,5,-4.22),22,10,.4,'ebdbc7')
        self.desk(-4.95,-2,4.4,2.7,3.5) if compact else self.desk(0,-2,9,2.7,3.5)
        self.box(T(0,7.3,-3.4),10,.2,1.2,cream)
        for i in range(9):
            h=.85+(i%3)*.19
            self.box(T(i*.34-3.7,7.4+h/2,-3.42),.32,h,.8,(mint,red,gold,ink)[i%4])
        self.plant(3,-3.4,7.4,1.6)
        self.cyl(T(-3.4,2.8,-2),1,.2,1,ink)
        self.bar((-3.4,2.8,-2),(-3.4,5,-2),.1,ink)
        self.bar((-3.4,5,-2),(-2.5,5.5,-2),.12,ink)
        self.cyl(T(-2.5,5.32,-2)@Z(23),.92,.65,.92,red)
