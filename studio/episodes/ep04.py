"""Last take • camera looks down the school corridor from either end."""
from episodes.ep04_clock import *
from library.home import *
from library.press import dslr
from library.actions import CAST
import engine

def phase(f,a,b):
    return ease((f-a)/(b-a))

def hall(f):
    # Keep a clear central runway. The two stairs have different signs.
    for z in range(-24,25,3):
        box(T(0,-.105,z),42,.2,2.999,'c3b7a6','',0,False)
        for x in (-5.2,5.2):
            box(T(x,.002,z),.23,.009,2.99,'fab443','',0,False)
        if z%6==0:
            box(T(0,10.47,z),15,.17,.38,'d1dde2','',0,False)
            box(T(0,10.24,z),4,.14,1.34,'fff9df','',1,False)
    box(T(0,10.74,0),42,.34,51,'fff8ed','',0,False)
    for s in [-1,1]:
        if 78<=f<97 and s<0:continue
        box(T(s*7.47,5,0),.2,11,51,'ffe4c1','',0,False)
        box(T(s*6.95,3.21,0),1,6.42,51,'183963','',0,False)
        box(T(s*6.95,6.48,0),1.28,.16,51,'ffbb47','',0,False)
        for i in range(-12,13):
            a=T(s*6.39,3.25,2*i)@Y(-90*s)
            box(a,1.936,5.98,.15,['174463','144068','175580','265879','16496d'][i%5])
            for y in [2.21,2.45,2.69,-2.47,-2.22]:
                box(a@T(0,y,.094),1.05,.097,.077,'133e5a')
            box(a@T(-.61,-.08,.13),.19,.74,.12,'efecda')
            if i%3==0:
                box(a@T(0,5.03,-.74),4.44,2.43,.18,'ffffff')
                for u in [-1,1]:box(a@T(u*1.045,5.03,-.62),1.99,2.18,.07,'ffefca','',1,False)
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

JX=-2.77

def taunt_pos(f,s):
    # The pair slows to a stop in two adjacent lanes, then walks past Jax.
    p=phase(f,21,95)
    leave=phase(f,113+(s+1)*3,180)
    return (.36 if s<0 else 4.17)+.32*(1-p),11.4-6.98*p+(.06+.83*p)*s-13*leave

def bully(f,s):
    x,z=taunt_pos(f,s)
    who='a' if s<0 else 'b'
    walk=phase(f,23,37)*(1-phase(f,76,94))+phase(f,115,131)*(1-phase(f,167,181))
    w=sin(.299*f+.7*s)*walk
    lean=phase(f,74,94)*(1-phase(f,113,129))
    lift=phase(f,38 if s>0 else 49,55 if s>0 else 66)*(1-phase(f,116,137))
    poke=phase(f,79,96)*(1-phase(f,109,126))
    laugh=phase(f,88,100)*(1-phase(f,108,117))
    q=T(x,3.012+.064*abs(w),z)@Y(180+lean*(29 if s<0 else 43))@X(5*lean)
    angle=30+57*lift+2*w-36*lean
    outer=arm(q,-s,angle,16+13*lean)
    point=arm(q,s,25+51*poke+20*w,15*poke if s<0 else -12*poke)
    # One brief mocking imitation before the pair bursts out laughing.
    face='sad' if s<0 and 79<=f<96 else 'laugh' if f>=51 else 'cool' if s>0 else 'smile'
    actor(who,q,face,sit=False,turn=9+7*lean,nod=4*poke-12*laugh+1.3*w,leg=30*w,
          arm_pose={int(s<0):outer,int(s>0):point})
    phone(outer@T(0,-1.065,0)@X(angle)@Y(4*s),100 if s>0 else 1000,CAST[who],w=1.07)

def opening(f,u):
    if f<43 or 78<=f<97 or f>=120:
        flinch=phase(f,89,112)*(1-phase(f,150,178))
        lower=phase(f,118,151)
        resolve=phase(f,158,183)
        m=T(JX,3.025-.09*flinch,0)@Y(7*phase(f,25,82)*(1-phase(f,125,156)))@X(6*flinch)
        angle=68-31*lower+19*resolve
        mood='sad' if f<98 else 'cry' if f<162 else 'cool'
        actor('j',m,mood,sit=False,arm_pose=pair(m,angle),tear=phase(f,98,123)*(1-phase(f,146,166)),
              nod=8+7*flinch-11*resolve,turn=8*phase(f,9,34)+9*phase(f,90,125)-17*phase(f,130,171))
        phone(paired_phone(m,angle),0,'Jax',w=1.052)
    if 25<=f<165:
        for s in (-1,1):bully(f,s)
    if f<25:camera((JX,3.68,.97),3.85-.29*u,0,3,0,.63)
    elif f<43:camera((.19,3.57,4.54),10.76-.21*u,180,4,0,.51)
    elif f<78:camera((2.26,3.58,taunt_pos(f,1)[1]-.81),8.98-.36*u,180,-4,0,.81)
    elif f<97:camera((-.34,3.18,2.25),12.08-.35*u,-56,4,0,.71)
    elif f<120:camera((2.07,4.06,4.19),7.25-.29*u,188,-10,0,.77)
    elif f<165:camera((-.31-.69*u,3.52,0),9.49-1.24*u,1,3,0,.73)
    else:camera((JX,4.25,.59),3.54-.57*u,1,-5,0,.73)


def rival_pos(f,s):
    return (.31 if s<0 else 4.18,12.9-7.22*phase(f,746,818)+9*phase(f,1040,1108))

def showing(f,s):
    x,z=rival_pos(f,s)
    speed=1-phase(f,788,815)+phase(f,1042,1055)
    w=sin((f-750)*.303+s)*speed
    q=T(x,3.015+.063*abs(w),z)@Y(180+13*phase(f,784,818)-s*180*phase(f,1026,1053)-13*phase(f,1026,1053))
    angle=49+32*phase(f,751,771)-20*phase(f,990,1008)+2*w
    return q,w,speed,angle,arm(q,-s,angle,15)

def boast_phone(f,s):
    release=1010+(3 if s<0 else 0)
    q,w,speed,a,b=showing(min(f,release),s)
    p=b@T(0,-1.065,0)@X(a)@Y(8*s)@Z(-4*s)
    if f<=release:return p
    x,y,z=p[:3,3]
    t=f-release
    u=clamp(t/19)
    b=max(0,t-19)
    return T(x-s*.15*u,y*(1-u*u)+.068*u*u+.194*abs(sin(.5*b))*math.exp(-.15*b),z-.89*u)@Y(180+32*s*u)@X(-90*u)@Z(s*(355*u-4))

def ending(f,u):
    n,pct=screens(f)
    if f<819 or 984<=f<1091:
        for s,who in [(-1,'a'),(1,'b')]:
            q,w,speed,a,b=showing(f,s)
            shock=phase(f,984,998)
            wave=phase(f,777,802)*(1-phase(f,814,838))
            inner=arm(q,s,22+78*wave+45*shock+27*w,5-12*wave)
            if f>1013:b=arm(q,-s,a+45*phase(f,1013,1036)-24*w,-8)
            actor(who,q,'panic' if f>=984 else 'laugh',turn=12-10*speed,nod=1.8*w-9*shock+8*phase(f,1008,1021),
                  arm_pose={int(s<0):b,int(s>0):inner},sit=False,leg=34*w)
            phone(boast_phone(f,s),1204 if who=='a' else 170,CAST[who],w=1.055)
    if 787<=f<984 or f>=1091:
        m=T(JX,3.025+.013*sin(.12*f),0)
        if f<REVEAL:
            # Hold the phone behind his back against the inside of the right hand.
            a=61+1.1*sin(.113*f)
            hand=arm(m,1,-a,-42)
            actor('j',m,'smile',turn=21,arm_pose={1:hand},sit=False)
            display(T(0,0,-.47)@hand@T(0,-1.16,0)@X(-a)@Y(138),pct or 0,'Jax','live_load' if f>=LOAD else 'stats')
        else:
            angle=68+.6*sin(f*.123)
            actor('j',m,'wink' if 1100<=f<1120 else 'happy',turn=6*(1-phase(f,1090,1115)),
                  nod=-4*phase(f,938,959)+3*phase(f,1096,1113),arm_pose=pair(m,angle),sit=False)
            display(paired_phone(m,angle),n)
    if f<787:camera((2.26,3.61,rival_pos(f,1)[1]-.97),8.98-.36*u,180,-2,0,.77)
    elif f<819:camera((.24,3.46,2.99),10.77-.35*u,180,4,0,.59)
    elif f<848:camera((JX+.29,3.32,-.68),5.05-1.69*u,180,0,0,.68)
    elif f<928:camera((JX+.48,2.98-.67*phase(f,849,883),-1.60),2.69-.67*ease(u*1.58),180,0,0,.55)
    elif f<951:camera((JX,3.16,1.55),1.83+.082*u,0,1,0,.58)
    elif f<984:camera((JX,3.83,1),3.49+.79*u,6-11*u,-9,0,.71)
    elif f<1010:camera((2.23,4.01,5.67),8.36-.46*u,187,1,0,.81)
    elif f<1045:camera((2.16,3.05-1.53*u,4.98),10.06,184,5-9*u,0,.9)
    elif f<1091:camera((2.2,3.39,rival_pos(f,1)[1]),9.85,0,-3,0,.9)
    else:camera((JX,3.88,.89),3.95-.86*u,0,-4,0,.69)

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if 198<=f<752:
        from episodes.ep04_montage import montage
        return montage(f,u)
    hall(f)
    if f<198:opening(f,u)
    else:ending(f,u)
    return render()
