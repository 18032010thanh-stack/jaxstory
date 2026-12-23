"""One Scoop. A thrown ice cream becomes a unicorn dance."""
from library.shorts import *
from episodes.ep06_clock import *

def parlor():
    box(T(0,5,-5.7),33,15,.3,'71ded2')
    box(T(0,1.34,-5.51),32,2.68,.22,'ff8095')
    for i in range(-8,9):
        for j in range(-3,6):
            box(T(i*1.58,-.084,j*1.58),1.58,.164,1.58,('fff3d8','5e3855')[(i+j)%2])
        x=1.34*i
        c='ff526c' if i%2 else 'fff0d4'
        box(T(x,8.63,-4.23)@X(13),1.34,.15,3.1,c)
        box(T(x,7.92,-2.77),1.34,.81,.15,c)
        cyl(T(x,7.52,-2.77)@X(90),1.34,.16,.9,c)
    lit_sign(T(0,6.24,-5.32),7.23,1.25,'SCOOP SHOP','cf2559')
    for x in (-6,6):
        box(T(x,3.33,-5.33),3.75,4.3,.21,'fff2c5')
        box(T(x,3.33,-5.16),3.5,4.05,.17,'4d264f')
        for j,name in enumerate(['MINT','BERRY','MANGO']):
            lit_sign(T(x,4.62-j*1.29,-5),2.81,.56,name,'4d264f',['94ffcf','ff7193','ffee7a'][j])
    box(T(0,1.28,-3.47),21,2.56,2.19,'fb6580')
    for i in range(-12,13):
        box(T(i*.78,1.32,-2.36),.078,2.34,.048,'ff9aa3')
    box(T(0,2.59,-3.47),21,.22,2.37,'fff5d6')
    for i in (-8,-6,-4,4,6,8):
        q=T(i,2.73,-3.36)
        cyl(q@T(0,.33,0),1.04,.68,1.04,'edfcff')
        ball(q@T(0,.731,0),1.11,.91,1.11,COLORS[abs(i)%5])
        ball(q@T(.12,1.22,0),.26,.27,.26,'d91b46')

def toss(f):
    a=phase(f,1,21)
    m=T(4.02,3.02+.145*sin(pi*a),-.38)@Y(-26)
    hand=arm(m,-1,73+70*a,-13)
    return m,hand,point(hand,0,-1.02,.13)

def flight(f):
    if f<21:return toss(f)[2]
    t=clamp((f-21)/26)
    return (1-t)*toss(21)[2]+t*np.array([0,6.7,.36])+np.array([0,2.75*4*t*(1-t),0])

def horn(h):
    cone(h@T(0,2.18,.27)@Z(180)@S(1.04),1)

def rainbow(m,k):
    if k<=0:return
    for i,c in enumerate(['ff365f','ff942f','ffe750','33e6a7','2fa6ff','b777fe']):
        r=3.44-.198*i
        for j in range(24):
            a=pi*j/24;b=pi*(j+1)/24
            def pt(v):return point(m,r*cos(v)*k,r*sin(v)*k,0)
            link(pt(a),pt(b),.108*k,c)
    for s in (-1,1):
        for j in range(4):
            ball(m@T(s*k*(2.38+j*.41),k*.26*sin(j),.13)@S(k),1.05,.83,.66,'fffbef')

def look(f):
    bounce=phase(f,161,177)
    a=.5-.5*cos((f-170)*pi/12)
    lift=sin(pi*phase(f,165,191))+.47*sin(pi*phase(f,204,226))
    m=T(.41*bounce*sin(.19*f),3.025+lift+.18*a*bounce,0)@Z(bounce*9*sin(.19*f))
    mood='sad' if f<137 else 'wow' if f<160 else 'happy' if f<188 else 'wink' if f<201 else 'laugh'
    h=actor('j',m,mood,sit=False,tear=max(0,1-phase(f,118,139)),nod=18-35*phase(f,128,151)+bounce*12,
            roll=6*bounce*sin(.27*f),arms=(10+114*bounce+21*a,16+139*bounce-21*a),out=(-28*bounce,-33*bounce),leg=26*lift)
    horn(h)
    k=pop((f-155)/24)
    if k>0:
        rainbow(T(0,4.61,-1.35),k)
        for s in (-1,1):
            q=h@T(.82*s,.79,.18)@Z(-s*27)@S(k)
            ball(q,.55,1.02,.35,'fffceb')
            ball(q@T(0,0,.115),.34,.68,.19,'ff7aab')
        for i in range(19):
            a=2.4*i+.01*f
            r=1.35+.58*(i%5)
            q=T(r*sin(a),5.41+r*cos(a),.83)@Z(f*3+i)@S(k*(.12+.19*abs(sin(.16*f+i))))
            box(q,1,.21,.14,'ffff98');box(q,.21,1,.14,'ffff98')

def dance(f):
    parlor()
    look(f)
    t=phase(f,158,187)
    camera((0,5.32-.93*t,0),3.16+3.59*t+.28*sin(.1*f),-13+18*t,3-6*t,0,.69)
    return render()

@lru_cache(None)
def still():return dance(193)

def frame(f):
    if 115<=f<214:return dance(f)
    if 214<=f<282:
        im=dance(f)
        parlor()
        camera(*player(f,214,im,'UNICONE'))
        return render()
    if 282<=f<326:
        pic=still()
        parlor()
        camera(*post(f,282,pic,'JAX  /  UNICONE'))
        return render()
    parlor()
    if f<115:
        m,hand,loc=toss(f)
        laugh=phase(f,49,74)
        t=phase(f,21,47)
        if f<47:cone(T(*flight(f))@Z(180*t)@S(1.04),1)
        actor('a',m@T(0,.08*laugh*sin(f*.44),0),'laugh' if f>=20 else 'cool',sit=False,
              arm_pose={0:hand} if f<47 else None,turn=-13,nod=8*sin(.42*f),arms=(82+22*sin(f*.42),52-21*sin(f*.42)))
        impact=sin(pi*phase(f,47,60))
        h=actor('j',T(0,3.03-.28*impact,0),'smile' if f<20 else 'wow' if f<47 else 'shut' if f<54 else 'panic' if f<68 else 'sad',sit=False,
                nod=-16*sin(t*pi)+14*impact,arms=(31+75*impact,21+77*impact))
        if f>=47:horn(h)
        if 47<=f<79:sprinkle(T(0,5.74,.54),(f-47)/24)
        if f<21:camera((2.16,4.46,.24),7.78-1.27*phase(f,0,20),-7,4,0,.8)
        elif f<47:camera(flight(f)+[0,.44-1.33*t,0],3.39+.73*t,2,2,7*sin(t*pi),.69)
        elif f<81:camera((0,5.07,.26),3.74-.64*phase(f,47,81),6,0,0,.69)
        else:camera((4.02,4.32,-.38),4.73-.95*phase(f,81,115),-22,2,0,.66)
    elif f<446:
        k=phase(f,REVEAL,REVEAL+48)
        h=T(0,4.52+.43*sin(pi*phase(f,REVEAL+23,REVEAL+46)),0)@Y(5*k)@X(6-12*k)
        horn(h)
        for s in (-1,1):
            q=h@T(.82*s,.79,.18)@Z(-s*27)
            ball(q,.55,1.02,.35,'fffceb')
            ball(q@T(0,0,.115),.34,.68,.19,'ff7aab')
        if f>=REVEAL:confetti(f,REVEAL)
        camera(*stats(f,LOAD,REVEAL,screens(f)))
    else:
        t=phase(f,446,486)
        cheeks=phase(f,486,505)
        j=phase(f,551,591)
        m=T(4.02,3.026+.13*sin(.39*f)*j,-.38)
        h=actor('a',m,'wow' if f<486 else 'happy' if f<517 else 'panic',sit=False,
                nod=7-20*t+16*cheeks+3*sin(.27*f),arms=(40+85*t-75*j,34+93*t-60*j),out=(15,15))
        for i,hit in enumerate([500,518,536]):
            if f<hit-13:continue
            u=clamp((f-hit+13)/13)
            q=h@T((i-1)*.73,1.04-.16*abs(i-1)+5*(1-u*u),.34)@Z(180+(1-i)*-29)
            cone(q@T(0,-1.18,0),1)
            if 0<=f-hit<15:sprinkle(h@T((i-1)*.71,1,.38),(f-hit)/17,.66)
        if f>=551:
            look(f)
            camera((4.02-2.17*j,4.79-.85*j,0),4.49+4.54*j,0,1,0,.79)
        else:camera((4.02,4.83+.36*t,-.38),4.61+.27*cheeks,0,1,0,.74)
    return render()
