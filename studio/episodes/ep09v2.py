"""I Came to See You. Fan fair, left waiting bay and right entrance."""
from functools import lru_cache
from math import exp
import engine
from engine import camera,render
from art import phone as handset,headshots
from library.actions import raise_phone
from library.jax20 import actor
from library.jax20.AI1.common.stagecraft import (
    T,X,Y,Z,S,pt,person,t,u,mix,track,arm,reach,link,box,cyl,ball,texs,
    phone,label,INK,GOLD,MILK,Image,ImageDraw,font,np,sin,cos,pi)
from episodes.ep09v2_clock import CUTS,CLICK,LOAD,REVEAL,END,screens

SEA='20647b'
PINK='f65060'
SKY='2597ee'
PAPER='da965c'
def pulse(f,a,b,c,d):
    return t(f,a,b)-t(f,c,d)

def pose(x,z=0,yaw=0,step=0,sit=0):
    return T(x,3.052+.126*abs(step)-1.498*sit,z)@Y(yaw)

def lens(f,at,w,yaw=0,elev=5,roll=0):
    camera(at,w*(1+.009*sin(f*.057)),yaw,elev,roll,.63)

def booth(f):
    box(T(0,-.16,0),60,.32,55,'ffdaa0')
    for i in range(-5,6):
        box(T(i*2.5,.009,-.4),2.48,.01,19,'ffd693' if i%2 else 'ffdda3')
    box(T(0,7,-8),60,28,.4,'ffdfae')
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
    if f<340:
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

def bunny(h,blink=False,sway=0):
    ball(h,2.68,2.32,2.22,SKY)
    for s in (-1,1):
        ear=h@T(s*.48,.73,0)@Z(-s*(11+s*sway))
        ball(ear@T(0,.84,0),.69,2.03,.64,SKY)
        ball(ear@T(0,.92,.214),.38,1.5,.26,'ff8d9e')
        e=h@T(.48*s,.145,1.014)@Y(18*s)
        ball(e,.227,.058 if blink else .38,.13,INK)
        if not blink:ball(e@T(-.037,.077,.06),.067,.085,.033,MILK)
        ball(h@T(.76*s,-.19,.88)@Y(32*s),.39,.167,.1,'ff8897')
        ball(h@T(.235*s,-.305,1.012),.65,.51,.37,MILK)
    ball(h@T(0,-.157,1.219),.28,.183,.135,INK)
    box(h@T(0,-.571,1.02),.24,.22,.083,'fffbef')
    # Golden tag on one ear distinguishes the original.
    box(h@T(.78,1.6,.37)@Z(30),.34,.34,.079,GOLD)

def earbase(h,side,fold=0):
    return h@T(side*.59,1.02,0)@Z(-side*(9+(73*fold if side==1 else 4)))

def carton(h,fold=0,trim='ee656d'):
    # Cardboard with an open face, taped corners and a hinged right ear.
    for side in [-1,1]:
        box(h@T(side*1.026,0,0),.19,1.94,1.94,PAPER)
        box(h@T(side*1.026,0,1.01),.19,1.84,.09,'ffc688')
        ear=earbase(h,side,fold)
        box(ear@T(0,.625,0),.53,1.41,.22,'c78653')
        box(ear@T(0,.64,.122),.321,1.04,.037,trim)
        box(ear@T(0,.08,.154)@Z(side*8),.59,.2,.025,'ffe2a2')
        box(h@T(.89*side,.86,1.1)@Z(-37*side),.58,.15,.065,'ffe6aa')
    box(h@T(0,.976,0),2.24,.27,2.06,'e3a366')
    box(h@T(0,-.888,.0),2.24,.16,2.06,'dc9859')
    box(h@T(0,0,-.91),2.11,1.84,.13,PAPER)
    box(h@T(0,.942,1.06)@Z(45),.247,.247,.04,trim)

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
    j=T(-1.25-1.74*slide,3.082+.188*r-1.496*k*k+bounce,.53*slide)@Y(17*slide)@Z(25*r)@X(-19*r-3*slide)
    b=pose(3.76-.73*t(f,0,8)+.99*t(f,11,36),.1-1.86*t(f,9,46),-14-18*t(f,5,18))
    push=reach(b,0,mix(pt(j,2,.58,0),pt(arm(b,0,32),0,-1,0),t(f,4,17)))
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

def opening(f):
    j,b,push=fall(f)
    r=sin(pi*u(f,0,24))
    catch=t(f,12,21)-t(f,33,49)
    brace=reach(j,0,mix(pt(arm(j,0,39+49*r,18+19*r),0,-1,0),[-4.51,.17,.87],catch))
    start=len(engine.queue)
    person('j',j,'shut' if f<6 or 21<=f<26 else 'panic' if f<21 else 'sad',
           turn=9+20*t(f,25,47),nod=-8*r+8*t(f,31,51),roll=6*r,tear=.46*t(f,39,52),
           arm_pose={0:brace,1:arm(j,1,23+102*r-18*sin(pi*u(f,23,32)),8+19*r)})
    for i,q in zip([1,3],legs(j,f)):replace_part(start+i,q)
    if f<5:del engine.queue[start+5:]
    person('b',b,'cool' if f<15 else 'laugh',turn=-22,nod=15+5*sin(.32*f),arm_pose={0:push},arms=(10,27))
    bunny(flying(f),False,6*r)
    k=t(f,1,32)
    lens(f,(.63-2.36*k,3.32-1.14*k,.7),10.39-2.6*k,4+20*k,6+6*k,2.8*sin(.91*f)*exp(-f*.155))

def theft(f):
    j=pose(-2.99,.53,17,sit=1)
    walk=t(f,53,87)
    squat=pulse(f,76,94,98,117)
    enter=t(f,96,130)
    retreat=t(f,162,182)
    a=T(6.5-3.38*walk-1.35*enter+.27*retreat,3.06-1.49*squat+.11*sin(f*.42)*(1-walk),.39)@Y(-23+18*retreat)@X(16*squat)
    offer=t(f,121,148)
    on=t(f,178,194)
    point=track(f,(96,[2.4,1.229,1.81]),(117,[1.25,3.04,1.77]),(130,[.64,3.11,1.8]),
                (151,[-.51,2.86,1.81]),(161,[-.51,2.86,1.81]),(172,[1.71,4.43,1.86]),(180,[2.04,6.63,.54]),(194,[2.04,4.837,.39]))
    hat=flying(f) if f<=96 else T(*point)@Y(-15+10*retreat)@Z(8*sin(.2*f)*(1-on))
    if f>=194:hat=hood(a,-5,0,6*sin(.36*f))
    b=pose(3.82+.13*sin(.09*f)-2.69*t(f,51,75),-1.64,-29)
    if f<120:
        sign=t(f,59,73)-t(f,80,94)
        person('b',b,'laugh',turn=-16+69*sign,nod=18-16*sign,arms=(37,19+113*sign))
    elif f>=200:
        down=t(f,200,218)
        b=T(5.95-1.18*down,3.07-1.51*down,.6)@Z(24*sin(pi*down))@X(-15*sin(pi*down))
        person('b',b,'laugh',turn=-30,nod=5*sin(.37*f),sit=down,arms=(38+96*sin(pi*down),73+53*sin(pi*down)))
    grasp=t(f,79,96)*(1-t(f,190,208))
    targets={i:mix(pt(a,1.5*s,-.83,.68),pt(hat,s*1.16,-.22,.12),grasp) for i,s in enumerate((-1,1))}
    pos=len(engine.queue)
    person('a',a,'smile' if f<158 else 'laugh',turn=-21+11*retreat,nod=11-22*retreat,
           hands=targets,leg=26*sin(.38*f)*(1-walk),sit=squat)
    if f>=189:del engine.queue[pos+5:]
    level=t(f,84,116)-t(f,211,237)
    tryit=pulse(f,128,150,161,173)
    aim=mix(pt(arm(j,1,24+49*level),0,-1,0),pt(hat,-1.16,-.28,.08),tryit)
    person('j',j,'sad' if f<121 or f>=190 else 'wow' if f<142 or f>=162 else 'smile',turn=33,
           nod=9-17*level-14*pulse(f,164,177,182,205)+8*t(f,214,239),sit=True,
           tear=.88*t(f,198,235),arm_pose={1:reach(j,1,aim)},arms=(18+57*level,12))
    bunny(hat,f in (98,99),sin(.27*f)*4)
    if f<86:lens(f,(.64,2.4,1),10.81-.97*walk,2,9)
    elif f<120:lens(f,(.28,2.96,1.01),9.46-.87*enter,4,9)
    elif f<162:lens(f,(-.65,3.35,1.31),7.79-.98*offer,1,7)
    elif f<200:lens(f,(-.07,3.7,.69),8.44,0,6)
    else:lens(f,(1.98,3.21,.52),14.88-1.03*t(f,207,239),4,8)

def boast(f):
    who,n,start=('b',100000,240) if f<260 else ('a',10000,260) if f<280 else ('j',9,280)
    lift=t(f,start,start+10)
    m=pose(0,1)
    raise_phone(who,m,f/30,n,.57+.43*lift,'sad' if who=='j' else 'laugh',mode='stats')
    if who=='a':
        # Lift the mask while exposing the cap and face in Mimi's boast.
        bunny(T(.94,6.29,1.16)@Z(-24)@Y(-11))
    lens(f,(0,4.17-.79*lift,2.37),3.37-1.45*lift,0,6)

def withdraw(f):
    k=t(f,320,339)
    m=T(-4.25-1.81*k,1.55+.47*sin(pi*k),.61+1.27*k)@Y(-16+20*k)
    aim=pt(T(-5.96,.16,2.23)@X(89*t(f,307,321)),.84,1.21,0)
    hand=mix(pt(m,-1.4,-.69,.62),aim,pulse(f,300,307,318,328))
    person('j',m,'sad' if f<315 else 'cry',turn=-14+23*k,nod=13-6*k,hands={0:hand},
           arms=(13,11+48*sin(pi*k)),sit=1,tear=.91*t(f,305,323))
    lens(f,(-5.11-.88*k,2.22,1.28),5.79-1.67*k,-8,10)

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
    anchor=pt(m,1.45*s,.53,.01)
    joint=pt(m,s*(1.46+.84*amount),-.23-.15*amount,.24+.16*amount)
    fist=pt(m,s*(1.47-.59*amount),-.77+1.47*amount,.68+.47*amount)
    return anchor,joint,fist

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
    elbow_hello(code,m,s,bend)
    return h

def elbow_hello(code,m,s,bend):
    shoulder,elbow,fist=elbow_points(m,s,bend)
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
        step=sin(.35*f)
        m=pose(4, -1+2.46*t(f,340,361),-7,step)
        p=m@T(.25,-.13,1.54)
        ben(m,'smile',turn=6,nod=11,step=step,hands={1:pt(p,.5,-.19,0)})
        handset(p@Y(180),mode='off')
        lens(f,(4,3.89,.68),5.69-1.39*t(f,340,361),-9)
    else:
        k=t(f,439,450)
        m=pose(4.54-1.11*k,1.47,-8-42*k,sin(.4*f)*k)
        ben(m,'happy',turn=-13,nod=-5,step=sin(.4*f)*k,hands={1:chest(m,1,f,427,439)},arms=(28+42*k,0))
        lens(f,(4.43-1.11*k,3.93,1.5),4.72+.55*k)

def wrong(f):
    depart=t(f,591,616)
    lean=pulse(f,508,529,537,552)
    arrival=t(f,450,459)
    mx=-1.37+.98*lean
    x=3.86-.39*arrival-.65*lean-5.19*depart
    a=pose(mx,.73,17-12*lean)
    step=(1-arrival+depart)*sin(.48*f)
    m=pose(x,1.18+2.37*depart,-7-49*depart,step)
    raise_it=t(f,472,493)-t(f,586,604)
    grab=pulse(f,510,525,536,550)
    selfie=pt(a,-1.66,.02+1.66*raise_it,.61+1.06*raise_it)
    reach_in=mix(pt(a,1.49,-.8,.42),pt(m,-1.03,.67,-.27),grab)
    masked('a',a,-22*raise_it+11,4-8*raise_it,-9*lean,hands={0:selfie,1:reach_in})
    handset(T(*selfie)@T(-.29,.38,.04)@Y(153)@Z(-9),mode='off',w=.81)
    ask=pulse(f,467,481,489,501)+pulse(f,516,526,533,546)
    glance=pulse(f,524,535,541,549)
    right=chest(m,1,f,458,469) if f<493 else chest(m,1,f,507,518)
    if 522<=f<593:
        p=m@T(1.32,-1.51+1.68*glance-.56*t(f,583,592),1.27)
        right=mix(right,pt(p,.05,-.31,-.22),t(f,522,532))
        handset(p@Y(174),mode='off',w=.69)
    ben(m,'smile' if f<483 else 'wow' if f<517 else 'sad' if f<585 else 'wow',
        turn=-23+42*glance-16*t(f,584,591),nod=-4+19*glance+11*pulse(f,537,549,583,588),
        roll=4*sin(f*.24)-7*glance,bend=ask,hands={1:right},step=step)
    lens(f,(1.16-1.8*depart,3.94,1.23),10.42-.76*arrival+1.4*depart,1,6)

def answer(f):
    j=pose(-6.06,1.88,6,sit=1)
    k=t(f,551,562)
    person('j',j,'sad' if f<558 else 'wow' if f<568 else 'smile',turn=8+27*k,nod=14-24*k+4*knock(f,568,579),
           hands={1:chest(j,1,f,568,579)},sit=True,tear=.56*(1-k))
    lens(f,(-5.94,2.54,2.26),4.18-.51*k,9,4)

def pair(f):
    seat=t(f,699,716)
    join=pulse(f,780,795,800,810)
    close=t(f,803,828)
    j=T(-6.06-.10*join+1.47*close,1.55,1.88)@Y(6*(1-join)+8*close)
    walk=t(f,606,623)
    b=T(.11-1.06*walk+.13*join-.1*close,3.052-1.50*seat+.087*sin(.44*f)*(1-walk),2.24-.36*walk)@Y(-8*(1-join)-12*close)
    return j,b

def exchange(f):
    j,b=pair(f)
    turnaway=pulse(f,648,658,665,674)
    no=pulse(f,664,668,678,683)
    point=pulse(f,628,642,671,687)
    remove=t(f,682,698)
    sit=t(f,699,716)
    wait=pulse(f,714,729,798,807)
    first=pulse(f,610,627,649,669)
    lift=pulse(f,678,687,702,715)
    wipe=pulse(f,752,761,762,771)
    tilt=pulse(f,724,734,738,750)
    k=t(f,609,634)
    if 649<=f<681:
        masked('a',pose(3.53,-.75,-18),-12,9,-9,arms=(33,87))
    jturn=12+16*k+11*point-13*tilt-14*t(f,782,801)
    jnod=6-19*k+12*sit+14*tilt+7*wipe+7*knock(f,772,782)
    cue=mix(pt(j,1.48,-.82,.56),pt(j,2.91,2.08,-.24),point)
    if f>758:cue=chest(j,1,f,772,782)
    drying=mix(pt(j,-1.48,-.78,.59),pt(j,-.58,1.32,.85),wipe)
    mood='sad' if f<619 or 635<=f<699 else 'wow' if f<748 else 'shut' if f<763 else 'smile' if f<795 else 'happy'
    kw=dict(turn=jturn,nod=jnod,roll=-4+5*sin(.096*f),sit=True,tear=.67*(1-t(f,753,763)))
    if f<784:person('j',j,mood,hands={0:drying,1:cue},**kw)
    else:hello('j',j,mood,1,t(f,784,795),hands={0:drying},**kw)
    turn=-26+84*turnaway+25*sin(.59*(f-665))*no
    nod=18*(1-sit)-4*remove+8*lift+5*sin(.11*f)
    hat=hood(b,turn,nod,0)
    if f>=681:
        hat=T(*track(f,(681,pt(hat,0,0,0)),(695,[-.93,6.87,2.11]),(702,[.19,5.12,3.81]),(717,[.69,1.01,3.65])))@Y(-28+25*remove)@Z(-10*sin(pi*remove))
        carton(hat)
    if 681<=f<718:
        hands={i:mix(pt(b,1.47*s,-.77,.39),pt(hat,1.08*s,-.23,0),lift) for i,s in enumerate((-1,1))}
        ben(b,'smile',turn,nod,cap=False,hands=hands,sit=sit)
    else:
        ben(b,'wow' if 647<=f<676 else 'happy' if f>=795 else 'smile',turn,nod,
            bend=first+wait,cap=f<681,sit=sit,leg=29*sin(.43*f)*(1-t(f,605,621)),arms=(0,13+26*wait))
    if f<649:lens(f,(-3.25,3.12,1.87),9.45-.6*k,-3,8)
    elif f<681:lens(f,(-1.42,3.16,1.7),13.49,3,6)
    elif f<720:lens(f,(-3.18,3.7-1.13*sit,2),9.68-1.18*sit,0,8)
    else:lens(f,(-3.52,2.52,2.19),8.09-.64*t(f,721,753)-.22*t(f,785,797),0,10)

def crown(f):
    j,b=pair(f)
    draw=t(f,805,831)
    bow=pulse(f,813,828,833,848)
    flop=t(f,847,859)-t(f,862,873)
    pat=pulse(f,851,863,871,880)
    lean=11*bow-13*flop
    j=j@T(0,-.94,0)@X(21*bow)@Z(-9*bow)@T(0,.94,0)
    end=hood(j,9,7*bow,lean)
    pos=track(f,(805,[.69,1.01,3.65]),(816,[-2.44,3.54,3.67]),(826,[-4.05,4.83,2.58]),(837,pt(end,0,0,0)))
    hat=T(*pos)@Y(9+14*draw)@Z(lean)
    if f>=837:hat=end
    carton(hat,flop)
    person('j',j,'happy' if f<817 or f>=872 else 'smile' if f<849 else 'wink',turn=9,nod=7*bow,roll=lean,sit=True,
           arms=(22,33+32*bow))
    hold=pulse(f,801,808,835,846)
    hands={i:mix(pt(b,1.48*s,-.91,.48),pt(hat,s*1.07,-.25,0),hold) for i,s in enumerate((-1,1))}
    hands[0]=mix(hands[0],pt(earbase(hat,1,flop),0,.6,.09),pat)
    assist=pulse(f,810,823,832,845)+.93*pat
    child=b@T(-.90*assist,1.35*assist,0)@Z(11*assist)
    ben(child,'laugh' if f>=867 else 'wow' if f>=848 else 'smile',-19,-10+7*sin(.27*f),cap=False,hands=hands,
        sit=1-.71*assist)
    lens(f,(-3.26,2.75+.79*hold,2.27),8.26-2.15*draw,1,6)

@lru_cache(72)
def clip(f):
    # Photograph the moving demonstration from the same rigs and joint pivots.
    booth(0)
    if f<963:
        m=pose(-2.67)
        friend=pose(2.67)
        if f<390:
            masked('j',m,6,5*knock(f,373,384),hands={1:chest(m,1,f,373,384)})
        else:
            mark=len(engine.queue)
            hello('j',m,'happy',1,t(f,390,405),arms=(28,0))
            # Remove only hair and head after the articulated sleeve replaces one part.
            del engine.queue[mark+4:mark+6]
            bunny(hood(m,6,0,6*sin(.26*f)),f>404)
        hello('n',friend,'happy' if f>=405 else 'smile',-1,t(f,394,405),turn=-17)
    else:
        for i,code in [(-1,'lead_m'),(1,'lead_f')]:
            m=pose(i*2.11)
            person(code,m,'smile' if f<977 else 'happy',arms=(26,55),hands={1:chest(m,1,f,969,984)})
            carton(hood(m,0,0,7*i*sin(f*.29)),0,GOLD if i<0 else '68deed')
    camera((0,4.18,.2),10.07,0,2)
    im=Image.fromarray(render())
    w,h=im.size
    return im.crop((0,h//2-398,w,h//2+398)).resize((472,348),Image.Resampling.LANCZOS)

TAPS={891:('k',(37,646,337,742)),952:('k',(348,646,482,742))}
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
    word(151,'BUNNY BUMP' if f<963 else 'YOUR BUMPS',42)
    im.paste(still,(14,199))
    d.rectangle((14,548,486,557),'#e4d6c5')
    d.rectangle((14,548,14+int(472*t(f,362,415)),557),red)
    if f>=963:
        word(633,'DAY 2' if f<977 else 'DAY 7',45,red)
        word(731,'#BunnyBump',44)
        return im
    word(596,('10' if f>=891 else '9')+' subscribers',42)
    for hit,x,txt,done in [(891,187,'Subscribe','Subscribed'),(952,415,'Share','Sent')]:
        d.rounded_rectangle(TAPS[hit][1],32,('#087b71' if f>=hit else red) if hit==891 else dark)
        word(694,done if f>=hit else txt,34 if hit==891 else 26,'white',x)
    im.paste(headshots['Ben'].resize((84,84)),(26,776))
    word(817,'Ben  /  You',29,dark,227)
    return im

def device(f,still):
    if 881<=f<909 or 945<=f<963:
        p,who,rect,m,a=tap_pose(f)
        person(who,m,'smile',arm_pose={1:a})
    else:p=T(0,3.41,1.64)@Y(3*sin(f*.077))@X(-3)
    phone(p,'ep09v2',feed(f,still))
    lens(f,(0,3.41,1.69),1.97+.075*cos(.094*f),0,3)

def hug(f):
    k=t(f,919,937)
    b=pose(-1.02-.54*k,2,-11-14*k,sit=1)
    j=pose(-4.65+.82*k,1.85,13+11*k,sit=1)@Z(-11*k)
    jturn=13-11*k
    person('j',j,'wow' if f<918 else 'happy',turn=jturn,nod=11-14*k,roll=10*k,sit=True,
           hands={1:mix(pt(j,1.5,-.7,.33),pt(b,.44,.53,-.7),k),0:mix(pt(j,-1.5,-.62,.64),pt(j,-.36,.12,1.43),k)})
    carton(hood(j,jturn,11-14*k,10*k))
    p=T(-2.83+3.87*k,2.29-.59*k,3.78-.88*k)@Z(-6+28*k)
    ben(b,'happy',-15,6-9*k,-7*k,cap=False,sit=True,
        hands={1:pt(p,.34,-.18,-.27),0:mix(pt(b,-1.48,-.64,.64),pt(j,-.28,.28,1.14),k)})
    handset(p,10,'Jax','live_result',1.03)
    lens(f,(-2.76,2.92,2.2),6.73-.64*k,0,6)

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
            m=pose(7.41-15.44*k,3.88+i*.49,-62,sin(.48*f+i))
            person(code,m,'happy',step=sin(.48*f+i),turn=17)
            carton(hood(m,17),0,[GOLD,'55bcaf','dc3894'][i])
        lens(f,(.48,3.62,1.32),10.1-.97*q,-6,7)
        return
    zoom=t(f,1126,1163)
    for i,(code,x,z,start) in enumerate([('k',-1.47,2.28,1115),('j',-5.23,2.32,1131),
                                          ('lead_m',-7.54,-.37,1141),('lead_f',-3.41,-.98,1145),('n',.59,-.64,1150)]):
        k=t(f,start,start+10)
        nod=6*sin(.29*(f-start))*k
        turn=(23 if code=='j' else -20 if code=='k' else 0)*(1-k)
        m=pose(x,z,0,k*sin(.28*(f-start)))
        person(code,m,'wow' if f<start and i else 'happy',turn=turn,roll=nod,
               arms=(27+141*k,25+143*k),out=(13-9*k,13-9*k),leg=9*k*sin(f*.42))
        if code!='k':carton(hood(m,turn,0,nod),0,[PINK,PINK,GOLD,'55bcaf','dc3894'][i])
    a=pose(4.16,.36,-9)
    h=T(4.21,2.65,1.78)@Z(-28)@Y(-15)
    person('a',a,'sad',turn=18-47*t(f,1146,1164),nod=12-17*t(f,1146,1164),
           hands={i:pt(h,s*1.12,-.25,0) for i,s in enumerate((-1,1))})
    bunny(h)
    lens(f,(-3.32+1.94*zoom,3.95,1.66),8.79+7.88*zoom,0,8+3*zoom)

def frame(f):
    still=clip(f) if 362<=f<420 or 963<=f<990 else clip(408) if 881<=f<909 or 945<=f<963 else None
    booth(f)
    if f<53:opening(f)
    elif f<240:theft(f)
    elif f<300:boast(f)
    elif f<340:withdraw(f)
    elif f<362 or 420<=f<450:walk_in(f)
    elif f<420 or 881<=f<909 or 945<=f<1069:device(f,still)
    elif f<551 or 584<=f<609:wrong(f)
    elif f<584:answer(f)
    elif f<805:exchange(f)
    elif f<881:crown(f)
    elif f<945:hug(f)
    else:wave(f)
    return render()
