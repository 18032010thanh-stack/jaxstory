"""Blocking for the approved 1,004-frame 'Bóng vào thùng' cut."""
from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
from math import sin, cos, pi, atan2

import numpy as np

import core as C
from core import I,T,X,Y,Z,V,box,orb,cyl,stick,screen,smooth,sat,mix,character,scale,point

ROOT = Path(__file__).parent
ASSETS = ROOT/'assets'
CUTS = (0,51,86,132,194,269,343,418,492,567,642,705,745,802,834,876,929,961,1004)
FPS = 30
NAMES = ("Hook","Khoe kênh","Chặn mốc","Tụt xuống 98","Camera ghi","Ném hụt","Làm lại",
         "Thấy rõ điểm trượt","Lượt 47","Ném trúng","Đăng thành phẩm","Trở lại hành lang",
         "Đưa clip tới người xem","Chờ công bố","Hưởng ứng","Một triệu","Hai người khựng lại","Đảo vị thế")
RELEASE = 0.63
LAND = 1.47

@lru_cache(None)
def asset_rig(who):
    a = json.loads((ASSETS/'avatars_classic'/who/'avatar.json').read_text())
    return {**a['parts'], **{'acc'+str(i): val for i,val in enumerate(a['accessories'])}}

C.rig = asset_rig
C.objects.setdefault("bucket", [])

@dataclass(frozen=True)
class Shot:
    scene: str
    eye: tuple
    focus: tuple
    fov: float
    light: str
    objects: list
    screens: list

def finish(scene, eye, focus, fov, light='day'):
    objects = []
    for kind, group in C.objects.items():
        objects += [(kind,(color,fx,round(r,5)),m,size,None) for m,size,color,r,fx in group]
        group.clear()
    objects += C.cmds
    C.cmds.clear()
    screens = C.screen_log.copy()
    C.screen_log.clear()
    return Shot(scene,tuple(eye),tuple(focus),fov,light,objects,screens)

def B(x,y,z,w,h,d,c,r=0,fx=0):
    box(I,(x,y,z),(w,h,d),c,r,fx)

def easing(t, *keys):
    if t <= keys[0][0]:
        return np.array(keys[0][1],dtype=float)
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if t <= b:
            return mix(p,q,smooth(a,b,t))
    return np.array(keys[-1][1],dtype=float)

def dist_path(t, *keys):
    if t <= keys[0][0]:
        return float(keys[0][1])
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if t <= b:
            return (p+(q-p)*(t-a)/(b-a))
    return float(keys[-1][1])

def phone(m, label, w=1.10):
    h=w*2.07
    box(m,(0,0,0),(w+.11,h+.13,.14),'14212c',.065)
    box(m,(-w*.5-.068,.30,0),(.032,.29,.059),'8b9aa4',.01)
    if label:
        screen(m@T(0,0,.074),w,h,label)
    box(m,(w*.30,h*.34,-.076),(.30,.32,.07),'26374a',.025)
    for dy in [-.054,.055]:
        orb(m,(w*.30,h*.34+dy,-.118),(.094,.094,.032),'10151c')

def holding(who,m,t,label,side=-1,height=3.34,amount=1,face='smile',nod=0,turn=0,stride=0):
    x=1.22*side
    y=height+.023*sin(t*7)
    z=1.38
    mphone=m@T(x,y,z)@Z(-side*.032)
    arms=[None,None]
    arms[0 if side<0 else 1]=(x,y-.56,z+.06)
    if amount:
        arms[1 if side<0 else 0]=(-side*.91,2.82+.16*sin(t*8),1.01)
    character(who,m,t,face,nod=nod,turn=turn,arms=arms,stride=stride)
    phone(mphone,label,1.12)

def prop_camera(m,label='rec',s=1):
    m=m@scale(s)
    for a in range(3):
        stick(m@Y(a*2*pi/3),(0,-.36,0),(0,-1.67,.79),.081,'273346')
    cyl(m,(0,-.36,0),.19,.37,'283546')
    box(m,(0,0,0),(1.76,1.13,.50),'182433',.087)
    box(m,(.34,.53,-.06),(.54,.20,.37),'27364a',.037)
    cyl(m@X(pi*.5),(0,-.36,0),.36,.62,'17202c')
    cyl(m@X(pi*.5),(0,-.68,0),.32,.05,'527a9c')
    if label:
        screen(m@T(-.12,.015,.254),1.30,.78,label)
    orb(m,(.68,.30,.274),.124,'ff333b' if label else '38435d',1)
    box(m,(.67,-.12,.26),(.15,.23,.031),'354657',.03)
    return m

def prop_laptop(label):
    stand=T(-.76,3.80,.28)
    box(stand,(0,0,0),(5.09,2.89,.18),'263247',.08)
    screen(stand@T(0,.01,.097),4.87,2.69,label)
    B(-.76,2.34,1.17,5.08,.12,2.11,'949eb0',.08)
    B(-.76,2.414,1.05,4.2,.021,1.26,'293548',.03)
    for row in range(4):
        for col in range(13):
            B(-2.67+.315*col,2.436,.59+.23*row,.27,.017,.16,'536178',.012)
    B(-.76,2.437,1.93,1.44,.014,.43,'bac5d3',.023)

def desk(x,z,w,d):
    B(x,2.21,z,w,.23,d,'8b5234',.075)
    for dx in [-1,1]:
        for dz in [-1,1]:
            B(x+dx*(w/2-.28),1.04,z+dz*(d/2-.28),.23,2.12,.23,'69412f',.025)

def ball(p,r=.405):
    orb(I,p,r*2,'ff8621')
    shade=V(*p)+[.15*r,.55*r,.28*r]
    orb(I,shade,(.45*r,.19*r,.13*r),'ffba5c')

BUCKET=V(2.20,0,-.22)
STAND=V(-2.60,0,-.43)
CAM_HOME=V(-2.12,1.88,3.34)
BUCKET_Y=1.66

def bucket():
    C.add('bucket',T(*BUCKET),(0,0,0),(1,1,1),'13a9be')
    for x in [-1,1]:
        box(T(*BUCKET),(x*1.22,1.15,0),(.31,.14,.55),'1f8fa8',.047)
    orb(I, (2.20,.032,-.22),(2.82,.025,2.5),'634634',2)

def trial_sign():
    m=T(3.08,2.70,-1.50)@Y(-.12)
    B(3.08,1.25,-1.50,.13,2.51,.10,'374751')
    box(m,(0,0,0),(1.91,1.20,.14),'172737',.06)
    screen(m@T(0,0,.076),1.72,1.03,'try')

def stray_balls(f):
    for x,z,scale_ball in [(1.92,1.58,.38),(3.26,1.05,.42),(3.45,-1.10,.36),(.84,-1.47,.40),(.81,2.14,.44),(4.20,.36,.37)]:
        ball((x,scale_ball,z),scale_ball)
    if f>=343:
        ball((3.93,.39,1.86),.39)
    if f>=492:
        ball((4.51,.40,-.28),.40)

def throw_position(t,mode):
    if mode == 'win':
        keys=((0,(-3.45,2.70,.72)),(.36,(-3.67,3.51,.71)),(RELEASE,(-2.16,3.74,.52)),(.91,(-.49,4.55,.35)),
             (1.14,(.98,3.83,.12)),(1.34,(2.02,2.55,-.14)),(LAND,(2.22,1.84,-.22)),(1.73,(2.24,.47,-.22)))
    elif mode == 'rim':
        keys=((0,(-3.46,2.62,.78)),(.36,(-3.74,3.50,.75)),(.53,(-2.18,3.56,.65)),(.81,(-.46,4.11,.51)),
             (1.15,(1.66,2.83,.52)),(1.38,(2.53,2.04,1.17)),(1.56,(3.18,2.43,1.46)),(1.99,(3.85,.39,1.86)),(2.15,(3.93,.39,1.86)))
    else:
        keys=((0,(-3.45,2.72,.75)),(.30,(-3.61,3.51,.69)),(.52,(-2.13,3.64,.57)),(.78,(-.12,4.29,.43)),
             (1.08,(1.47,3.22,.82)),(1.30,(2.97,1.93,1.00)),(1.48,(3.59,.40,.80)),(1.70,(4.05,.79,.46)),
             (2.08,(4.51,.40,-.28)))
    if t <= keys[0][0]:
        return V(*keys[0][1])
    release_time=keys[2][0]
    if t<release_time:
        return easing(t,*keys[:3])
    # Keep the thrown ball moving through waypoints. The descent accelerates into the bucket.
    for (a,p),(b,q) in zip(keys[2:],keys[3:]):
        if t<=b:
            u=sat((t-a)/(b-a))
            p=V(*p); q=V(*q)
            pos=mix(p,q,u)
            pos[1] += (.12 if mode=='win' else .07)*4*u*(1-u)
            return pos
    return V(*keys[-1][1])

def toss_actor(t,mode):
    p=throw_position(t,mode)
    ang=-.42
    m=T(*STAND)@Y(ang)
    release=RELEASE if mode=='win' else (.53 if mode=='rim' else .52)
    rx=(Y(-ang)@V(*(p-STAND),1))[:3]
    if t<release:
        right=rx+[.13,-.15,-.22]
    else:
        right=easing(t,(release,(.64,3.50,1.65)),(release+.32,(-.32,2.92,1.38)),(release+.75,(-.72,2.45,.40)))
    left=(1.48,2.52,.95)
    react=smooth(1.63,1.91,t) if mode=='win' else 0
    if react:
        right=mix(right,(-1.76,5.41,.23),react)
        left=mix(left,(1.87,5.40,.24),react)
    face='cheer' if react>.45 else 'upset' if t>1.5 and mode!='win' else 'determined'
    character('jax',m,t,face,turn=-.19,nod=-.052,arms=(right,left),lean=.09*sin(pi*sat(t/.85)),stride=.032)
    if not (mode=='win' and t>1.72):
        ball(p)

def home(n,f,t,half=False):
    bucket()
    stray_balls(f)
    if n>=9:
        trial_sign()
    if n==5:
        delta=easing(t,(0,(.55,.08,-.19)),(.60,(.18,.035,-.07)),(1.14,(0,0,0)))
        prop_camera(T(*(CAM_HOME+delta)), 'rec' if t>=1.0 else None, .89)
        a=smooth(.58,1.41,t)
        m=T(-2.41-.67*a,0,2.69-2.34*a)@Y(1.07-.91*a)
        arms=[(-.97,2.86,1.46),(1.12,2.76,1.42)] if a<.57 else [None,None]
        character('jax',m,t,'determined',arms=arms,nod=.16*(1-a),stride=.52*sin(12*t)*sin(pi*a))
        ball((-3.16,.44,.64),.44)
        return finish('dining_room',(-.80+1.12*smooth(.8,2.35,t),5.73,14.9-.86*t/2.5),(-.24,2.42,.10),51)
    prop_camera(T(*CAM_HOME)@Y(-.10),'rec',.89)
    if n==6:
        toss_actor(t,'rim')
        return finish('dining_room',(.20-.62*t/2.5,5.89,14.5),(-.13,2.50,.09),51)
    if n==7:
        k=sin(pi*smooth(.04,1.7,t))
        m=T(-2.94,-.19*k,-.35)@Y(-.53)
        arm=easing(t,(0,(-1.37,2.49,.44)),(.67,(-.74,1.52,1.48)),(1.29,(-.79,2.88,1.35)),(2.4,(-.90,3.09,1.42)))
        character('jax',m,t,'upset' if t<.78 else 'determined',nod=.40*k-.11*smooth(1.5,2.0,t),turn=-.23,lean=.56*k,arms=(arm,None))
        pp=easing(t,(0,(-2.46,.40,.62)),(.69,(-2.46,.40,.62)),(1.37,(-2.63,2.63,.48)),(2.3,(-2.72,3.07,.55)))
        ball(pp)
        return finish('dining_room',(-2.55+.52*t/2.5,5.25,11.8),(-1.56,2.70,.03),47)
    if n==8:
        toss_actor(t,'wide')
        return finish('dining_room',(1.66-1.2*t/2.5,6.53,14.89),(.10,2.49,.49),52)
    if n==9:
        m=T(*STAND)@Y(-.39)
        p=easing(t,(0,(-3.38,2.68,.67)),(1.25,(-3.38,2.74,.67)),(2.49,(-3.45,2.70,.72)))
        ar=(Y(.39)@V(*(p-STAND),1))[:3]+[.15,-.20,-.16]
        character('jax',m,t,'determined',nod=-.096,turn=-.21,arms=(ar,(1.2,2.6,1)))
        ball(p)
        return finish('dining_room',(.47+.38*t/2.5,5.95,14.5),(.21,2.72,.05),51)
    if n==10:
        toss_actor(t,'win')
        return finish('dining_room',(.33-.31*t/2.5,5.9,15.3),(.02,2.64,.10),32 if half else 51)
    raise ValueError(n)

def bedroom(n,t):
    # The bedroom is the source set. Its bed is on the right of the image.
    if n==10:
        a=smooth(1.54,2.47,t)
        yaw=-.11-1.18*a
        x=3.61+2.41*a
        y=sin(10*a)*.064 if a else 0
        hands=[(-.80,4.01,1.35),(1.05,3.51,1.16)] if .62<t<1.56 else [( -.93,3.37,1.10),None]
        character('theo',T(x,y,-.53)@Y(yaw),t,'yawn' if .72<t<1.53 else 'smile',
                  nod=-.16*sin(pi*smooth(.58,1.66,t)),arms=hands if a<.35 else [None,None],stride=.54*sin(a*13))
        prop_camera(T(2.71,2.92,2.03)@Y(.35),'vlog' if t<1.76 else None,1.19)
    else:
        a=smooth(.08,.94,t)
        jump=.74*sin(pi*a)
        m=T(6.07+2.06*a,2.59*a+jump,-1.03-.30*a)@Y(-1.24+.53*a)@X(-1.51*a)
        character('theo',m,t,'sleep' if a>.67 else 'yawn',shadow=False,
                  arms=((-1.28,3.28,.45),(1.28,3.27,.46)),breath=.66)
        b=smooth(.64,1.32,t)
        box(T(8.12,2.96,-.40+.65*b)@X(.035),(0,0,0),(4.85,.20,3.74*b+.01),'4386ed',.08)
    return finish('bedroom',(4.94 if n==10 else 6.75,5.96,10.53),(4.87 if n==10 else 7.44,3.21,-.36),31,'night')

def upload(f,t):
    desk(-.77,.86,5.57,2.70)
    prop_laptop('upload:'+str(f))
    prop_camera(T(-3.79,1.74,1.89)@Y(.30),None,.78)
    p=smooth(.20,.69,t)-smooth(.72,1.11,t)
    yaw=2.66-1.06*smooth(1.47,2.02,t)
    m=T(2.86,0,2.21)@Y(yaw)
    character('jax',m,t,'smile' if t>1.62 else 'determined',nod=.12,turn=-.25,
              arms=(None,(1.11,2.67+.37*p,.71+.97*p)))
    return finish('dining_room',(-.05+.37*t/2.1,5.60,10.48),(0,3.67,.62),30)

def background(f):
    t=f/30
    for i,(name,x,z) in enumerate((('mia',5.64,-12.3),('ben',-5.33,-15.3),('ivy',2.05,-20.2))):
        p=(t*.61+i*4)%6
        character(name,T(x+.07*sin(t*2+i),0,z+p)@Y(.20-.34*i),t+i,'smile',stride=.42*sin(t*7+i),shadow=False)

def corridor(n,f,t):
    background(f)
    q=t/((CUTS[n]-CUTS[n-1])/30)
    if n==1:
        j=T(-.16-.73*smooth(-.24,1.46,t),0,.72+.82*smooth(-.42,1.87,t))@Y(.09)
        theo=T(-2.42+.36*smooth(-.26,.8,t),.025*sin(9*t),-.24+.5*smooth(-.20,1.13,t))@Y(.31)
        kai=T(2.14-.29*smooth(-.25,.83,t),0,-.12+.42*smooth(-.22,1.16,t))@Y(-.44)
        character('theo',theo,t,'grin',arms=(None,(1.20,3.08,1.35)),turn=.34,stride=.21*sin(t*9+.6))
        character('kai',kai,t,'grin',arms=((-1.04,3.05,1.43),(1.22,2.46,.91)),turn=-.34,stride=.19*sin(t*10+.82))
        holding('jax',j,t,'jax99',side=1,height=3.08,face='upset',turn=.24,nod=.14,stride=-.36*sin(t*8+.6))
        return finish('school_hall',(1.16-1.05*q,5.21,11.48-.69*q),(0,2.81,.29),49)
    if n in (2,12,17):
        a=smooth(.20,1.00,t) if n==17 else 0
        advance=.26*sin(t*2.1) if n==12 else 0
        holding('theo',T(-1.93,0,-.20+advance)@Y(.082),t,'theo',side=1,height=3.57-1.04*a,
                face='shock' if t>.21 and n==17 else 'grin',turn=.175-0.16*a,amount=1 if n!=17 else 0)
        holding('kai',T(1.91,0,-.04+advance)@Y(-.09),t,'kai',side=-1,height=3.49-.94*a,
                face='shock' if t>.13 and n==17 else 'grin',turn=-.165+0.15*a,amount=1 if n!=17 else 0)
        if n==12:
            character('zoe',T(2.78,0,-4.28+.72*q)@Y(-.18),t,'smile',stride=.48*sin(t*10))
        return finish('school_hall',(.28-.33*q,4.31,10.4-.61*q),(0,3.07,-.13),50 if n!=12 else 54)
    if n==3:
        m=T(.43,0,.19)@Y(-.11)
        tap=smooth(.28,.69,t)-smooth(.72,1.07,t)
        character('kai',m,t,'grin',nod=.115,arms=((-1.19,2.92,1.27),(.94-.91*tap,2.93,1.32+.56*tap)))
        character('theo',T(-2.35,0,-1.03)@Y(.39),t,'grin',nod=.10,turn=.43,arms=(None,(1.34,2.84,.85)))
        phone(T(-.19,3.46,1.91)@Z(-.055)@Y(.055),'kai-before' if t<.69 else 'kai-after',1.39)
        return finish('school_hall',(.20-.45*q,4.09,7.27-.66*q),(.02,3.79,1.34),41)
    if n==4:
        for i,name in enumerate(('theo','kai')):
            s=-1 if i==0 else 1
            a=smooth(.21+i*.08,1.18,t)
            m=T(s*(2.09+.86*a),.031*abs(sin(t*10)),-1.26-3.40*a)@Y(s*(.36+2.98*a))
            character(name,m,t,'grin',stride=.45*sin(t*10+i),arms=(None,None))
        k=smooth(.49,1.31,t)
        h=smooth(.43,1.21,t)
        hand=easing(t,(0,(-.77,2.53,.98)),(.98,(-1.12,2.48,.65)),(1.47,(-.10,3.51,1.34)),(2.1,(-.33,3.44,1.13)))
        character('jax',I,t,'determined' if k>.62 else 'upset',nod=.24*(1-k)-k*.075,
                  arms=(hand,(.81+1.12*h,2.56-1.09*h,1.02-.70*h)))
        phone(T(.83+1.16*h,3.01-1.02*h,1.64-.78*h)@Y(1.3*h),'jax99' if t<.22 else 'jax98',1.17)
        return finish('school_hall',(.20-.78*q,3.43+1.11*k,7.34-1.11*q),(.48-.48*k,3.03+1.10*k,.72),44)
    if n==13:
        character('jax',T(-2.08,0,1.01)@Y(2.92),t,'smile',nod=.10,arms=((-.95,2.10,.62),None))
        phone(T(-2.46,1.53,1.27)@Y(.15),'ring0',.96)
        for i,(name,x,z) in enumerate((('ben',2.64,-.16),('mia',-.18,-1.0))):
            a=smooth(.28+i*.11,1.15,t)
            character(name,T(x+(.24 if i else -.38)*a,0,z+.35*a)@Y(-.47+i*.93),t+i,
                      'cheer' if t>1.1 else 'smile',arms=((( -.68,3.65,1.27)) if t>1.2 and i else None,None),turn=-.19+i*.50)
        holding('zoe',T(.60,0,.28)@Y(.16),t,'watch',side=-1,height=3.49,face='smile',turn=.24)
        return finish('school_hall',(-.63+.35*q,5.01,11.43-.72*q),(.34,3.03,.46),47)
    if n in (14,15):
        a=smooth(0,.37,t) if n==14 else 1.0
        p=0 if n==14 and t<.20 else min(99,round(99*(1-(1-sat((t-.20)/.79))**2.16))) if n==14 else 99
        character('jax',T(-.50,0,-.72)@Y(2.86),t,'smile',arms=((-1.02,2.0,.41),None))
        phone(T(.19,2.37,1.02)@Z(-.03),'ring'+str(p),1.42)
        eye=mix((-.72,4.13,8.93),(.19,2.46,4.36),a)
        foc=mix((-.39,2.93,-.2),(.19,2.37,1.08),a)
        return finish('school_hall',eye,foc,49)
    if n==16:
        a=smooth(0,.53,t)
        m=T(1.02,0,-.50)
        character('jax',m,t,'cheer',nod=-.052,turn=-.28,arms=((-1.47,2.76,1.43),None))
        phone(T(-.29,3.32+.20*a,1.23+.06*a)@Y(-.23+.23*a)@Z(-.056+.053*a),'million',1.47)
        return finish('school_hall',(-.18-.09*a,3.82,6.44-.39*a),(-.13,3.51,1.04),46)
    if n==18:
        a=smooth(0,.65,t)
        for i,name in enumerate(('theo','kai')):
            s=-1 if i==0 else 1
            m=T(s*(1.79+2.4*a),0,.31-.32*a)@Y(-s*.39*a)
            holding(name,m,t,'theo' if i==0 else 'kai',side=s,height=2.53-.68*a,face='shock',turn=-s*.47,amount=0,stride=.50*sin(a*11))
        a2=smooth(.27,1.44,t)
        z=-5.07+6.28*a2
        holding('jax',T(-.65,0,z),t,'million',side=1,height=2.54,face='cheer',amount=0,stride=.59*sin(a2*19))
        character('zoe',T(1.19,0,z-.59),t,'smile',turn=-.12,stride=.57*sin(a2*19+1))
        return finish('school_hall',(0,4.92,12.95+.61*q),(0,2.73,-.41),50)
    raise ValueError(n)

def build(n,f,layer='full'):
    if not CUTS[n-1]<=f<CUTS[n]:
        raise ValueError((n,f))
    t=(f-CUTS[n-1])/FPS
    if n==10 or n==11:
        if layer=='top':
            return bedroom(n,t)
        if n==11:
            return upload(f,t)
        return home(10,f,t,half=True)
    if 5<=n<=9:
        return home(n,f,t)
    return corridor(n,f,t)
