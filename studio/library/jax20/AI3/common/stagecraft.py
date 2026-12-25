"""Pure blocking graph. Only emit() imports the studio graphics stack."""
from math import sin,cos,pi,radians,degrees,atan2,sqrt,dist,ceil
from pathlib import Path
import json
import numpy as np

INK='202942'
BLUE='1473e6'
GOLD='ffbf36'
MILK='fff4dd'
RED='f44d56'
TEAL='13888b'
MINT='65efbd'
SKY='b2e7fc'
WOOD='d1945c'
I=np.eye(4,dtype='f')

def T(x=0,y=0,z=0):
    m=I.copy()
    m[:3,3]=x,y,z
    return m

def S(k):
    m=I.copy()
    m[:3,:3]*=k
    return m

def rot(a,i,j):
    m=I.copy()
    c,s=cos(radians(a)),sin(radians(a))
    m[i,i]=m[j,j]=c
    m[i,j],m[j,i]=-s,s
    return m

def X(a):return rot(a,1,2)
def Y(a):return rot(a,2,0)
def Z(a):return rot(a,0,1)
def vec(p):return np.array(p,dtype='f')
def pos(m,x=0,y=0,z=0):return (m@T(x,y,z))[:3,3]
def clip(t):return max(0,min(1,t))
def phase(f,a,b):
    t=clip((f-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,u):return vec(a)*(1-u)+vec(b)*u
def track(f,*keys):
    for (t,p),(v,q) in zip(keys,keys[1:]):
        if f<=v:return mix(p,q,phase(f,t,v))
    return vec(keys[-1][1])
def walk(f,a,b):return 21*sin((f-a)*.32)*sin(pi*clip((f-a)/(b-a)))
def angle(v):
    x,y,z=v
    return degrees(atan2(x,z)),degrees(atan2(-y,max(.001,(x*x+z*z)**.5)))
def aim_down(v):
    h,t=angle(v)
    return Y(h)@X(t-90)
def matrix(m):return m if np.shape(m)==(4,4) else T(*m)
def plan(file):return json.loads(Path(file).with_name('plan.json').read_text('utf8'))

def stand(grip,yaw,side=1,k=1,along=0):
    """Floor root for a rigid arm's distal face at grip, yaw in degrees."""
    dy=grip[1]-3.58*k
    dz=sqrt(max(0,(1.58*k)**2-dy*dy-along**2))
    x,_,z=vec(grip)-pos(Y(yaw),side*1.5*k+along,0,dz)
    return (x,z)

class Set:
    def __init__(self,f):
        self.f=f
        self.items=[]
        self.people={}
        self.targets={}
        self.boxes={}
        self.local_bounds={}
        self.state={}
    def mark(self,name,p):self.targets[name]=vec(p)
    def solid(self,name,m,size):
        half=abs(m[:3,:3])@vec(size)*.5
        self.boxes[name]=(pos(m)-half,pos(m)+half)
        self.local_bounds[name]=(m,vec(size)*.5)
    def mesh(self,m,size,col,kind='box',tag=None):
        m=matrix(m)
        self.items.append((kind,m,tuple(size),col))
        if tag:self.solid(tag,m,size)
    def box(self,m,w,h,d,c,tag=None):self.mesh(m,(w,h,d),c,'box',tag)
    def orb(self,m,w,h,d,c):self.mesh(m,(w,h,d),c,'ball')
    def drum(self,m,w,h,d,c):self.mesh(m,(w,h,d),c,'cyl')
    def rod(self,a,b,r,c):
        length=dist(a,b)
        if length>.0001:self.drum(T(*mix(a,b,.5))@aim_down(vec(b)-a),2*r,length,2*r,c)
    def ring(self,m,r,t,c,n=28):
        for i in range(n):
            self.box(m@Y(360*i/n)@T(0,0,r),2.04*r*np.tan(pi/n),t,t,c)
    def text(self,m,w,h,msg,bg=INK,fg=MILK):
        self.items.append(('text',matrix(m),(w,h),(str(msg),bg,fg)))
    def asset(self,name,m,kit=True):
        self.items.append(('kit' if kit else 'prop',m,(),name))
    def person(self,name,model,feet,yaw,face,look,hands=None,k=1,step=0,lean=0,roll=0,arms=(6,6),root=None,nod=None):
        # Keep legs grounded. Lean about the feet for small recovery angles.
        m=root if root is not None else T(feet[0],0,feet[1])@Y(yaw)@X(lean)@S(k)@T(0,3,0)
        h=m@T(0,1.5 if model=='j' else 1.6,0)
        turn,pitch=angle(h[:3,:3].T@(vec(look)-pos(h)))
        turn=max(-65,min(65,turn))
        pitch=max(-49,min(51,pitch)) if nod is None else nod
        h=h@Y(turn)@X(pitch)@Z(roll)
        self.solid(name+'.head',h,(1.64,1.72,1.54))
        self.solid(name+'.body',m,(1.98,2,1))
        poses={}
        tips=[]
        for i,side in enumerate((-1,1)):
            shoulder=m@T(1.5*side,.58,0)
            target=(hands or {}).get(side)
            r=X(-arms[i]) if target is None else aim_down(m[:3,:3].T@(vec(target)-pos(shoulder)))
            a=shoulder@r@T(0,-.58,0)
            poses[i]=a
            tips.append(pos(a,0,-1,0))
            self.solid(name+'.hand'+str(i),a@T(0,-.78,0),(.95,.44,.95))
        self.people[name]=dict(model=model,m=m,h=h,look=vec(look),face=face,tips=tips,
            kw=dict(turn=turn,nod=pitch,roll=roll,leg=step,sit=False,arm_pose=poses))
        return m
    def emit(self,cam):
        import stage as st
        from library.backlot import kit
        from library.tabletop import prop
        from library.jax20 import actor
        for kind,m,size,key in self.items:
            if kind=='kit':kit(key,m)
            elif kind=='prop':prop(key,m)
            elif kind=='text':
                from PIL import Image,ImageDraw
                msg,bg,fg=key
                tex='AI3_'+repr((size,key))
                if tex not in st.texs:
                    w,h=size
                    px=max(48,round(112*w/h))
                    im=Image.new('RGB',(px,112),'#'+bg)
                    d=ImageDraw.Draw(im)
                    ft=st.font(81)
                    ft=st.font(max(8,min(81,int(81*px*.91/max(1,d.textlength(msg,font=ft))))))
                    d.text((px/2,56),msg,anchor='mm',fill='#'+fg,font=ft)
                    st.texture(tex,im)
                st.flat(m,*size,tex)
            elif kind=='wood':st.box(m,*size,key,'wood',2)
            else:getattr(st,kind)(m,*size,key)
        for p in self.people.values():
            actor(p['model'],p['m'],p['face'],**p['kw'])
        if cam is not None: st.camera(**{k:cam[k] for k in ('at','width','yaw','elev','lens')})

def bench(g,x,y,z,w,d,c=WOOD):
    g.mesh((x,y-.11,z),(w,.22,d),'ffedcf','wood')
    g.box((x,y-.28,z),w-.12,.14,d-.1,c)
    for s in [-1,1]:
        for t in [-1,1]:
            g.box((x+s*(w/2-.22),(y-.35)/2,z+t*(d/2-.22)),.2,y-.35,.2,INK)

def room(g,wall,band,floor='d6c2ae',back=-9):
    g.box((0,-.12,0),58,.24,34,floor)
    for x in range(-15,16,3):g.box((x,.003,0),.018,.005,34,'ad9880')
    # An open passage on the right. No fourth wall in the camera cutaway.
    g.box((-4,6,back),25,12,.3,wall,'rear.wall')
    g.box((-4,1.18,back+.2),25,2.36,.18,band)
    g.box((14,6,back),4,12,.3,wall)
    g.box((10,9.5,back),4,5,.3,wall)
    g.box((10,3.5,back-5),5,7,.2,INK)
    for x in (-10,-6,6,8.5,12):
        g.box((x,5.9,back+.37),.34,11.8,.5,band,'post'+str(x))
    for side in (-1,1):
        g.box((side*27,6,1),.32,12,23,wall)
        g.box((side*26.78,1.2,1),.15,2.4,23,band)
        for z in (-6,-2,2,6):
            g.box((side*26.81,7,z),.08,4,3.62,SKY)
            g.box((side*26.72,7,z),.07,4,.1,MILK)
    # Leave the overhead view clear for the measured race.
    if getattr(g,'overhead',False):return
    for z in (back+1,-3,4):
        g.box((0,10.8,z),30,.35,.23,INK,'beam'+str(z))
        for x in (-5,2,7):g.box((x,10.56,z),3,.14,.49,'fffad4','lamp'+str((x,z)))
    for x in [-6,0,6]:
        g.box((x,8.25,back+.19),5.4,2.5,.06,SKY)
        for i in [-1,0,1]:g.box((x+1.36*i,8.25,back+.235),.08,2.5,.07,MILK)

def workshop(g):
    room(g,'f4dec4',TEAL,'baa995')
    for x in ((-12.8,7.8) if getattr(g,"race",False) else (-8,4.8)):
        g.asset('bookcaseOpen',T(x,0,-6.5)@S(6.4))
        g.asset('chairDesk',T(x,0,-4.6)@Y(25)@S(5.1))
    if getattr(g,"race",False):return
    bench(g,-.5,2.55,-6.9,7,2)
    g.asset('books',T(-3,2.55,-6.1)@S(6))
    g.asset('laptop',T(1,2.55,-6.35)@S(2.45),False)
    for i in range(9):
        m=T(-3+i*.7,5+.23*cos(i*7),-8.57)@Z(8*sin(i))
        g.box(m,.57,.82,.04,[GOLD,MINT,MILK,RED][i%4])
        g.orb(m@T(0,.32,.035),.08,.08,.08,INK)
    for i in range(5):
        g.drum((-1.4+.4*i,2.82,-6.6),.31,.54,.31,[RED,BLUE,TEAL,GOLD,INK][i])
    g.box((-3,9.22+.04*sin(g.f/22),-3),4,.17,.55,MILK)

def push(g,rival,x,z,end=(0,0),yaw=0,look=None,hands=None,retreat=None,*,load=23,lean=8,brace=86):
    f=g.f
    u=phase(f,0,load)
    v=phase(f,25,65)
    j=mix((x,z),end,u)
    face='wow' if f<10 else 'panic' if f<34 else 'sad'
    m=g.person('jax','j',j,yaw*v,face,look if look is not None else (x,2,z+2),
               hands=hands,lean=lean*sin(pi*u),step=walk(f,0,44),roll=-9*sin(pi*u),arms=(64-45*v,brace+(10-brace)*v))
    target=pos(m,-1.5,.58,-.5)
    path=(x-3*phase(f,24,80),z-2.08-2*u) if retreat is None else mix((x,z-2.08),retreat,phase(f,20,67))
    g.person('pusher',rival,path,15*u,'cool' if f>33 else 'smile',
             pos(m,0,1.5,0),{-1:target} if f<min(9,load//2) else {},step=walk(f,load,80))
    g.state['shoulder']=target
    return m

def codeplate(g,m,k=1):
    # Non-scannable channel mark, deliberately contains no URL.
    m=m@S(k)
    g.box(m,1,.99,.04,MILK)
    for i in range(7):
        for j in range(7):
            if ((i*j+3*i+j)%5<2 or (i in (0,1,5,6) and j in (0,1,5,6))):
                g.box(m@T(.12*(i-3),.12*(j-3),.025),.114,.114,.015,INK)

def phone(g,m,topic,press,viewer,skin='ffd1ac',shift=0):
    """Viewer insert. Button, fingertip and status share the same screen transform."""
    f=g.f
    g.box(m,1.52,2.74,.16,INK)
    q=m@T(0,0,.085)
    g.box(q,1.39,2.55,.02,MILK)
    g.text(q@T(0,1,.015),1.25,.3,'JAX',BLUE)
    g.text(q@T(0,.52,.015),1.26,.39,topic,TEAL)
    g.text(q@T(0,.05,.015),1.22,.28,'NEXT  >',INK)
    down=phase(f,press-14,press)-phase(f,press+3,press+17)
    button=q@T(shift,-.68,.025)
    g.text(button,1.1,.39,'FOLLOWING' if f>=press+2 else 'FOLLOW',TEAL if f>=press+2 else RED)
    tip=pos(button,.29+.48*(1-down),.02,.085+.34*(1-down))
    g.orb(tip,.17,.17,.17,skin)
    g.rod(pos(q,.92,-1.13,.5),tip,.085,skin)
    g.state.update(viewer=viewer,button=pos(button),finger=tip,follow=f>=press+2)
    g.mark('follow',pos(button))

def insert(g,topic,press,viewer,model,offset=0):
    # Cut to a dedicated viewer POV at the front of the set.
    q=T(0,3.48,8)
    g.person('viewer',model,(.11,10.02),180,'happy' if g.f>press+8 else 'wow',
             pos(q),{1:pos(q,-.69,-.18,.09),-1:pos(q,.91,-1.1,.55)})
    g.rod(g.people['viewer']['tips'][0],pos(q,.92,-1.13,.585),.11,'ffd1ac')
    g.rod(g.people['viewer']['tips'][1],pos(q,-.69,-.18,.09),.11,'ffd1ac')
    phone(g,q,topic,press,viewer,shift=offset)

def finish(g,file,camera_id):
    p=plan(file)
    if not 0<=g.f<p['frames']:raise ValueError('Frame out of range')
    g.emit(p['cameras'][camera_id])
