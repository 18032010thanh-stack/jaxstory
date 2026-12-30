"""When You Control the Freeze Game. School theater, orbital cutaway and second round."""
from episodes.pov import *
from episodes import ep10v2_clock as clock
from episodes.ep10v2_clock import CLICK,REVEAL
from library.jax20.sets import backdrop

def paddle(m):
    box(m@T(0,-1,0),.22,1.35,.1,'f5cb8a')
    for a in (0,45):
        box(m@Z(a),2.04,.86,.14,'fff7ca')
        box(m@Z(a),.86,2.04,.14,'fff7ca')
        box(m@Z(a),1.9,.79,.15,'e61a39')
        box(m@Z(a),.79,1.9,.15,'e61a39')
    label(m@T(0,0,.082),'STOP',1.65,.55,'e61a39','ffffff')

def floor_sign(f):
    v=u(f,3,36)
    x=.27+1.43*v-3.15*t(f,360,376)
    y=2.11*(1-v)+5.74*v*(1-v)+.09+.24*sin(pi*u(f,36,44))
    return T(x,y,1.65+.84*v)@X(-90*t(f,6,36))@Z(-350*t(f,4,36)+90*t(f,360,376))

def push(f):
    j,m,h=fall(f)
    s=len(engine.queue)
    r=sin(pi*u(f,0,24))
    person('j',j,'shut' if f<5 or 21<=f<26 else 'panic' if f<21 else 'sad',
           turn=15+38*t(f,25,51),nod=-8*r+10*t(f,32,51),
           arm_pose={0:brace_arm(j,f),1:arm(j,1,77+56*r+24*t(f,32,54)-93*t(f,74,89),8+19*r)})
    for i,q in zip([1,3],legs(j,f)):
        record_limb(q)
        replace_part(s+i,q)
    if f<45:
        person('a',m,'cool' if f<16 else 'laugh',turn=-22,nod=13+6*sin(.32*f),arm_pose={0:h},arms=(10,27))
    else:
        person('a',pose(5.56,-2.6,-42),'laugh',arms=(99-64*t(f,76,85),23),nod=14+9*sin(f*.43),turn=-9)
    paddle(floor_sign(f))
    if f<45:
        v=t(f,1,32)
        lens(camera,(.94-1.89*v,3.35-1.26*v,.43),10.7-2*v,6-18*v,8+9*v,4*sin(.83*f)*exp(-.13*f))
    else:
        v=t(f,46,55)
        m=T(2.65-.45*v,3.07+.095*v+.064*sin(f*.61)*t(f,57,69),1.06+.82*v)@Y(-12)
        k=len(engine.queue)
        person('b',m,'laugh',turn=-42,nod=14,arms=(82+42*sin(f*.43),55-44*sin(f*.43)),out=(25,36))
        leg=m@T(-.5,-1,0)@X(-49+34*v)@T(0,-1,0)
        replace_part(k+1,leg)
        record_limb(leg)
        if f<67:lens(camera,(1.62,.48,2.65),3.65-.45*t(f,45,66),-16+16*v,47+13*v)
        else:lens(camera,(1.04-1.43*t(f,67,90),2.89,.47),13.9-3.2*t(f,67,90),19-15*t(f,67,90),10)
    if f<45:
        box(T(2.6,1.19,3.7),.08,2.38,.11,INK)
        box(T(2.6,2.73,3.7),.64,1.17,.1,INK)
        lit(T(2.6,3.1,3.77),.14,.14,.05,'ff3356')

def exchange(f):
    v=t(f,135,158)
    step=sin(2*pi*u(f,135,157))
    sit=1-t(f,114,135)
    j=pose(-2.99+2.99*v,.53+1.1*v,69-75*t(f,133,154),step,sit)
    n=pose(2.85,1.5,-67)
    test=pulse(f,111,116,122,128)
    part=pulse(f,100,105,119,121)+t(f,126,132)
    wave=sin(.49*f)*part
    person('n',n,expression(pulse(f,92,97,100,107),.64,-1),turn=-18,nod=9*sit,leg=32*wave,arms=(109-52*wave,55+62*wave),out=(21,31))
    person('j',j,'sad' if f<95 else expression(test,t(f,122,130),1-v),turn=12-37*t(f,129,141)+31*t(f,143,157),nod=-11*sit+3*step,arms=(9+31*step,78*sit-33*step),sit=sit,leg=32*step)
    if f<99:lens(camera,(2.84,4.34,1.49),3.35-.49*t(f,90,99),-53,2)
    elif f<110:lens(camera,(-.06,3.32,1),8.8-.5*t(f,99,110),-6,7)
    elif f<120:lens(camera,(-2.99,3.11+.3*t(f,114,120),.53),2.6-.5*t(f,110,120),54,-7)
    elif f<135:lens(camera,(2.85,3.31,1.5),5.4+.7*t(f,120,135),-38,5)
    else:lens(camera,(-.52+.6*v,3.01+.6*v,1.13),9.2-4.7*v,20-28*v,8-13*v)

def orbit_stage(f):
    space(f)
    cyl(T(0,-.27,0),39,.5,39,'121328')
    for r in [2.9,3.05,7.6,12.9,18]:
        hoop(X(90),r,.06,'ffa525')
    for i in range(24):
        m=Y(i*15)@T(0,0,18.65)
        box(m@T(0,4,0),1.4,8,.65,'282342')
        lit(m@T(0,5,.4),.21,10,.13,'ffc451')
        lit(m@T(0,8.4,0)@Z(45),.57,.57,.76,'fffad2')
    planet=T(1,11,-14)@Z(-18)
    if f>=232:draw('gasgiant',planet@Y(4*min(f-181,61))@S(7.93),'ffffff','jasper',0,False)
    for i in ((9,9.3,10.3,10.48,12) if f>=232 else ()):
        hoop(planet@X(77),i,.14 if i!=9 else .46,'ffcb72')
    h=person('j',pose(0,0,0),expression(1,t(f,243,261),.4),nod=-6+5*t(f,235,260),turn=-7+14*t(f,225,255),arms=(8,12),out=(11,14))
    if f<232:
        for row in range(3):
            for i in range(4):
                w=['a','b','n','lead_f','lead_m'][(i+row*2)%5]
                g=min(f,192+row*12+i)
                step=sin(.33*g+i+row)
                m=pose((i-1.5)*4.9,5.8+row*4.3,180+(i-1.5)*18,step)
                person(w,m,'wow' if g<f else 'happy',leg=32*step,arms=(86+57*step,78-69*step),out=(27,20),roll=12*step)
        r=1+.38*(f-181)
        for d in (0,-.43,-.66):hoop(T(0,.36,0)@X(90),r+d,.19 if not d else .055,'fff5b0')
        a=u(f,181,232)
        lens(camera,(0,2.51,5.3),10+8*a,154+47*a,22+40*a,-9+15*a,.83)
    else:
        q=t(f,234,269)
        lens(camera,(0,5.53-.98*q,0),10.56-8.02*q,-16+27*q,-18+9*q,-6+7*q)
    confetti(f,208)

def kick_pose(f):
    m=pose(-.4,0,57)
    if f<370:m=pose(.94-1.34*t(f,356,370),.52*(1-t(f,356,370)),57*t(f,356,370))
    v=t(f,365,381)
    leg=m@T(.5,-1,0)@Z(-32*pulse(f,357,363,364,371))@X(-129*v)@T(0,-1,0)
    return m,leg,pt(leg,0,-.75,0)

def encore(f):
    v=t(f,356,376)
    m,leg,tip=kick_pose(f)
    k=len(engine.queue)
    person('b',m,'happy' if f<378 else 'panic',arms=(30+11*v,51+72*v),out=(39,52),turn=-26-29*t(f,382,399),nod=16*t(f,385,403))
    replace_part(k+3,leg)
    record_limb(leg)
    j=pose(-4.87,.65,44)
    person('j',j,expression(t(f,369,375),1,1),turn=19,nod=23*t(f,396,411))
    paddle(floor_sign(f))
    if f<370:lens(camera,(-2,2.16,1.24),10.1-.56*v,0,21)
    elif f<379:lens(camera,(-4.87,4.54,.65),2.36-.32*u(f,370,379),42-8*u(f,370,379),-7)
    else:
        a=t(f,379,390)
        root=T(tip[0]+1.58+1.25*(1-a),2.14,tip[2])@Y(-90)
        q=root@X(-90+19*(1-a))@T(0,-.58,0)
        # Plant a crouched support with the outside hand directly under the raised foot.
        base=root@T(-1.5,-.58,0)
        person('a',base,'wow' if f<391 else 'shut',arm_pose={1:q},sit=1,nod=-31,turn=14)
        lens(camera,(.53-1.55*t(f,397,420),2.67,.16),9.4+3*t(f,397,420),-6+14*t(f,379,420),9)
@lru_cache(None)
def still():
    orbit_stage(255)
    return Image.fromarray(render()).crop((0,500,1080,1380)).resize((460,375))

def phone_tap(f):return tap_record(f,281)

def frame(f):
    poster=still() if 270<=f<292 else None
    reset()
    if 181<=f<270:
        orbit_stage(f)
        return grade(render(),.8)
    backdrop('S08')
    for side in (-1,1):box(T(17*side,7,0),.25,18,36,'432140')
    label(T(0,7.5,-5.45),'FREEZE DANCE',13,1.85,'191735','ffce5d')
    if f<90:push(f)
    elif f<160:exchange(f)
    elif f<181:
        v=t(f,166,176)
        person('j',pose(0,1.63,-6),expression(v,0,.9-v),turn=5,roll=-6*v)
        lens(camera,(0,4.57,1.63),2.93-.96*t(f,160,180),6-9*v,0,-4*v)
    elif f<356:display(camera,f,clock,281,poster,'FREEZE DANCE','NEXT   /   ROUND 2')
    else:encore(f)
    return render()
