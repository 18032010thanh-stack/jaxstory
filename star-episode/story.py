"""Jax reshoot blocked against the source 30 fps party clip."""
from dataclasses import dataclass
from functools import lru_cache
from math import atan2,cos,pi,sin
import json
import random
from pathlib import Path

import numpy as np

import core as C
from core import I,T,X,Y,Z,V,box,orb,cyl,stick,screen,smooth,sat,mix,character,scale,point

ROOT=Path(__file__).parent
ASSETS=ROOT/'assets'
FPS=30
CUTS=(0,64,94,113,143,158,207,244,274,318,360,405,434,461,546,602,637,678,734,750,794)
TOTAL=CUTS[-1]

@lru_cache(None)
def source_rig(who):
    data=json.loads((ASSETS/'avatars_classic'/who/'avatar.json').read_text())
    return {**data['parts'],**{'acc'+str(i):a for i,a in enumerate(data['accessories'])}}

C.rig=source_rig
C.objects.setdefault('cone',[])

@dataclass
class Shot:
    scene:str
    eye:tuple
    focus:tuple
    fov:float
    light:str
    objects:list
    screens:list

def finish(scene,eye,focus,fov,light='day'):
    objects=[]
    for k,group in C.objects.items():
        objects += [(k,(c,fx,r),m,s,None) for m,s,c,r,fx in group]
        group.clear()
    objects += C.cmds
    screens=C.screen_log.copy()
    C.cmds.clear()
    C.screen_log.clear()
    return Shot(scene,tuple(eye),tuple(focus),fov,light,objects,screens)

def B(x,y,z,w,h,d,c,fx=0):
    box(I,(x,y,z),(w,h,d),c,0,fx)

def mobile(m, label, w=1.13):
    h=w*1.98
    box(m,(0,0,0),(w+.105,h+.115,.14),'182029',.05)
    screen(m@T(0,0,.074),w,h,label)
    box(m,(.24,.55,-.08),(.21,.23,.048),'405066')
    for sign in (-1,1):
        orb(m,(.22,.55+sign*.055,-.11),(.069,.069,.029),'131c24')

def board(label,lift=0,show_gold=True):
    box(I,(0,5.0+lift,-4.30),(5.96,3.26,.18),'20242c')
    screen(T(0,5.0+lift,-4.20),5.78,3.10,label)
    B(0,2.46,-4.40,.25,2.29,.25,'30343b')
    if show_gold:
        screen(T(0,7.94+lift*.63,-4.55),4.74,2.22,'gold')
    B(0,.83,-4.55,5.98,1.62,.69,'155673')
    B(0,1.68,-4.48,6.08,.12,.90,'253847')
    B(0,.15,-4.36,4.54,.20,.85,'30343b')

@lru_cache(None)
def details():
    rng=random.Random(662)
    pairs=[]
    colors=('f6ad47','63b7e9','df729a','9364d7','e96e54','eecc65')
    for i in range(25):
        x=rng.uniform(.9,4.7)*(1 if i%2 else -1)
        z=rng.uniform(-4.62,2.25)
        h=rng.uniform(.49,.87)
        pairs.append((x,z,h,colors[i%len(colors)],rng.uniform(0,6.28)))
    paper=[]
    for i in range(78):
        paper.append((rng.uniform(-5.0,5.0),rng.uniform(-4.76,2.8),rng.uniform(0,6.28),colors[i%len(colors)]))
    return pairs,paper

def room(f,t,backwards=False,exterior=False):
    # Party inserts built around the board axis and the actual doorway axis.
    B(0,-.17,-.25,16,.32,10.72 if exterior else 18,'aa7a51',3)
    B(0,.018,-1.12,9.38,.035,7.86,'f2eada')
    if not backwards:
        B(0,5.27,-5.02,13.1,10.54,.32,'eadfcb')
        B(0,.21,-4.84,13.03,.29,.12,'b9a38a')
    for k in (-1,1):
        B(k*6.48,5.31,-.5,.23,10.62,9.6,'f1e8d5')
        B(k*6.33,.20,-.52,.14,.22,9.61,'b8a186')
    B(0,10.77,-.28,13.7,.34,11.65,'f6efe2')
    # Leave the camera side clear during room coverage.
    if backwards or exterior:
        for s in (-1,1):
            B(s*4.85,3.94,5.03,6,7.86,.34,'eee1ca')
        B(0,6.71,5.02,3.68,2.41,.34,'ebdcc1')
        for x in (-1.93,1.93):
            B(x,2.74,5.04,.15,5.5,.32,'fff0dc')
        B(0,5.48,5.02,4.06,.16,.33,'fff0dc')
        door=T(1.83,2.53,5.23)@Y(1.36)
        box(door,(-1.58,0,0),(3.14,4.97,.16),'e25040',.045)
        orb(door,(-2.76,-.16,.14),.21,'dba54f')
        B(0,.051,5.03,4.35,.085,1.33,'d8c6a9')
    pairs,paper=details()
    if not exterior:
        for x,z,h,c,phase in pairs:
            wig=.033*sin(4*t+phase)
            q=T(x+wig,h*.46,z)@Z(.28*cos(phase))
            orb(q,(0,0,0),(h*.97,h*1.10,h*.97),c)
            orb(q,(0,-h*.56,0),h*.15,c)
        for x,z,a,c in paper:
            box(T(x,.056,z)@Y(a),(0,0,0),(.13,.013,.20),c)
    if exterior:
        for y in (1.01,1.54,2.07,2.60,3.13,3.66,4.19,4.72,5.25,5.78,6.31,6.84,7.37):
            B(-4.81,y,5.23,5.96,.064,.055,'e1c9a7')
            B(4.81,y,5.23,5.96,.064,.055,'e1c9a7')
        B(0,5.65,5.24,4.33,.12,.10,'b94236')
        B(0,-.11,7.13,22,.22,4.01,'bcb6aa')
        B(0,-.17,11.3,24,.2,5.1,'847f7c')
        B(0,.033,9.04,22,.055,.18,'e8dfce')
        for s in (-1,1):
            for j,(c,y) in enumerate((('62b2eb',3.37),('f47ba9',4.21),('63bd85',4.67))):
                x=s*(2.64+.41*j)
                orb(I,(x+.09*sin(t*3+j),y,5.77),(1.08,1.14,1.06),c)
                stick(I,(s*2.64,.24,5.85),(x,y-.53,5.80),.012,'a69782')
            B(4.94*s,6.08,5.26,2.22,1.75,.13,'78a4c3')
            B(4.94*s,5.20,5.41,2.40,.16,.09,'ffedda')
            B(4.94*s,6.10,5.36,.12,1.76,.13,'ffedda')
            B(4.94*s,5.32,5.44,2.15,.33,.20,'9e5540')
            for i,c in enumerate(('ed5d5d','72b267','e68a72','6faa72')):
                orb(I,(4.94*s-.73+i*.49,5.56,5.51),(.42,.43,.30),c)

def hat(head):
    p=head@T(-.055,.62,0)@Z(.12)
    C.add('cone',p,(0,.66,0),(1.13,1.31,1.13),'d63e36')
    cyl(p,(0,.035,0),.57,.075,'fff0df')
    for i,(x,y,z) in enumerate(((.10,.24,.47),(-.22,.64,.32),(.14,1.02,.13),(-.34,.26,-.27))):
        orb(p,(x,y,z),.20,'fff3e4')
    orb(p,(0,1.36,0),.22,'ffc33d')

def popper(m):
    p=m@Z(-.27)
    cyl(p,(0,0,0),.255,.85,'f7b92f')
    cyl(p,(0,-.33,0),.272,.22,'3d78ce')
    cyl(p,(0,.41,0),.263,.094,'e43c33')
    cyl(p,(0,.46,0),.206,.027,'823c26')

def walk(m,t,x0,x1,z0,z1,t0,t1,face='smile',who='jax',yaw=0,pop=False,arms=(None,None)):
    u=sat((t-t0)/(t1-t0))
    distance=((x1-x0)**2+(z1-z0)**2)**.5*u
    phase=distance*3.80
    p=sin(pi*u)**.35
    b=T(x0+(x1-x0)*u,.075*abs(sin(phase))*p,z0+(z1-z0)*u)@Y(yaw)
    return b,character(who,b,t,face,arms=arms,stride=.61*sin(phase)*p,lean=.061*p)

def rival(name,m,t,lab=None,side=1,face='grin',shock=0):
    a=side*.85
    h=3.35-1.1*shock
    reach=(a,h-.35,1.37)
    openarm=(-side*.98,3.01+.18*sin(t*8)+.56*shock,1.05)
    arms=(reach,openarm) if side<0 else (openarm,reach)
    if not lab:
        arms=((-1.07,3.13+.16*sin(8*t)+.64*shock,1.07),(1.01,3.16+.13*cos(9*t)+.68*shock,1.08))
    character(name,m,t,face,turn=-side*.065,tilt=.037*sin(t*6),arms=arms,nod=.09)
    if lab:
        mobile(m@T(a,h,1.62)@Z(-.085*side),lab,1.22)

def star(m,t,lab=None,face='smile',stride=0,wave=0,pointing=0):
    right=(-1.19,3.1+1.83*wave,.94+.18*wave)
    left=mix((.97,2.83,1.18),(1.74,3.58,1.09),pointing)
    h=character('milo',m,t,face,arms=(right,left),stride=stride,turn=-.09)['Head']
    for s in (-1,1):
        box(h,(s*.28,.10,.561),(.46,.22,.078),'191c24',.045)
        box(h,(s*.28,.17,.608),(.31,.028,.018),'6a7d91')
    box(h,(0,.111,.565),(.16,.054,.08),'191c24')
    for i in range(15):
        x=-.65+i*.093
        orb(m,(x,3.28+.24*(x/.68)**2,.54),.062,'eec457')
    if lab:
        x,z=(-1.04,1.96) if lab=='jax-sub' else (-1.04,1.65)
        mobile(m@T(x,3.44,z)@Z(-.04),lab,1.19)

def hero(m,t,face,partyhat=True,prop=False,joy=0):
    left=(1.06,2.96+1.99*joy,1.11)
    right=(-1.00,2.96+1.98*joy,1.10)
    if face=='upset' and not prop:
        right=None
        left=None
    h=character('jax',m,t,face,nod=.15-.15*joy,turn=.18*sin(2*t),arms=(right,left),stride=.22*sin(t*10)*joy)['Head']
    if partyhat:
        hat(h)
    if prop:
        popper(m@T(1.03,3.11+.1*sin(t*6),1.25))
    return h

def details_face(m):
    for s in (-1,1):
        orb(m,(.29*s,-.20,.61),(.09,.15,.048),'8cd6ff',1)

def counter(f):
    if f<12: return "97"
    if f<21: return "98"
    if f<244: return "99"
    if f<251: return "99"
    if f<257: return 'down'+str(f-251)
    if f<678: return '98'
    if f<734: return 'gain'+str(min(41,f-678))
    return '1000000'

def backstar(m,t,lab='star',quiet=False):
    for i,name in enumerate(('dex','skye')):
        x=(-1 if not i else 1)*1.32
        a=m@T(x,0,-.80-.24*i)
        character(name,a,t+i,'smile',stride=.26*sin(12*t+i),arms=((-1.15,3.35,1.03),(1.1,3.30,1.07)))
    star(m,t,lab,stride=0 if quiet else .53*sin(t*13),wave=0 if quiet else .19)

def fan_card(m,label):
    box(m,(0,0,0),(1.48,1.33,.1),'ffffff')
    screen(m@T(0,0,.055),1.42,1.27,label)

def build(n,f,layer='full'):
    t=f/FPS
    q=(f-CUTS[n-1])/(CUTS[n]-CUTS[n-1])
    reverse=n in (10,11,13,14,15,16,17,19)
    room(f,t,reverse,n==9)
    if not reverse:
        rise={2:1.51,5:1.57,8:2.09,12:.26,18:1.48,20:.92}.get(n,0)
        board('board:'+counter(f),rise,n not in (2,5,8))
    if n==1:
        m=T(-.86+.11*sin(t*4),0,.74)@Y(.20+.27*sin(t*2.7))
        hero(m,t,'smile',prop=True)
        return finish('party',(.44-.55*q,4.99,11.11-.45*q),(-.11,4.92,-1.21),53)
    if n in (2,5,8):
        m=T(-.13-.26*q,0,-.34)
        face='neutral' if n==5 else 'upset'
        h=hero(m,t,face,partyhat=n!=8 or q<.12)
        if n==8 and f>=264:
            details_face(h)
        focal_y=4.94 if n==2 else 4.54 if n==5 else 5.48
        return finish('party',(.11-.11*q,4.61,8.16-.38*q),(-.10,focal_y,-.92),39 if n!=5 else 33)
    if n in (3,4,6,7,12):
        a=smooth(0,.67,q)
        if n in (3,6,12):
            r0=T(-1.99,.05*abs(sin(11*t)),.39+.38*a)@Y(.099)
            r1=T(1.92,.045*abs(sin(10*t)),.47+.30*a)@Y(-.102)
            if n==12:
                r0=T(-1.71,0,.53)@Y(pi*(1-a))
                r1=T(1.64,0,.63)@Y(pi*(1-a))
                hero(T(.01,0,-2.16),t,'upset',False)
            face='shock' if n==12 and q>.38 else 'grin'
            show=n==6
            rival('theo',r0,t,'theo' if show else None,1,face,.31*a if n==12 else 0)
            rival('kai',r1,t,'kai' if show else None,-1,face,.28*a if n==12 else 0)
            return finish('party',(.08-.23*q,4.59,11.14-.31*q),(0,4.25 if n==12 else 3.18,-.08),53 if n==12 else 47)
        m=T(.19,0,.16)@Y(-.058)
        if n==7:
            # The fingertip arrives on the button before the phone changes.
            touch=smooth(222,228,f)-smooth(228,234,f)
            character('kai',m,t,'grin',nod=.101,arms=((-1.07,2.65,1.34),(.98-1.60*touch,2.83-.59*touch,1.46+.36*touch)))
            mobile(T(.04,3.11,1.76)@Z(-.024),'before' if f<228 else 'after',1.36)
        else:
            rival('kai',m,t)
        if n==7:
            return finish('party',(.10+.095*q,4.04,7.08-.24*q),(.07,3.43,1.03),43)
        return finish('party',(.11+.13*q,4.11,6.18-.37*q),(.08,3.76,1.09),38)
    if n==9:
        x=-6.92+13.34*smooth(-.20,1.08,q)
        for j,who in enumerate(('dex','skye')):
            u=x-2.08-j*1.56
            character(who,T(u,0,7.31+.38*j)@Y(-1.34),t,'smile',stride=.66*sin(x*3.8-j))
        m=T(x,0,6.83)@Y(-1.08+.45*sin(q*pi))
        star(m,t,'star',stride=.62*sin(x*3.8))
        hero(T(0,0,-.85),t,'upset',False)
        return finish('street',(.02,5.10,16.94),(0,3.38,4.57),52)
    if n in (10,11):
        if n==10:
            a=smooth(0,1,q)
            m=T(-1.43+1.48*a,0,7.15-1.28*a)@Y(pi+.023)
            backstar(m,t)
            return finish('party',(.09,4.43,-1.99),(0,3.30,6.05),47)
        m=T(.15,0,5.62-3.19*q)@Y(pi+.035)
        backstar(m,t)
        return finish('party',(.26+.07*q,2.38,-1.90-.98*q),(.52,3.18,4.45-1.36*q),52)
    if n==13:
        a=smooth(.10,.89,q)
        star(T(.09,0,3.88-1.33*a)@Y(pi),t,'star',stride=.40*sin(15*q))
        for i,(who,pos) in enumerate((('theo',-1.41),('kai',1.45))):
            direction= -1 if i else 1
            rival(who,T(pos,0,.99+1.78*a)@Y(pi-.25*direction),t,side=direction,face='cheer',shock=.31)
        hero(T(.09,0,-1.18),t,'upset',False)
        return finish('party',(.11,8.38,-8.61),(0,2.57,2.23),52)
    if n==14:
        l=smooth(.08,.85,q)
        star_m=T(.02,0,2.14-1.55*l)@Y(pi)
        backstar(star_m,t,'star',True)
        for j,(name,s) in enumerate((('theo',1),('kai',-1))):
            fall=smooth(.76+.06*j,.995,q)
            m=T(s*(1.99+.72*fall),0,1.47-1.31*l)@Y(pi-s*.22)@Z(-s*.75*fall)
            rival(name,m,t,('fan-profile' if j else None),side=s,face='shock' if fall>.42 else 'grin',shock=.21)
            if j==0:
                fan_card(m@T(.48,4.39,1.14)@Z(.16),'fan-art')
        return finish('party',(.19,5.15,-9.07+.48*q),(0,3.35,1.28-.29*l),49)
    if n in (15,16,17):
        a=smooth(0,.68,q)
        yaw=pi
        if n==15:
            step=smooth(0,.92,q)
            hero(T(-.67,0,.08-1.57*step)@Y(yaw-.08),t,'upset' if q<.22 else 'smile',False)
            backstar(T(.69,0,2.68-2.04*step)@Y(yaw+.14),t,'star')
        else:
            turn=.38*sin(pi*smooth(.11,.71,q))
            hero(T(-.90,0,-1.48)@Y(yaw-turn),t,'smile',False)
            backstar(T(.64,0,.37)@Y(yaw+.10),t,'jax-sub',True)
        return finish('party',(.18-.09*q,4.84,-10.34+.39*a),(.27,3.34,-.65),49)
    if n==18:
        a=smooth(.02,.35,q)
        j=T(-1.27+.26*sin(q*15),.17*abs(sin(q*21))*a,1.44)
        hero(j,t,'cheer',False,False,.82+.18*a)
        star(T(1.38,.08*abs(sin(q*23)),.36),t,face='cheer',wave=.87,pointing=.58)
        return finish('party',(.13-.14*q,5.78,12.55-.31*q),(.08,5.26,-.69),53)
    if n==19:
        hero(T(.08,0,-.64),t,'smile',False,False,.49)
        for j,(who,s) in enumerate((('theo',1),('kai',-1))):
            rival(who,T(s*1.77,0,.88-.83*q)@Y(pi-.21*s),t,face='shock',shock=.29)
        for i,who in enumerate(('dex','skye')):
            character(who,T(-.86+i*1.56,0,4.7+i*.60)@Y(pi),t,'smile')
        return finish('party',(.05,7.32,-8.44),(0,3.14,1.44),49)
    if n==20:
        hero(T(0,0,-2.45),t,'smile',False,False,.09)
        for i,(who,s) in enumerate((('theo',1),('kai',-1))):
            a=smooth(.19+i*.08,.73+i*.08,q)
            m=T(s*(1.70+.28*a),.60*a,.72+.44*a)@Y(pi-.19*s)@X(1.41*a)
            rival(who,m,t,face='shock',shock=.59*a)
        return finish('party',(0,7.59,11.8-.15*q),(0,4.41,-.70),52)
    raise ValueError(n)
