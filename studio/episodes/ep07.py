"""Mute Me. Two springs, one DJ and a troublesome last hit."""
from library.shorts import *
from episodes.ep07_clock import *

def pulse(f,hit,interval=7):
    return 1-phase(abs(f-hit),0,interval)

def note(f,s):
    return max(pulse(f,k,7) for k,side in NOTES if s==side)

def sabotage(f):
    return max(pulse(f,k,11) for k in [27,660])

def electricity(f):
    return max(pulse(f,k,9) for k in KICKS) if f>=137 else .68+.31*sin(.38*f) if f<27 else 0

def stage_set(f):
    e=electricity(f)
    box(T(0,4,-5.85),40,28,.42,'261646')
    box(T(0,-.095,0),37,.17,32,'282450')
    for i in range(-8,9):
        box(T(i*1.64,0,1),.034,.03,15,'aa42e9','',1,False)
        box(T(0,0,i*1.64),27,.03,.034,'4645b9','',1,False)
        h=1.21+(.63+e*2.7)*(.5+.5*sin(i*2.371+.37*f))
        q=T(.74*i,3.16,-5.47)
        box(q,.49,7.76,.117,'17142f')
        box(q@T(0,0,.12),.235,h,.065,('fa4c95' if i%2 else '31eaff') if f<27 or f>=137 else '52295f','',1,False)
    for side in [-1,1]:
        for j in [0,1]:
            x=side*(5.38+3.34*j)
            m=T(x,3.14,-3.25)@Y(-side*13)
            box(m,3.21,6.38,1.56,'0c102c')
            box(m@T(0,0,.795),3.04,6.14,.08,'302849')
            for y in [-1.31,1.46]:
                q=m@T(0,y,.85)@X(90)
                for i,(r,c) in enumerate([(2.72,'080f24'),(2.56,'ff4795' if side>0 else '34ecff'),(2.34,'0d1326'),(2.09,'403753'),(1.86,'191831'),(.86,'090d21'),(.61,'fbba33')]):
                    if i in (1,6) and 27<=f<137:c='493a5b'
                    draw('cyl',q@T(0,.023*i+.13*e*(i>=4),0)@S(r,.146,r),c,'',1 if i==1 else 0)
            for s in [-1,1]:box(m@T(s*1.54,0,.84),.036,5.99,.062,'7967ab')
        for j in range(4):
            light=T(6.47*side,7.75+.48*j,-4.1)@Z(10*side)
            box(light,8,.123,.097,'fb508c' if j%2 else '68e4ff','',1,False)
    word='ON AIR' if f<27 or 194<=f<654 else 'MUTED' if f<194 else 'ON AIR'
    lit_sign(T(0,6.62,-4.87),5.12,1.02,word,'e02054' if word=='MUTED' else '6221be')

def hand_y(angle):
    return 3.61-1.58*cos(radians(angle))-.49*sin(radians(angle))

def console(f):
    box(T(0,.891,1.28),6.19,1.782,2.27,'181733')
    box(T(0,1.89,1.28),6.47,.239,2.43,'352955')
    for y in [.12,1.73]:
        box(T(0,y,2.448),6.1,.091,.06,'51e1fa','',1)
    for s,c in [(-1,'ffbd18'),(1,'ff224b')]:
        a=note(f,s)
        b=sabotage(f) if s>0 else 0
        top=min(2.52,hand_y(98-40*a),hand_y(115-57*b))
        q=T(s*1.5,0,1.15)
        cyl(q@T(0,2.071,0),1.76,.175,1.76,'080a24')
        cyl(q@T(0,2.166,0),1.58,.08,1.58,'fffdd2' if max(a,b)>.79 else c)
        cyl(q@T(0,top-.162,0),1.39,.324,1.39,c)
        for i in range(6):
            box(T(s*(2.75+.119*(i%2)),2.058,.45+(i//2)*.49),.089,.081,.25,'87eaff','',1)
        for j in range(6):
            h=.15+.975*electricity(f)*(.57+.43*sin(f*.43+j*1.9))
            box(T(s*(1.53+j*.25),.41+h*.5,2.439),.168,h,.061,c,'',1)
    lit_sign(T(0,.99,2.464),2.49,.73,'MUTE' if f<27 or 611<=f<660 else 'MUTED' if f<194 else 'JAX FM',
             'd82346' if f<194 or 611<=f<660 else '7134cb')
    for j in range(4):cyl(T(0,2.14,.48+j*.43),.236,.28,.236,'feeab1' if j%2 else '5c72f6')

def rival(f):
    # A fixed shoulder reaches the red pad from the right, also on the reprise.
    a=sabotage(f)
    travel=phase(f,68,99) if f<600 else 1-phase(f,611,641)
    m=T(3.69+6.58*travel,3.03+.166*abs(sin(f*.59))*sin(pi*travel),.24)
    hand=arm(m,-1,115-57*a,-36)
    return m,hand,travel

def streamers(h,t):
    for s in [-1,1]:
        for i in range(23):
            u=i/22
            a=u*pi*2.11
            x=.12+u*.99+.196*sin(a)
            y=-.345+.211*sin(1.22*a)-.13*u
            q=h@T(s*x*t,y,.69+.184*t)@Z(22*s*cos(a))@Y(-9*s)
            box(q,.164*t,.153*t,.097,'ffb516' if i%5<3 else 'ff6930')
    ball(h@T(0,-.35,.773),.344*t,.21*t,.189,'ffbd18')

def ziggy(f):
    m,hand,travel=rival(f)
    shocked=f>=665
    m=m@Z((7*sin(.37*f) if shocked else 0))
    act=phase(f,39,56) if f<610 else phase(f,663,682)
    laugh=sin(.49*f)*act
    h=actor('b',m,'panic' if shocked and f<695 else 'laugh' if f>=37 and f<610 or f>=695 else 'cool',
            sit=False,nod=15-17*act+6*laugh,turn=-19+14*act,leg=44*sin(f*.6)*sin(pi*travel),
            arm_pose={0:hand} if f<42 or 610<=f<666 else None,
            arms=(52+57*act+35*laugh,47+85*act-31*laugh),out=(11,8))
    if f>=666:streamers(h,pop((f-665)/11))
    if 660<=f<693:
        burst=phase(f,660,678)
        sprinkle(T(1.5+2.22*burst,2.4+2.22*burst,1.21),(f-660)/22,1.2)

def dj(f):
    active=phase(f,160,198)
    k=electricity(f)
    m=T(0,3.03,0)
    arms={}
    for i,s in enumerate((-1,1)):
        a=note(f,s)
        if f<121 or 611<=f<687:
            arms[i]=arm(m,s,47+13*sin(.22*f+s),-16 if s>0 else 6)
        else:
            arms[i]=arm(m,s,98-40*a)
    face='wow' if 24<=f<60 or 138<=f<180 or 611<=f<687 else 'sad' if 60<=f<138 else 'cool' if f>=200 and f<383 else 'happy'
    actor('j',m,face,sit=False,arm_pose=arms,nod=4+16*phase(f,53,90)-18*phase(f,138,159)+active*11*k,
          turn=26*phase(f,20,45)-48*phase(f,80,125)+22*phase(f,139,151)+9*sin(.13*f)*active,
          roll=active*8*sin(pi*(f-195)/15),tear=.75*phase(f,71,109)*(1-phase(f,126,143)))

def live(f):
    stage_set(f)
    console(f)
    dj(f)
    t=phase(f,244,300)
    camera((0,3.08+.57*t,.55),6.54+1.68*t-.32*electricity(f),17-33*t+5*sin(.058*f),12-12*t,0,.84)
    return render()

@lru_cache(None)
def cover():return live(270)

def frame(f):
    if 244<=f<320:return live(f)
    if 383<=f<447:
        video=live(f)
        stage_set(f)
        camera(*player(f,383,video,'JAX FM'))
        return render()
    if 447<=f<491:
        pic=cover()
        stage_set(f)
        camera(*post(f,447,pic,'JAX  /  MUTE ME'))
        return render()
    stage_set(f)
    if 320<=f<383:
        k=phase(f,321,358)
        for j,(who,x) in enumerate([('n',-3.71),('k',3.71),('c',0)]):
            beat=(f-315-j*2)*pi/15
            lift=abs(sin(beat))
            m=T(x,3.032+.68*lift,-.79 if x else .19)@Z(8*sin(beat))@Y(-x*4)
            actor(who,m,'laugh',sit=False,nod=12*lift,arms=(105+51*sin(beat),106-51*sin(beat)),leg=34*sin(beat),out=(-15,-15))
        camera((0,.87+2.66*k,0),3.52+7.2*k,8-12*k,-5+10*k,0,1.11)
    elif 491<=f<611:
        if f>=REVEAL:confetti(f,REVEAL)
        camera(*stats(f,LOAD,REVEAL,screens(f)))
    else:
        console(f)
        dj(f)
        if f<99 or f>=611:ziggy(f)
        if f<24:camera((1.74,3.33,.71),7.66-1.33*phase(f,0,24),-10,11,0,.81)
        elif f<47:camera((1.5,2.27,1.36),3.96-.72*phase(f,24,47),-12,27,0,.77)
        elif f<89:camera((2.31,4.17,.31),6.93+.75*phase(f,58,89),-6,3,0,.83)
        elif f<127:camera((0,4.6,.1),4.25-1.29*phase(f,89,127),4,5,0,.67)
        elif f<158:camera((-1.5,2.42,1.2),3.46-.51*phase(f,127,158),6,33,0,.71)
        elif f<194:
            t=phase(f,158,194)
            camera((1.5-1.5*t,2.33+2.05*t,1.19-.94*t),3.82+.26*t,7,25-23*t,0,.69)
        elif f<244:camera((0,2.29,1.21),6.19-.45*phase(f,194,242),0,64-33*phase(f,194,244),0,.84)
        elif f<654:camera((7.26-5.39*phase(f,611,644),3.53,.31),8.56-1.22*phase(f,611,653),-8,4,0,.83)
        elif f<693:
            k=phase(f,657,677)
            camera((1.57+2.12*k,2.29+2.23*k,1.12-.66*k),3.95+.32*k,4,26-26*k,0,.73)
        else:
            k=phase(f,693,730)
            camera((3.69-2.19*k,4.42-1.08*k,.51),4.04+4.64*k,-5*k,2,0,.73)
    return render()
