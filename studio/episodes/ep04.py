"""Last take • camera looks down the school corridor from either end."""
from episodes.ep04_clock import *
from library.home import *
from library.press import dslr
from library.actions import CAST
import engine

def phase(f,a,b):
    return ease((f-a)/(b-a))

def hall():
    # Keep a clear central runway. The two stairs have different signs.
    for z in range(-24,25,3):
        box(T(0,-.105,z),15,.2,2.987,'e1e6ed','',0,False)
        for x in (-5.2,5.2):
            box(T(x,.002,z),.23,.009,2.99,'fab443','',0,False)
        if z%6==0:
            box(T(0,10.47,z),15,.17,.38,'d1dde2','',0,False)
            box(T(0,10.24,z),4,.14,1.34,'fff9df','',1,False)
    box(T(0,10.74,0),15,.34,51,'eaf6ff','',0,False)
    for s in [-1,1]:
        box(T(s*7.47,5,0),.2,11,51,'ffe4c1','',0,False)
        box(T(s*6.95,3.21,0),1,6.42,51,'183963','',0,False)
        box(T(s*6.95,6.48,0),1.28,.16,51,'ffbb47','',0,False)
        for i in range(-12,13):
            a=T(s*6.39,3.25,2*i)@Y(-90*s)
            box(a,1.936,5.98,.15,['17839d','1381b0','2a91ac','f28e39','198db3'][i%5])
            for y in [2.21,2.45,2.69,-2.47,-2.22]:
                box(a@T(0,y,.094),1.05,.097,.077,'133e5a')
            box(a@T(-.61,-.08,.13),.19,.74,.12,'efecda')
            if i%3==0:
                box(a@T(0,5.03,-.74),4.44,2.43,.18,'ffffff')
                for u in [-1,1]:box(a@T(u*1.045,5.03,-.62),1.99,2.18,.07,'ade6ff','',1,False)
        m=T(0,0,-24.8*s)@Y(90-90*s)
        box(m@T(0,5,0),15,11,.33,'ffd797','',0,False)
        for d in [-1,1]:
            q=m@T(d*1.6,3.56,.26)
            box(q,3.16,7.12,.26,'12627e')
            box(q@T(0,1.37,.17),2.48,3.45,.16,'bdeaff','',1,False)
            box(q@T(-d*1.06,-.16,.32),.23,1.22,.16,'ffd559')
        flat(m@T(0,8.49,.24),5.75,1.32,sign('WEST HALL' if s==1 else 'EAST HALL','1f314c','ffda66'))

def arm(m,s,up,inward=0):
    return m@T(s*1.5,.58,0)@Y(-s*inward)@X(-up)@T(0,-.58,0)

def pair(m,angle=68):
    return {i:arm(m,s,angle,44) for i,s in enumerate((-1,1))}

def paired_phone(m,angle=68):
    return m@T(0,.56-1.58*cos(radians(angle)),.28+1.35*sin(radians(angle)))@X(-7)

def display(p,n,name='Jax',mode='live_result'):
    phone(p,n,name,mode,w=1.055)

def opener_root(f):
    kick=phase(f,81,87)*(1-phase(f,87,105))
    bend=phase(f,111,149)*(1-phase(f,152,176))
    return T(.61*kick+1.64*bend,3.04+.028*sin(f*.23)-1.84*bend,1.74*bend-.31*kick)@Z(-12*kick)@X(11*bend)

def dropped(f):
    if f<=82:return paired_phone(opener_root(f))
    t=f-82
    u=clamp(t/21)
    r=-7-83*u
    bounce=max(0,t-21)
    roll=-16*u
    height=.058+.99*abs(cos(radians(r)))+.20*abs(sin(.56*bounce))*math.exp(-.24*bounce)
    lift=phase(f,149,172)
    pt=np.array([1.64*ease(t/25),height+2.0*(1-u*u)+.74*u*(1-u),1.53+1.06*ease(t/26)])
    if f>=149:
        dest=paired_phone(opener_root(f))[:3,3]
        pt=pt*(1-lift)+dest*lift
    return T(*pt)@X(r+83*lift)@Z(roll*(1-lift))

def opening(f,u):
    t=f/30
    m=opener_root(f)
    if f<82 or f>=172: p=paired_phone(m)
    else:p=dropped(f)
    arms=pair(m)
    if 83<=f<172:
        flex=phase(f,82,92)*(1-phase(f,96,122))
        for i,s in enumerate((-1,1)):
            a=phase(f,91,133)*(1-phase(f,150,171))
            arms[i]=arm(m,s,68+28*flex-30*a,44-58*flex+5*a)
    mood='sad' if f<82 else 'panic' if f<105 else 'cry' if f<165 else 'sad' if f<182 else 'cool'
    if not 118<=f<142:
        actor('j',m,mood,sit=phase(f,111,149)*(1-phase(f,152,176)),arm_pose=arms,
              turn=-17+14*phase(f,15,32) if f<32 else 0,tear=phase(f,91,120)*(1-phase(f,158,179)),
              nod=11+3*sin(t*7)-18*phase(f,173,190))
        display(p,0)
    for s,who in ([] if f>=142 else [(-1,'b'),(1,'a')]):
        wave=sin(.48*f+s)
        walk=phase(f,129,195)
        strike=phase(f,68,82)*(1-phase(f,85,98)) if s<0 else 0
        q=T(s*(3.81+.66*walk-1.06*strike),3.06+.093*wave,-.43+1.98*strike+10*walk)@Y(-s*(22-22*phase(f,124,145)-22*strike))
        reach=arm(q,-s,76+9*wave-9*strike,19+42*strike)
        # Point across Jax, slash down across his phone, then carry on.
        if s<0 and 68<=f<=98:
            reach=arm(q,1,81+54*phase(f,68,75)-76*phase(f,75,86)+23*phase(f,85,98),19+49*strike)
        a=85+18*phase(f,35,60)+4*wave-83*phase(f,97,127)
        b=arm(q,s,a,5)
        actor(who,q,'laugh',arm_pose={int(s>0):b,int(s<0):reach},sit=False,leg=31*sin(f*.34)*phase(f,128,139),
              nod=-8+9*wave,turn=-s*13,roll=7*wave)
        display(b@T(0,-1.85,0)@X(a)@Y(6*s)@Z(-s*6),100 if s<0 else 1000,CAST[who])
    if f<30:camera((0,3.36,.1),12.45-1.24*u,7-11*u,-10+7*u,-3+4*u,.81)
    elif f<54:camera((0,3.55,1.48),2.29-.63*u,-6+10*u,6,4-7*u,.71)
    elif f<76:camera((0,4.13,0),12.65-1.05*u,1,-12+4*u,-3+6*u,.88)
    elif f<92:camera((-.79+.9*u,3.55,1.28),4.98-1.51*u,-17+25*u,5,6-11*u,.88)
    elif f<118:camera(tuple(p[:3,3]),3.12-1.39*u,8+35*u,38+35*u,7-6*u,.71)
    elif f<142:camera((0,4.68,-.32),11.34-.75*u,1,-22+3*u,-4+7*u,.99)
    elif f<169:camera((1.55,1.33+.85*u,2.09),4.68-.58*u,38-24*u,7+12*u,4-7*u,.83)
    else:camera((.05,4.46,.48),3.22-1.14*u,12-17*u,7-15*u,0,.76)


def rival_pos(f,s):
    return (s*(2.31+.61*phase(f,1043,1064)),13-6.4*phase(f,745,817)+6*phase(f,1045,1095))

def showing(f,s):
    x,z=rival_pos(f,s)
    w=sin(f*.32+s)
    speed=1-phase(f,795,819)+phase(f,1045,1058)
    q=T(x,3.055+.11*abs(w)*speed+.04*sin(.38*f+s),z)@Y(180-s*180*phase(f,1031,1057))
    angle=63+23*phase(f,757,781)+7*w-31*phase(f,993,1013)
    return q,w,speed,angle,arm(q,s,angle,9)

def boast_phone(f,s):
    release=1010+(3 if s<0 else 0)
    q,w,speed,a,b=showing(min(f,release),s)
    p=b@T(0,-1.89,0)@X(a)@Y(8*s)@Z(-4*s)
    if f<=release:return p
    x,y,z=p[:3,3]
    t=f-release
    u=clamp(t/19)
    b=max(0,t-19)
    return T(x-s*.15*u,y*(1-u*u)+.068*u*u+.194*abs(sin(.5*b))*math.exp(-.15*b),z-.89*u)@Y(180+32*s*u)@X(-90*u)@Z(s*(355*u-4))

def ending(f,u):
    n,pct=screens(f)
    t=f/30
    if f<848 or 984<=f<1091:
        for s,who in [(-1,'a'),(1,'b')]:
            q,w,speed,a,b=showing(f,s)
            shock=phase(f,982,1000)
            inner=arm(q,-s,61+14*w+52*shock+28*speed*w,-16*shock)
            if f>1013:b=arm(q,s,a+74*phase(f,1013,1041)+33*speed*w,-15)
            actor(who,q,'panic' if f>=984 else 'laugh',turn=8*s,nod=7*w-8*shock,
                  roll=3*w,arm_pose={int(s>0):b,int(s<0):inner},sit=False,leg=34*w*speed)
            display(boast_phone(f,s),1204 if who=='a' else 170,CAST[who])
    if 787<=f<984 or f>=1045:
        m=T(0,3.055+.039*sin(10*t)+.69*sin(pi*clamp((f-952)/30)),0)@Z(2*sin(6*t))
        if f<REVEAL:
            a=42+2*sin(t*6)
            actor('j',m,'smile',turn=9*sin(4*t),arm_pose={1:arm(m,1,-a,-34)},sit=False)
            display(m@T(.31,2.92-3.04+.053*sin(t*6),-1.04)@Y(180)@Z(4*sin(4*t)),
                    pct or 0,'Jax','live_load' if f>=LOAD else 'live_result')
        else:
            angle=64+2.5*sin(6*t)
            actor('j',m,'wink' if f>=1116 else 'happy',turn=5*sin(t*8),roll=3*sin(t*9),arm_pose=pair(m,angle),sit=False)
            display(paired_phone(m,angle),n)
    if f<787:camera((0,3.61,rival_pos(f,1)[1]),9.97-1.11*u,180,-7,2-4*u,.89)
    elif f<819:camera((-.65,3.19,3.02),9.64-1.59*u,167+5*u,8,-2,.86)
    elif f<848:camera((.39,3.21,-.41),5.31-2.36*u,161+17*u,-6,3-5*u,.7)
    elif f<928:camera((.31,2.93-.54*phase(f,849,883),-1.05),2.48-.71*ease(u*1.74),186-8*u,-2+2*u,3-5*u,.58)
    elif f<951:camera((.05,3.18,1.56),1.61+.65*u,-4+9*u,4,-4+4*u,.66)
    elif f<984:camera((0,3.8+.57*sin(u*pi),1),3.48+1.82*u,16-32*u,-12+4*u,4-7*u,.77)
    elif f<1010:camera((0,4.56,6.6),9.71-2.18*u,180,2,-4+6*u,.81)
    elif f<1045:camera((0,3.1-2.02*u,5.44),9.11,178+4*u,7-11*u,-2+4*u,.92)
    elif f<1091:camera((0,3.58,rival_pos(f,1)[1]),10.86,1,-8,2*sin(t*8),1.08)
    else:camera((.14,3.75,1.15),4.45-1.99*u,-11+15*u,-14+12*u,-3+4*u,.67)

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if 198<=f<752:
        from episodes.ep04_montage import montage
        return montage(f,u)
    hall()
    if f<198:opening(f,u)
    else:ending(f,u)
    return render()

