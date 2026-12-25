"""I Came to See You. Fan fair, left waiting bay and right entrance."""
from functools import lru_cache
from math import exp
import engine
from engine import camera,render
from art import phone as handset,headshots
from library.actions import CAST
from library.jax20 import actor
from library.jax20.AI1.common.stagecraft import (
    T,X,Y,Z,S,pt,t,u,mix,track,arm,link,box,cyl,ball,texs,
    phone,label,INK,GOLD,MILK,Image,ImageDraw,font,np,sin,cos,pi)
from episodes.ep09v3_clock import CUTS,CLICK,LOAD,REVEAL,END,screens

SEA='20647b'
PINK='f65060'
SKY='2597ee'
PAPER='da965c'
def pulse(f,a,b,c,d):
    return t(f,a,b)-t(f,c,d)

def pose(x,z=0,yaw=0,step=0,sit=0):
    return T(x,3.052+.126*abs(step)-1.498*sit,z)@Y(yaw)

# Every sample comes from the rigid transforms used by the submitted actor.
from math import degrees, atan2, radians, sqrt, asin
from episodes.ep09v2 import bunny, carton, earbase

_cast={}
_lengths=[]
_view=None

def performance():
    if _view is None:raise ValueError('Camera missing')
    return [*_view, round(max(_lengths,default=0.),7),len(_lengths),dict(_cast)]

def record_limb(matrix):
    basis=matrix[:3,:3]
    _lengths.append(float(np.max(abs(basis.T@basis-np.eye(3)))))

def reach(m,i,goal):
    # Rotate only. A wrist outside the reach sphere requires a new stance.
    base=pt(m,1.5*(2*i-1),.58,0)
    axis=engine.unit(base-np.asarray(goal))
    side=engine.unit(np.cross(axis,[0,0,1] if abs(axis[2])<.96 else [0,1,0]))
    q=T(*base)
    q[:3,:3]=np.column_stack((side,axis,np.cross(side,axis)))
    return q@T(0,-.58,0)

def person(w,m,e='smile',hands=None,step=0,**kw):
    turn=kw.get('turn',0)
    stride=kw.pop('leg',32*step)
    sit=float(kw.pop('sit',0))
    angles=kw.pop('arms',(18+37*step,18-37*step) if step else (0,0))
    out=kw.pop('out',(0,0))
    arms={i:arm(m,i,angles[i],out[i]) for i in (0,1)}
    arms.update(kw.pop('arm_pose',{}))
    for i,g in (hands or {}).items():arms[i]=reach(m,i,g)
    start=len(engine.queue)
    h=actor(w,m,e,arm_pose=arms,leg=stride,sit=False,**kw)
    yaw=lambda a:round(degrees(atan2(a[0,2],a[2,2])),3)
    _cast[w]=[yaw(m),yaw(h),round(float(m[0,3]),3),round(float(m[2,3]),3),round(float(stride),3)]
    plain=w in ('j','a','b','lead_m','lead_f','father_new')
    for i,s in enumerate((-1,1)):
        record_limb(arms[i])
        # Rotate the full leg at the hip, including during sitting. Fan the feet apart.
        pivot=m@T(.5*s,-1,0)@Y(14*s*sit)
        angle=-stride*s-89*sit
        leg=pivot@X(angle)@T(0,-1,0)
        if sit and low(leg)<.03:
            for a in range(1,94):
                leg=pivot@X(angle-a)@T(0,-1,0)
                if low(leg)>.03:break
        record_limb(leg)
        if plain:replace_part(start+1+2*i,leg)
        else:
            ix=start+1+5*i
            replace_part(ix,leg@T(0,.18,0)@S(.989,1.64,.99))
            replace_part(ix+1,leg@T(0,-.80,.03)@S(.995,.4,1.08))
    return h

def lens(f,at,w,yaw=0,elev=5,roll=0):
    global _view
    _view=[round(float(yaw),3),round(float(elev),3)]
    camera(at,w,yaw,elev,roll,.68)

def arcade(f):
    # Lit side galleries give the reverse angles a physical destination.
    for side in (-1,1):
        wall=T(side*18,0,3)@Y(-90*side)
        box(wall@T(0,6,0),27,13,.3,'226083')
        for ix in range(-5,6):
            for iy in (9.2,11.52):
                box(wall@T(ix*2.61,iy,.21),2.23,1.81,.15,'5396ae')
                box(wall@T(ix*2.61,iy,.31),.1,1.81,.11,'214968')
                box(wall@T(ix*2.61,iy,.31),2.23,.1,.11,'214968')
        for i in range(-2,3):
            m=wall@T(i*5.2,0,.22)
            box(m@T(0,3.45,0),4.78,6.9,.14,'226083')
            for n in (-1,1):
                box(m@T(n*2.29,3.22,.21),.17,6.44,.25,'e5b269')
            for k in (-2,-1,0,1,2):
                box(m@T(k*.92,5.6,.88)@X(20),.92,.24,1.83,'fff1d0' if k%2 else PINK)
                ball(m@T(k*.92,5.19,1.74),.92,.89,.25,'fff1d0' if k%2 else PINK)
                ball(m@T(k*.9,7.72+.07*k*k,.37),.25,.25,.25,'fff08d')
            box(m@T(0,1.14,.7),4.39,2.28,1.67,'e56c66')
            box(m@T(0,2.28,.7),4.61,.19,1.84,MILK)
            for n in range(3):
                g=m@T(n-1,2.78,.88)
                c=['fab74f','60d7d1','f96684'][n]
                ball(g,.85,.88,.8,c)
                for s in [-1,1]:
                    ball(g@T(s*.22,.5,0),.21,.53,.24,c)
                    ball(g@T(s*.165,.04,.4),.09,.12,.09,INK)
    for s in (-1,1):
        m=T(11.4*s,0,-3.4)
        box(m@T(0,3.7,0),3.88,7.4,.31,INK)
        box(m@T(0,3.67,.21),3.57,6.94,.08,'148a99')
        for i in range(3):
            g=m@T(0,1.1+1.79*i,.31)@Z(45+3*sin(f*.057))
            box(g,.86,.86,.12,['ffcb53','fe8b9c','e8ffff'][i])
        label(m@T(0,6.35,.28),'FAN CLUB',3.42,.86,INK)
    # Floor inlays, angled shop windows and moving bulbs provide parallax.
    for i in (-1,1):
        for x in range(7,14):
            box(T(i*x,.039,4.37)@Y(45),.51,.027,.51,SEA if x%2 else PINK)
    for i in range(-7,8):
        y=8.41+.012*i*i
        ball(T(i*.74,y,-2.44),.249,.249,.249,MILK if (f//6+i)%5 else 'ff9747')


def booth(f):
    arcade(f)
    box(T(0,-.16,0),60,.32,55,'ffdaa0')
    for i in range(-5,6):
        box(T(i*2.5,.009,-.4),2.48,.01,19,'ffd693' if i%2 else 'ffdda3')
    box(T(0,7,-8),65,28,.4,'ffdfae')
    for side in (-1,1):
        box(T(side*24,9,4),.2,38,53,'ffdfae')
    for i in range(-10,11):
        x=1.32*i+.8
        y=9.49+.014*x*x
        box(T(x,y,-6.28)@Z(45+8*sin(.05*f+i)),.88,.88,.113,[SEA,'f96069',GOLD][i%3])
        ball(T(x,y-.85,-6.28),.23,.23,.15,MILK)
    if f>=1128:
        for i in range(58):
            fall=(.129*(f-1128)+i*1.73)%9
            box(T((i*5.71)%17-10+sin(i+fall)*.26,14.9-fall-.079*(f-1128),.3+i%4)@Z(i*45+f*6)@Y(i*77+f*4),.17,.32,.08,[GOLD,'fa677c','40cdbe',MILK][i%4])
    box(T(.8,3.53,-4.95),12.62,7.12,.34,SEA)
    for side in (-1,1):
        x=.8+side*6.25
        box(T(x,3.75,-4.45),.55,7.5,.66,'d23454')
        for i in range(8):
            ball(T(x,.55+i*.85,-4.07),.24,.24,.13,'fff5ac')
        for i in range(5):
            box(T(.8+side*(7.9+i*2),3.7,-6.05),1.95,7.4,.28,'71b9bf' if i%2 else 'ff9867')
    for i in range(-6,7):
        x=i*1.02+.8
        c='ff6465' if i%2 else 'fff0c6'
        box(T(x,7.12,-3.95)@X(23),1.014,.36,2.73,c)
        ball(T(x,6.6,-2.74),1.05,1,.26,c)
    label(T(.8,7.4,-2.5),'FAN FEST',6.24,1.46,INK,'ffe68c')
    for j in (-1,1):
        for i in range(3):
            box(T(.8+j*(3.7+i*.78),7.27,-2.47)@Z(45),.5,.5,.12,GOLD)
    for i in range(-4,6):
        x=.7+i*1.15
        y=5.42+.029*(x-1)**2
        box(T(x,y,-4.66)@Z(45+5*sin(.063*f+i)),.5,.5,.13,[GOLD,'fa8e88','a8eee4'][i%3])
    if 200<=f<240:
        far=pose(7.93-.94*t(f,200,239),-1.22,-4,sin(.35*f))
        ben(far,'smile',turn=-7,nod=12,step=sin(.35*f),arms=(57,65))
        handset(far@T(0,-.14,1.56)@Y(180),mode='off')
    # One shallow wing. Keep every exchange on the near side of the wall.
    box(T(-3.88,2.56,-2.37),.31,5.16,2.06,'ff9672')
    box(T(-6.81,2.27,-3.42),6.11,4.54,.32,'9be1d0')
    for i in range(5):
        box(T(-8.81+i*1.09,2.28,-3.22),.065,4.43,.08,'6dc5bd')
    cyl(T(.2,.027,.34),10.5,.035,9.65,'f25069')
    cyl(T(.2,.049,.34),10.09,.014,9.21,'ffc668')
    cyl(T(.2,.06,.34),9.88,.012,9.0,'dc3557')
    for i in (-1,1):
        box(T(-1.25+i*.55,.071,.84),.77,.012,.09,MILK)
    # Swing sign and base share the same axle.
    down=t(f,307,321)
    m=T(-5.96,.16,2.23)@X(89*down)@T(0,.69,0)
    if 300<=f<340:
        label(m,'JAX',2.44,1.26,INK)
        box(T(-5.96,.116,2.23),2.53,.21,.43,GOLD)
    else:
        box(T(-5.96,.094,2.92),2.39,.04,1.24,INK)
    for side in (-1,1):
        for i in range(3):
            x=.8+side*(7.9+.77*i)
            y=4.22+.66*(i%2)+.12*sin(.077*f+2*i)
            link([x,y,-2.7],[.8+side*8.5,1,-2.75],.016,MILK)
            ball(T(x,y,-2.7),.99,1.32,.98,['fc5871','ffbc3d','06adb3'][i])


def hood(m,turn=0,nod=0,roll=0):
    return m@T(0,1.777,0)@Y(turn)@X(nod)@Z(roll)

def masked(code,m,turn=0,nod=0,roll=0,blink=False,**kw):
    # Use the five actual textured body pieces under the enclosed mascot shell.
    start=len(engine.queue)
    person(code,m,'smile',**kw)
    del engine.queue[start+5:]
    bunny(hood(m,turn,nod,roll),blink,roll*.3)

def replace_part(index,m):
    va,_,c,tx,k,cast=engine.queue[index]
    engine.queue[index]=(va,m.T.tobytes(),c,tx,k,cast)

def low(q):
    return q[1,3]-abs(q[1,1])-.5*(abs(q[1,0])+abs(q[1,2]))

def fall(f):
    # Slipping foot crosses as the supporting heel catches. The palm beats the hips.
    k=u(f,2,23)
    r=sin(pi*k)
    slide=t(f,0,23)
    bounce=0 if f<23 else .139*abs(sin(.373*(f-23)))*exp(-.116*(f-23))
    y=3.082+.188*r-1.496*k*k+bounce
    pitch=-19*r-3*slide
    h=.58*cos(radians(pitch))
    # Sink onto the supporting shoulder, then unload. Never lengthen the arm.
    loaded=degrees(atan2(h,1.5)+asin(min(1,max(-1,(y-1.68)/sqrt(h*h+2.25)))))
    roll=25*r+(loaded-25*r)*pulse(f,15,21,26,40)
    j=T(-1.25-1.74*slide,y,.53*slide)@Y(17*slide)@Z(roll)@X(pitch)
    b=pose(3.76-.73*t(f,0,8)+.99*t(f,11,36),.1-1.86*t(f,9,46),-14-18*t(f,5,18))
    push=reach(b,0,mix(pt(j,2,.58,0),pt(arm(b,0,32),0,-1,0),t(f,4,17)))
    if f==0:
        b=T(*(pt(j,2,.58,0)-pt(push,0,-1,0)))@b
        push=reach(b,0,pt(j,2,.58,0))
    return j,b,push

def legs(j,f):
    out=[]
    for s in (-1,1):
        v=t(f,5 if s>0 else 11,23)
        hinge=j@T(.5*s,-1,0)@Z(14*sin(pi*u(f,1,19)))@X(-87*v+15*s*sin(pi*u(f,0,18)))
        for n in range(110):
            q=hinge@X(-n)@T(0,-1,0)
            if low(q)>.033:break
        out.append(q)
    return out

def flying(f):
    k=u(f,4,40)
    w=u(f,40,62)
    v=u(f,62,76)
    x=-1.25+2.34*(1-(1-k)**2)+.79*w+.27*v
    y=4.859+4.12*k-7.75*k*k+.91*4*w*(1-w)+.295*4*v*(1-v)
    return T(x,y,.15+1.34*k+.32*w)@Y(-15*k)@Z(-360*t(f,4,40)-23*sin(pi*w)+8*sin(pi*v))

def brace_arm(j,f):
    r=sin(pi*u(f,0,24))
    catch=t(f,14,21)-t(f,26,44)
    return reach(j,0,mix(pt(arm(j,0,39+49*r,18+19*r),0,-1,0),pt(j,-1.5,.58,0)-[0,1.58,0],catch))

def opening(f):
    j,b,push=fall(f)
    brace=brace_arm(j,f)
    r=sin(pi*u(f,0,24))
    start=len(engine.queue)
    person('j',j,'shut' if f<6 or 21<=f<26 else 'panic' if f<21 else 'sad',
           turn=9+20*t(f,25,47),nod=-8*r+8*t(f,31,51),roll=6*r,tear=.46*t(f,39,52),
           arm_pose={0:brace,1:arm(j,1,23+102*r-18*sin(pi*u(f,23,32)),8+19*r)})
    for i,q in zip([1,3],legs(j,f)):
        record_limb(q)
        replace_part(start+i,q)
    if f<5:del engine.queue[start+5:]
    person('b',b,'cool' if f<15 else 'laugh',turn=-22,nod=15+5*sin(.32*f),arm_pose={0:push},arms=(10,27))
    bunny(flying(f),False,6*r)
    k=t(f,1,32)
    cam=t(f,1,26)
    shock=4.1*sin(.94*f)*exp(-.126*f)+2.6*sin(.92*(f-23))*pulse(f,22,23,24,32)
    lens(f,( .75-2.63*k,3.53-1.28*cam,.72),10.61-2.27*k,-13+33*cam,3+14*cam,shock-5*r)

def theft(f):
    j=pose(-2.99,.53,17+29*t(f,54,126)-20*t(f,173,225),sit=1)
    walk=t(f,53,87)
    squat=pulse(f,76,94,98,117)
    enter=t(f,96,130)
    retreat=t(f,162,182)
    offer_angle=t(f,107,139)
    a=T(6.5-3.38*walk-1.35*enter+.27*retreat,3.06-1.49*squat+.11*sin(f*.42)*(1-walk),.39)@Y(-43-5*offer_angle+62*retreat)@X(16*squat)
    offer=t(f,121,148)
    on=t(f,178,194)
    point=track(f,(96,[2.4,1.229,1.81]),(117,[1.25,3.04,1.77]),(130,[.64,3.11,1.8]),
                (151,[-.51,2.86,1.26]),(161,[-.51,2.86,1.26]),(172,[1.71,4.43,1.86]),(180,[2.04,6.63,.54]),(194,[2.04,4.837,.39]))
    hat=flying(f) if f<=96 else T(*point)@Y(-15+10*retreat)@Z(8*sin(.2*f)*(1-on))
    if f>=194:hat=hood(a,-5,0,6*sin(.36*f))
    b=pose(3.82+.13*sin(.09*f)-2.69*t(f,51,75),-1.64,-29)
    if f<120:
        sign=t(f,59,73)-t(f,80,94)
        person('b',b,'laugh',turn=-16+78*sign,nod=18-16*sign,arms=(37,19+113*sign))
    elif f>=200:
        down=t(f,200,218)
        b=T(5.95-1.18*down,3.07-1.51*down,.6)@Z(24*sin(pi*down))@X(-15*sin(pi*down))
        person('b',b,'laugh',turn=-30,nod=5*sin(.37*f),sit=down,arms=(38+96*sin(pi*down),73+53*sin(pi*down)))
    grasp=t(f,79,96)*(1-t(f,190,208))
    targets={i:mix(pt(a,1.5*s,-.83,.68),pt(hat,s*1.16,-.22,.12),grasp) for i,s in enumerate((-1,1))}
    pos=len(engine.queue)
    person('a',a,'smile' if f<158 else 'laugh',turn=34*pulse(f,54,66,76,91)-12+17*retreat,nod=11-22*retreat,
           hands=targets,leg=26*sin(.38*f)*(1-walk),sit=squat)
    if f>=189:del engine.queue[pos+5:]
    level=t(f,84,116)-t(f,211,237)
    tryit=pulse(f,128,150,161,173)
    aim=mix(pt(arm(j,1,24+49*level),0,-1,0),pt(hat,-1.16,-.28,.08),tryit)
    person('j',j,'sad' if f<121 or f>=190 else 'wow' if f<142 or f>=162 else 'smile',turn=19-33*t(f,176,227),
           nod=9-17*level-14*pulse(f,164,177,182,205)+8*t(f,214,239),sit=True,
           tear=.88*t(f,198,235),arm_pose={1:reach(j,1,aim)},arms=(18+57*level,12))
    bunny(hat,f in (98,99),sin(.27*f)*4)
    if f<86:lens(f,(.1+1.01*walk,2.75,1),11.55-1.19*walk,19-33*walk,6-4*walk)
    elif f<120:lens(f,(.61-.58*enter,2.17+1.04*enter,1.01),10.13-1.73*enter,-16-13*enter,12-6*enter)
    elif f<162:lens(f,(-.65,3.31-.48*offer,1.31),8.34-1.04*offer,-27+21*offer,15-10*offer,-2+3*offer)
    elif f<200:lens(f,(-.38+.36*retreat,3.09+1.14*retreat,.69),7.91+.58*retreat,-8+35*retreat,6-9*retreat,-4*sin(pi*retreat))
    else:
        v=t(f,200,239)
        lens(f,(1.83,3.42-.35*v,.42),14.74-1.21*v,14-24*v,16-10*v,-3+5*v)
def boast(f):
    who,n,start=('b',100000,240) if f<260 else ('a',10000,260) if f<280 else ('j',9,280)
    lift=t(f,start,start+10)
    m=pose(0,1)
    alpha=42+26*(.57+.43*lift)
    grips={i:m@T(s*1.5,.58,.055)@Y(-s*44)@X(-alpha)@T(0,-.58,0) for i,s in enumerate((-1,1))}
    person(who,m,'sad' if who=='j' else 'laugh',nod=2+4*sin(f*11/30),roll=3*sin(f*7/30),arm_pose=grips)
    handset(m@T(0,.56-1.58*cos(radians(alpha)),.28+1.35*sin(radians(alpha)))@X(-7),n,CAST[who],'stats',w=1.044)
    if who=='a':
        # Lift the mask while exposing the cap and face in Mimi's boast.
        bunny(T(.94,6.29,1.16)@Z(-24)@Y(-11))
    lens(f,(0,4.17-.79*lift,2.37),3.37-1.45*lift,(1 if who=="a" else -1)*(8-8*lift),6,3-3*lift)

def withdraw(f):
    k=t(f,320,339)
    m=T(-4.25-1.81*k,1.55+.47*sin(pi*k),.61+1.27*k)@Y(-34-28*k)
    aim=pt(T(-5.96,.16,2.23)@X(89*t(f,307,321)),.84,1.21,0)
    hand=mix(pt(m,-1.4,-.69,.62),aim,pulse(f,300,307,318,328))
    person('j',m,'sad' if f<315 else 'cry',turn=16-27*k,nod=13-6*k,hands={0:hand},
           arms=(13,11+48*sin(pi*k)),sit=1,tear=.91*t(f,305,323))
    lens(f,(-5.11-.88*k,2.22,1.28),6.03-1.97*k,-8-47*k,16-12*k)

def knock(f,a,b):
    return max(pulse(f,i-5,i,i+1,i+6) for i in (a,b))

def chest(m,side,f,a,b):
    hit=knock(f,a,b)
    ready=pulse(f,a-10,a-4,b+2,b+12)
    return mix(pt(m,side*1.47,-.8,.47),pt(m,.41*side,.22,.92+.72*(1-hit)),ready)

def segment(a,b,width,c):
    q=np.array(b)-a
    d=np.linalg.norm(q)
    y=q/d
    x=np.cross(y,[0,0,1] if abs(y[2])<.96 else [1,0,0])
    x=x/np.linalg.norm(x)
    h=T(*mix(a,b,.5))
    h[:3,:3]=np.column_stack((x,y,np.cross(x,y)))
    box(h,width,d+.07,width,c)

def elbow_points(m,s,amount):
    # Two rigid links total 1.58 from shoulder to distal palm.
    p=pt(m,1.5*s,.58,0)
    a=radians(68*amount)
    b=radians(18+109*amount)
    u=np.array([s*sin(a)*.91,-cos(a),sin(a)*sqrt(1-.91**2)])
    v=np.array([-s*sin(b)*.987,-cos(b),sin(b)*sqrt(1-.987**2)])
    joint=p+.79*(m[:3,:3]@u)
    return p,joint,joint+.79*(m[:3,:3]@v)


def hello(code,m,expression,s,bend,**kw):
    # Split the greeting arm at a real joint. Keep the other arm and costume intact.
    start=len(engine.queue)
    h=person(code,m,expression,**kw)
    if code=='j':
        del engine.queue[start+(2 if s<0 else 4)]
    elif code in ('k','n'):
        idx=start+(3 if s<0 else 8)
        del engine.queue[idx:idx+3]
    else:raise ValueError(code)
    rigid_greeting(code,m,s,bend)
    return h

def rigid_greeting(code,m,s,bend):
    shoulder,elbow,fist=elbow_points(m,s,bend)
    _lengths.extend(abs(float(np.linalg.norm(a-b))/.79-1) for a,b in ((shoulder,elbow),(elbow,fist)))
    shirt={'j':'1877e5','k':'0e9ecb','n':'262742'}[code]
    segment(shoulder,elbow,.793,shirt)
    box(T(*elbow),.74,.75,.78,shirt)
    segment(elbow,mix(elbow,fist,.73),.74,shirt)
    segment(mix(elbow,fist,.68),mix(elbow,fist,.78),.75,'cceeff')
    segment(mix(elbow,fist,.78),fist,.72,'ffd1ac')

def ben(m,e,turn=0,nod=0,roll=0,bend=None,cap=True,**kw):
    opts=dict(turn=turn,nod=nod,roll=roll,**kw)
    if bend is not None:hello('k',m,e,-1,bend,**opts)
    else:person('k',m,e,**opts)
    if cap:carton(hood(m,turn,nod,roll))

def walk_in(f):
    if f<362:
        w=t(f,340,361)
        step=sin(.4*f)
        m=pose(6.26-1.87*w,-.15+2.94*w,-38+15*w,step)
        p=m@T(.52,.12,1.31)@X(-12)
        ben(m,'smile',turn=10,nod=18,step=step,hands={1:pt(p,.49,-.19,0)})
        handset(p@Y(180),mode='off')
        lens(f,(5.97-1.67*w,3.91,.14+2.87*w),6.42-2.52*w,7-40*w,10-7*w,2-3*w)
    else:
        k=t(f,439,450)
        m=pose(4.39-1.14*k,2.79+.56*k,-23-45*k,sin(.4*f)*k)
        ben(m,'happy',turn=-23*t(f,434,445),nod=-5,step=sin(.4*f)*k,hands={1:chest(m,1,f,427,439)},arms=(28+42*k,0))
        lens(f,(4.43-1.54*k,3.93,3.3),4.78+1.21*k,-28-20*k,8-6*k)

def approach(f):
    # A glance leads a full turn. The crossed floor is covered by three strides.
    walk=u(f,596,623)
    r=walk*walk*(3-2*walk)
    # Alternate support. The planted foot travels backwards relative to the hip
    # by exactly the distance covered along the aisle during each half stride.
    cycle=3*r
    stance=1 if int(cycle)%2==0 else -1
    swing=(.5-cycle%1)*sqrt(4.26**2+1.99**2)/3
    angle=degrees(asin(swing/2))*stance*pulse(f,593,599,620,625)
    yaw=-17-98*t(f,589,598)+50*t(f,619,627)
    rad=abs(radians(angle))
    height=1.112+2*cos(rad)+.5*sin(rad)
    return T(3.13-4.26*r,height,3.87-1.99*r)@Y(yaw),angle/32

def wrong(f):
    lean=pulse(f,504,527,542,552)
    arrive=t(f,450,469)
    prep=t(f,469,492)
    mx=-.81+1.02*lean
    a=pose(mx,1.69+.96*lean,51-58*prep+17*lean+38*t(f,584,607))
    step=sin(.45*f)*(1-arrive)
    m=pose(3.25-.12*arrive-.57*lean,3.35+.52*arrive,-68+7*arrive+44*t(f,518,537),step)
    if f>=584:m,step=approach(f)
    raise_it=prep-t(f,586,604)
    grab=pulse(f,510,525,536,550)
    selfie=pt(a,-1.69,-.36+1.55*raise_it,1.21+.27*raise_it)
    reach_in=mix(pt(a,1.49,-.8,.42),pt(m,-1.03,.67,-.27),grab)
    masked('a',a,9-25*raise_it+36*t(f,590,607),4-8*raise_it,-9*lean,hands={0:selfie,1:reach_in})
    handset(T(*selfie)@T(-.29,.38,.04)@Y(153)@Z(-9),mode='off',w=.81)
    ask=pulse(f,467,481,489,501)+pulse(f,516,526,533,546)
    glance=pulse(f,524,535,541,549)
    right=chest(m,1,f,458,469) if f<493 else chest(m,1,f,507,518)
    if 522<=f<593:
        p=m@T(1.32,-.97+1.36*glance-.56*t(f,583,592),1.27)
        right=mix(right,pt(p,.05,-.31,-.22),t(f,522,532))
        handset(p@Y(174),mode='off',w=.69)
    ben(m,'smile' if f<483 else 'wow' if f<517 else 'sad' if f<585 else 'wow',
        turn=-24+7*arrive+34*glance-38*pulse(f,584,591,597,604),
        nod=-4+19*glance+15*pulse(f,537,549,583,588),roll=4*sin(f*.24)-7*glance,
        bend=ask,hands={1:right},step=step)
    if f<500:
        v=t(f,450,499)
        lens(f,(1.19,4.09,2.43),10.01-1.07*v,-46+25*v,11-7*v,-2+4*v)
    elif f<551:
        v=t(f,500,550)
        lens(f,(1.41+.65*v,4.16,3.13),8.84-2.22*v,-27-10*v,4+9*v,2-4*v)
    else:
        person('j',pose(-6.06,1.88,54,sit=1),'smile',turn=24,sit=True)
        v=t(f,584,608)
        lens(f,(2.43-2.39*v,4.25-.48*v,3.24),6.93+2.41*v,-12+55*v,5+12*v,3-5*v)

def answer(f):
    k=t(f,551,562)
    j=pose(-6.06,1.88,-37+91*t(f,554,571),sit=1)
    person('j',j,'sad' if f<558 else 'wow' if f<568 else 'smile',turn=11+38*k-22*t(f,561,574),nod=14-24*k+4*knock(f,568,579),
           hands={1:chest(j,1,f,568,579)},sit=True,tear=.56*(1-k))
    v=t(f,551,583)
    lens(f,(-5.94+.37*v,2.62,2.26),4.53-.86*k,-23+59*v,14-9*v,3-4*v)

def pair(f):
    seat=t(f,699,718)
    join=pulse(f,781,795,799,809)
    close=t(f,805,828)
    # Approach the contact rather than backing away. The arm never changes length.
    j=T(-6.06+.112575*join+.81*close,1.55+.21*sin(pi*close),1.88)@Y(54-21*join-28*close)
    if f<626:return j,approach(f)[0]
    check=pulse(f,652,663,664,679)
    y=-65+145*check+8*seat+24*join+11*close+61*pulse(f,680,702,706,724)+55*pulse(f,798,806,807,818)
    b=T(-1.13-.112575*join-1.28*close,3.052-1.502*seat+.15*sin(pi*seat),1.88+.12*close)@Y(y)
    return j,b

def exchange(f):
    j,b=pair(f)
    turnaway=pulse(f,647,658,665,676)
    no=pulse(f,667,671,679,685)
    point=pulse(f,628,642,671,687)
    remove=t(f,682,698)
    sit=t(f,699,718)
    wait=pulse(f,714,729,798,807)
    first=pulse(f,616,627,649,661)
    lift=pulse(f,678,687,702,715)
    wipe=pulse(f,752,761,762,771)
    tilt=pulse(f,724,734,738,750)
    k=t(f,609,634)
    if 649<=f<681:
        masked('a',pose(3.53,-.75,-38),-17,9,-9,arms=(33,87))
    jturn=14+16*k-12*point-13*tilt-13*pulse(f,699,720,749,764)-8*t(f,782,801)
    jnod=6-23*k+15*sit+18*tilt+7*wipe+7*knock(f,772,782)
    cue=mix(pt(j,1.48,-.82,.56),pt(j,1.89,1.45,1.29),point)
    if f>758:cue=chest(j,1,f,772,782)
    drying=mix(pt(j,-1.48,-.78,.59),pt(j,-.58,1.32,.85),wipe)
    mood='sad' if f<619 or 635<=f<699 else 'wow' if f<748 else 'shut' if f<763 else 'smile' if f<795 else 'happy'
    kw=dict(turn=jturn,nod=jnod,roll=-4+5*sin(.096*f),sit=True,tear=.67*(1-t(f,753,763)))
    if f<784:person('j',j,mood,hands={0:drying,1:cue},**kw)
    else:hello('j',j,mood,1,t(f,784,795),hands={0:drying},**kw)
    turn=-21+15*wait+56*turnaway+25*sin(.59*(f-665))*no
    nod=17*(1-sit)-4*remove+8*lift+4*sin(.11*f)
    hat=hood(b,turn,nod,0)
    if f>=681:
        hat=T(*track(f,(681,pt(hat,0,0,0)),(695,[-1.13,5.51,1.88]),(702,[-.82,4.47,3.12]),(717,[.66,1.03,3.33])))@Y(-64+52*remove)@Z(-10*sin(pi*remove))
        carton(hat)
    if 681<=f<718:
        hands={i:mix(pt(b,1.47*s,-.77,.39),pt(hat,1.08*s,-.62,0),lift) for i,s in enumerate((-1,1))}
        ben(b,'smile',turn,nod,cap=False,hands=hands,sit=sit)
    else:
        stride=32*approach(f)[1] if f<626 else 18*sin(.43*f)*pulse(f,650,656,674,681)
        ben(b,'wow' if 647<=f<676 else 'happy' if f>=795 else 'smile',turn,nod,
            bend=first+wait,cap=f<681,sit=sit,leg=stride,arms=(0,13+26*wait))
    if f<649:
        v=t(f,609,646)
        lens(f,(-2.71-.96*v,3.53-.73*v,2.42-.54*v),10.56-2.35*v,49-74*v,17-11*v,-3+4*v)
    elif f<681:
        v=t(f,649,680)
        lens(f,(-1.33,3.36,1.06),12.52-1.31*v,-34+19*v,12-6*v,1-3*v)
    elif f<720:
        lens(f,(-2.79,3.73-1.36*sit,2.11),10.22-1.32*sit,-34+28*t(f,681,719),7+12*sit)
    elif f<756:
        v=t(f,720,755)
        lens(f,(-3.64,2.55+.12*v,2.1),8.27-.62*v,-13+20*v,12-8*v)
    else:
        v=t(f,756,804)
        lens(f,(-5.05+1.48*v,2.64-.31*v,1.86),4.29+3.07*t(f,768,792),28-34*v,10-5*v,-3+4*v)

def crown(f):
    j,b=pair(f)
    draw=t(f,805,831)
    bow=pulse(f,813,828,833,848)
    flop=t(f,847,859)-t(f,862,873)
    pat=pulse(f,851,863,871,880)
    lean=11*bow-13*flop
    j=j@T(0,-.94,0)@X(21*bow)@Z(-9*bow)@T(0,.94,0)
    end=hood(j,9,7*bow,lean)
    pos=track(f,(805,[.66,1.03,3.33]),(816,[-2.69,3.25,3.57]),(826,[-4.48,4.53,2.64]),(837,pt(end,0,0,0)))
    hat=T(*pos)@Y(-12+47*draw)@Z(lean)
    if f>=837:hat=end
    carton(hat,flop)
    support=pulse(f,809,818,838,846)
    person('j',j,'happy' if f<817 or f>=872 else 'smile' if f<849 else 'wink',turn=9,nod=7*bow,roll=lean,sit=True,
           hands={0:mix(pt(j,-1.46,-.88,.23),pt(hat,-1.08,-.46,0),support)},arms=(22,33+32*bow))
    hold=pulse(f,801,808,835,846)
    hands={i:mix(pt(b,1.48*s,-.91,.48),pt(hat,1.04,-.41,.47*s),hold) for i,s in enumerate((-1,1))}
    hands[0]=mix(hands[0],pt(earbase(hat,1,flop),0,.6,.09),pat)
    assist=pulse(f,810,823,832,845)+.93*pat
    child=b@T(0,1.39*assist,.18*assist)@Z(8*assist)
    ben(child,'laugh' if f>=867 else 'wow' if f>=848 else 'smile',-12,-8+7*sin(.27*f),cap=False,hands=hands,
        sit=1-.86*assist)
    if f<846:lens(f,(-2.72-1.11*draw,2.64+1.12*hold,2.27),9.29-2.67*draw,7-26*draw,13-9*draw)
    else:
        v=t(f,846,880)
        lens(f,(-3.88,3.44+.47*pat,2.32),6.19+.59*v,-14+21*v,6-4*v,3-4*v)


@lru_cache(72)
def clip(f):
    # Photograph the moving demonstration from the same rigs and joint pivots.
    booth(0)
    if f<966:
        m=pose(-2.35243,.2,33)
        friend=pose(2.35243,.2,-33)
        if f<390:
            masked('j',m,6,5*knock(f,373,384),hands={1:chest(m,1,f,373,384)})
        else:
            mark=len(engine.queue)
            hello('j',m,'happy',1,t(f,390,405),arms=(28,0))
            # Remove only hair and head after the articulated sleeve replaces one part.
            del engine.queue[mark+4:mark+6]
            bunny(hood(m,14,0,6*sin(.26*f)),f>404)
        hello('n',friend,'happy' if f>=405 else 'smile',-1,t(f,394,405),turn=-23)
    else:
        for i,code in [(-1,'lead_m'),(1,'lead_f')]:
            m=pose(i*2.11)
            person(code,m,'smile' if f<977 else 'happy',arms=(26,55),hands={1:chest(m,1,f,969,984)})
            carton(hood(m,0,0,7*i*sin(f*.29)),0,GOLD if i<0 else '68deed')
    camera((0,4.18,.2),10.07,0,2)
    im=Image.fromarray(render())
    w,h=im.size
    return im.crop((0,h//2-398,w,h//2+398)).resize((472,348),Image.Resampling.LANCZOS)

TAPS={891:('k',(37,646,337,742)),958:('k',(348,646,482,742))}
def tap_pose(f):
    when=min(TAPS,key=lambda k:abs(k-f))
    who,rect=TAPS[when]
    x0,y0,x1,y1=rect
    p=T(0,3.41,1.64)@Y(3*sin(f*.077))@X(-3)
    amount=pulse(f,when-7,when,when+1,when+7)
    loc=p@T(((x1-33)/500-.5)*1.62,(.5-(y0+y1)/1800)*1.62*1.8,.053)
    root=loc@T(1.58+.86*(1-amount),.49+.19*(1-amount),.49+.4*(1-amount))@Y(-90)
    a=root@X(-90)@T(0,-.58,0)
    return p,who,rect,root@T(-1.5,-.58,0),a

def phone_tap(f):
    p,who,rect,m,a=tap_pose(f)
    x,y,gap=pt(np.linalg.inv(p)@a,-.49,-1,-.49)
    return dict(bounds=[v/(500 if i%2==0 else 900) for i,v in enumerate(rect)],
                tip=list(map(float,[.5+x/1.62,.5-y/(1.62*1.8),(gap-.053)/1.62])))

def feed(f,still):
    im=Image.new('RGB',(500,900),'#fff9e9')
    d=ImageDraw.Draw(im)
    dark='#1b2742'
    red='#e62b47'
    def word(y,txt,n,c=dark,x=250):
        d.text((x,y),txt,font=font(n),anchor='mm',fill=c)
    d.rectangle((0,0,500,105),dark)
    word(51,'JAX',51,'white',102)
    word(52,'FAN FEST',25,'#ffcb70',367)
    if f>=LOAD:
        count,progress=screens(f)
        im.paste(headshots['Jax'].resize((138,138)),(181,132))
        word(312,'Jax',42)
        if progress is not None:
            d.ellipse((120,355,380,615),outline='#ecdfcf',width=20)
            d.arc((120,355,380,615),-90,-90+3.6*progress,fill=red,width=20)
            word(484,str(progress)+'%',62)
        else:
            word(422,f'{count:,}',69)
            word(505,'Subscribers',37)
            d.line([(53+11*i,735-4*i-.109*i*i+11*sin(i*.84)) for i in range(min(37,2+f-REVEAL))],fill='#079877',width=10)
        return im
    word(151,'BUNNY BUMP' if f<966 else 'YOUR BUMPS',42)
    im.paste(still,(14,199))
    d.rectangle((14,548,486,557),'#e4d6c5')
    d.rectangle((14,548,14+int(472*t(f,362,415)),557),red)
    if f>=966:
        word(633,'DAY 2' if f<977 else 'DAY 7',45,red)
        word(731,'#BunnyBump',44)
        return im
    word(596,('10' if f>=891 else '9')+' subscribers',42)
    for hit,x,txt,done in [(891,187,'Subscribe','Subscribed'),(958,415,'Share','Sent')]:
        d.rounded_rectangle(TAPS[hit][1],32,('#087b71' if f>=hit else red) if hit==891 else dark)
        word(694,done if f>=hit else txt,34 if hit==891 else 26,'white',x)
    im.paste(headshots['Ben'].resize((84,84)),(26,776))
    word(817,'Ben  /  You',29,dark,227)
    return im

def device(f,still):
    if 881<=f<902 or 951<=f<966:
        p,who,rect,m,a=tap_pose(f)
        person(who,m,'smile',arm_pose={1:a})
    else:p=T(0,3.41,1.64)@Y(3*sin(f*.077))@X(-3)
    phone(p,'ep09v3',feed(f,still))
    lens(f,(0,3.41,1.69),1.97+.075*cos(.094*f),0,3)

def hug(f):
    # The phone drops first, Jax leans in and Ben closes the far arm in reply.
    k=t(f,913,931)
    reply=t(f,920,940)
    breathe=sin(pi*reply)+.37*sin(.45*(f-940))*t(f,939,944)
    b=pose(-2.41-.4*reply,2.08,-60-21*reply,sit=1)@Z(7*reply)
    j=pose(-5.25+.68*k,1.84,26+52*k,sit=1)@Z(-8*k)
    jturn=14-50*k
    person('j',j,'wow' if f<912 else 'happy',turn=jturn,nod=11-12*k,roll=10*k,sit=True,
           hands={1:mix(pt(j,1.5,-.7,.33),pt(b,-1.3,.47,-.42),k),0:mix(pt(j,-1.5,-.62,.64),pt(b,1.36,.29,-.17),k)})
    carton(hood(j,jturn,11-12*k,10*k))
    drop=t(f,911,925)
    p=T(-3.99+2.52*drop,2.28-1.35*drop,3.47-.79*drop)@Z(-6+28*drop)
    ben(b,'happy',13+33*reply,6-9*k+5*breathe,-7*reply+5*breathe,cap=False,sit=True,
        hands={1:mix(pt(p,.34,-.18,-.27),pt(j,-1.31,.43,-.36),reply),0:mix(pt(b,-1.48,-.64,.64),pt(j,1.29,.43,-.41),reply)})
    if f<926:handset(p,10,'Jax','live_result',1.03)
    v=t(f,902,950)
    lens(f,(-3.85,2.84+.14*breathe,2.39),6.53-1.37*v,18-23*v,12-8*v,3-5*v)

def wave(f):
    # Two ears up. Ben invents it and the answering rows lag behind him.
    q=t(f,1074,1104)
    if f<1112:
        a=pose(1.42,.23)
        lift=t(f,1086,1096)
        drop=t(f,1096,1111)
        h=T(1.42+1.12*drop,4.829+1.71*lift-4.1*drop,.23+1.61*drop)@Z(18*drop)
        mark=len(engine.queue)
        person('a',a,'wow' if f<1101 else 'sad',turn=-23+44*drop,nod=23*drop,
               hands={i:mix(pt(arm(a,i,62,43),0,-1,0),pt(h,s*1.07,-.36,.09),t(f,1078,1088)) for i,s in enumerate((-1,1))})
        if f<1091:del engine.queue[mark+5:]
        bunny(h)
        for i,code in enumerate(['lead_m','lead_f','n']):
            k=t(f,1060+8*i,1099+6*i)
            m=pose(7.41-15.44*k,3.88+i*.49,-79,sin(.48*f+i))
            person(code,m,'happy',step=sin(.48*f+i),turn=23)
            carton(hood(m,23),0,[GOLD,'55bcaf','dc3894'][i])
        lens(f,(1.98-1.87*q,3.87-.56*q,2.19),11.69-2.32*q,24-45*q,16-12*q)
        return
    zoom=t(f,1126,1163)
    for i,(code,x,z,start) in enumerate([('k',-1.47,2.28,1115),('j',-5.23,2.32,1131),
                                          ('lead_m',-7.54,-.37,1141),('lead_f',-3.41,-.98,1145),('n',.59,-.64,1150)]):
        k=t(f,start,start+10)
        nod=6*sin(.29*(f-start))*k
        turn=(23 if code=='j' else -20 if code=='k' else 0)*(1-k)
        m=pose(x,z,(40 if i==1 else -48 if i==0 else 16*(3-i))*(1-.79*k),k*sin(.28*(f-start)))
        person(code,m,'wow' if f<start and i else 'happy',turn=turn,roll=nod,
               arms=(27+141*k,25+143*k),out=(13-9*k,13-9*k),leg=9*k*sin(f*.42))
        if code!='k':carton(hood(m,turn,0,nod),0,[PINK,PINK,GOLD,'55bcaf','dc3894'][i])
    a=pose(4.16,.36,-9)
    h=T(4.21,2.65,1.78)@Z(-28)@Y(-15)
    person('a',a,'sad',turn=18-47*t(f,1146,1164),nod=12-17*t(f,1146,1164),
           hands={i:pt(h,s*1.12,-.25,0) for i,s in enumerate((-1,1))})
    bunny(h)
    lens(f,(-3.32+1.94*zoom,3.95,1.66),8.97+8.37*zoom,9-18*zoom,3+15*zoom)

def frame(f):
    still=clip(f) if 362<=f<420 or 966<=f<990 else clip(408) if 881<=f<902 or 951<=f<966 else None
    _cast.clear()
    _lengths.clear()
    booth(f)
    if f<53:opening(f)
    elif f<240:theft(f)
    elif f<300:boast(f)
    elif f<340:withdraw(f)
    elif f<362 or 420<=f<450:walk_in(f)
    elif f<420 or 881<=f<902 or 951<=f<1069:device(f,still)
    elif f<551 or 584<=f<609:wrong(f)
    elif f<584:answer(f)
    elif f<805:exchange(f)
    elif f<881:crown(f)
    elif f<951:hug(f)
    else:wave(f)
    return render()
