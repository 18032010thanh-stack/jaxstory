"""No Reaction • a single creator-club entrance, seen from either side."""
from episodes.ep04_clock import *
from library.home import *
from library.press import dslr
from library.actions import CAST
import engine

@lru_cache(None)
def straight_face():
    # Preserve Jax's two round eyes. A level mouth reads as holding his nerve.
    im=Image.new('RGBA',(512,512))
    p=ImageDraw.Draw(im)
    ink='#271624'
    for side in [-1,1]:
        x=256+side*87
        p.ellipse((x-22,238,x+22,306),fill=ink)
        p.ellipse((x-13,252,x+1,266),fill='white')
        p.line((x-side*32,215,x+side*28,227),ink,10)
    p.rounded_rectangle((213,364,299,376),5,fill=ink)
    texture('facebracing04',im)
    return 'bracing04'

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
        if (87<=f<118 or 716<=f<747) and s>0:continue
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
        flat(m@T(0,8.49,.24),5.75,1.32,sign('WEST HALL' if s==1 else 'CREATOR CLUB','1f314c','ffda66'))

def arm(m,s,up,inward=0):
    return m@T(s*1.5,.58,0)@Y(-s*inward)@X(-up)@T(0,-.58,0)

def pair(m,angle=68):
    return {i:arm(m,s,angle,44) for i,s in enumerate((-1,1))}

def paired_phone(m,angle=68):
    return m@T(0,.56-1.58*cos(radians(angle)),.28+1.35*sin(radians(angle)))@X(-7)

def display(p,n,name='Jax',mode='live_result'):
    phone(p,n,name,mode,w=1.055)

POST=-3.68
def press(f):
    return phase(f,4,14)*(1-phase(f,26,43))+phase(f,976,994)*(1-phase(f,1000,1017))

def gate_degrees(f):
    return 81*(1-phase(f,17,28))+4*sin(pi*phase(f,28,34))+81*phase(f,997,1027)

def gate(f):
    opened=f>=995
    pole=T(POST,1.82,2.68)
    light='16ba79' if opened else 'd62c3c'
    for s in [-1,1]:
        q=T(s*3.68,0,2.68)
        box(q@T(0,1.23,0),.64,2.46,.78,'202943')
        box(q@T(0,.16,0),1,.32,1.02,'14223b')
        for y in [.57,2.26]:box(q@T(0,y,0),.66,.14,.81,light,'',1)
    box(T(POST,1.22,3.78),.84,2.44,1.13,'2d3e58')
    cyl(T(POST,2.48,3.78),.89,.16,.89,'ffbc47')
    cyl(T(POST,2.62-.084*press(f),3.78),.72,.33,.72,light)
    if f<21:return  # Button insert, shoot from immediately inside the gate
    mech=pole@Z(gate_degrees(f))
    bar=mech@T(3.68,0,0)
    box(bar,7.36,.46,.31,'fdf4dd')
    for s in (-1,1):
        for x in (-3.28,-2.54,2.54,3.28):
            box(bar@T(x,0,s*.16)@Z(25),.42,.492,.018,light)
        plate=bar@T(0,0,.18*s)@Y(90-90*s)
        box(plate,4.62,1.18,.115,'fff7e1')
        flat(plate@T(0,0,.061),4.49,1.04,sign('WELCOME!' if opened else '100+ SUBS ONLY',light,'ffffff'))
    cyl(pole@X(90),.85,.98,.85,'ffce41')

def club_pos(f,s):
    step=phase(f,1002+(s+1)*3,1038)
    return s*(2.18+1.65*step),5.18+1.25*step

def controls(f,m):
    return arm(m,1,112-37.5*press(f),0)

def rivals(f):
    second=f>=RETURN
    for s,code in [(-1,'a'),(1,'b')]:
        x,z=club_pos(f,s)
        wave=phase(f,43,60)*(1-phase(f,78,105)) if not second else phase(f,741,769)*(1-phase(f,789,817))
        tease=phase(f,0,11)*(1-phase(f,31,47)) if not second else phase(f,750,775)*(1-phase(f,785,805))
        peer=phase(f,63,79)*(1-phase(f,88,100)) if not second else phase(f,970,978)*(1-phase(f,984,992))
        laugh=phase(f,53,74)*(1-phase(f,100,117)) if not second else phase(f,745,755)*(1-phase(f,776,792))
        blink=sin((f+s*3)*.46)*laugh
        horror=phase(f,963,972)
        hop=sin(pi*phase(f,964+2*s,981+2*s))
        aside=sin(pi*phase(f,1001,1039))
        bow=phase(f,1034+s*3,1053+s*3)*(1-phase(f,1064,1092))
        yaw=180+s*(11*peer+38*phase(f,1004,1039))
        m=T(x,3.018+.05*blink+.38*hop+.12*abs(sin(f*.32))*aside,z)@Y(yaw)@X(33*bow)
        a=38+48*wave-19*horror+4*blink
        hold=arm(m,-1,a,15)
        free=arm(m,1,37+64*tease+48*wave+17*blink+93*hop+44*aside,-12)
        if s<0 and (f<46 or 975<=f<1018):free=controls(f,m)
        if s>0 and 986<=f<1038:free=arm(m,1,51+85*aside,12)
        mood='laugh' if f<964 else 'panic' if f<1015 else 'sad' if f<1055 else 'smile'
        actor(code,m,mood,sit=False,turn=s*(8+44*peer+14*horror),leg=28*sin(.32*f)*aside,
              nod=7-9*tease-8*wave+6*blink-14*hop+8*bow,roll=4*blink+3*s*peer,arm_pose={0:hold,1:free})
        phone(hold@T(0,-1.10,0)@X(a)@Y(-15), (170 if second else 100) if s>0 else (1204 if second else 1000),CAST[code],w=1.08)

def hero_z(f):
    if f<RETURN:return -.65*phase(f,26,42)-1.64*phase(f,104,152)
    return -5.8*(1-phase(f,701,765))+9.43*phase(f,1011,1091)

def hero(f):
    z=hero_z(f)
    recoil=sin(pi*phase(f,24,48))
    sad=phase(f,39,64)*(1-phase(f,125,147))
    pace=sin(pi*phase(f,701,765))+sin(pi*phase(f,1011,1091))
    w=sin(f*.317)*pace
    m=T(0,3.02+.127*abs(w)-.09*sad,z)@X(-8*recoil+5*sad)
    if RETURN<=f<REVEAL:
        a=61+.8*sin(.16*f)
        hand=arm(m,1,-a,-42)
        actor('j',m,straight_face(),turn=-13+24*phase(f,760,789),arm_pose={1:hand},arms=(27+30*w,0),leg=35*w,sit=False)
        display(T(0,0,-.47)@hand@T(0,-1.16,0)@X(-a)@Y(138),screens(f)[1] or 0,'Jax','live_load' if f>=LOAD else 'stats')
    else:
        show=f>=REVEAL
        angle=69+2*w if show else 74-37*phase(f,82,124)+21*phase(f,131,152)
        if show:
            face='cool' if 1084<=f<1104 else 'happy'
        else:
            face='wow' if f<29 else 'sad' if f<86 or f>=135 else 'cry'
        actor('j',m,face,sit=False,arm_pose=pair(m,angle),leg=34*w,
              nod=3+11*sad+3*phase(f,130,149)+4*sin(pi*phase(f,1080,1102)),
              turn=11*sin((f-1030)*.09)*pace,tear=phase(f,88,115)*(1-phase(f,122,135)))
        display(paired_phone(m,angle),screens(f)[0])

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if LIVE<=f<RETURN:
        from episodes.ep04_montage import montage
        return montage(f,u)
    hall(f)
    if f<118 or RETURN<=f<817 or 964<=f<1074:gate(f)
    if f<21 or 54<=f<118 or RETURN<=f<817 or 964<=f<1074:rivals(f)
    if 21<=f<54 or 87<=f<LIVE or RETURN<=f<747 or 785<=f<964 or f>=999:hero(f)
    if f<21:camera((-2.96,3.83,4.36),3.24-.43*u,180,10,0,.84)
    elif f<54:camera((0,3.21,1.32),5.87-.42*u,0,3,0,.63)
    elif f<87:camera((0,3.91,4.34),8.86-.49*u,180,-6,0,.8)
    elif f<118:camera((.91,3.54,2.45),10.36-.61*u,157,9,0,.79)
    elif f<LIVE:camera((0,4.46,hero_z(f)+.55),3.88-.87*u,0,3,0,.73)
    elif f<747:camera((.95,3.45,1.91),10.49-.72*u,160,6,0,.78)
    elif f<785:camera((0,3.72,4.32),8.94-.45*u,180,-6,0,.81)
    elif f<817:camera((1.14,3.33,2.46),10.02-1.08*u,158,4,0,.74)
    elif f<LOAD:camera((.24,3.14,-.68),4.69-1.52*u,180,0,0,.67)
    elif f<REVEAL:camera((.48,2.98-.67*phase(f,851,883),-1.60),2.81-.79*ease(u*1.48),180,0,0,.58)
    elif f<964:camera((0,3.25,1.41),1.68+.53*u,0,0,0,.68)
    elif f<999:camera((0,4.08,4.72),7.38-.84*u,180,1,0,.79)
    elif f<1032:camera((0,3.06,3.98),11.77+.65*u,180,4,0,.72)
    elif f<1074:camera((0,3.58,hero_z(f)+.51),10.88-2.81*u,-6+12*u,-6,0,.71)
    else:camera((0,3.82,hero_z(f)+.86),3.83-.99*u,0,-4,0,.67)
    return render()
