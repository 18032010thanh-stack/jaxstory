"""The Pillow Save. One room, one surprise seen twice."""
from episodes.ep08 import *
from episodes.ep08v2_clock import *

HOME=np.array([-2.97,2.68,-3.66])
LAND=np.array([-2.08,.49,-1.09])
HIT=618
MILLION=804

def striped_pillow(p,squash=1,roll=0,pitch=0):
    m=T(*p)@Z(roll)@X(pitch)@S(1+.21*(1-squash),squash,1)
    box(m,2.48,.54,1.76,'fef2db')
    box(m,2.29,.71,1.64,'fff4ed')
    for s in [-1,1]:
        for x,c in [(1.,'de344b'),(.83,'ef6d63')]:
            box(m@T(s*x,0,0),.11,.73,1.78,c)
    for i in (-1,0,1):
        box(m@T(i*.46,0,.89)@Z(45),.21,.21,.04,'ec3946')

def bed(f):
    m=T(-1.24,0,-4.73)
    box(m@T(0,1.16,0),7.09,1.88,3.24,'945638',OAK,2)
    box(m@T(0,2.07,0),7.22,.59,3.42,'fff4dd')
    box(m@T(-3.64,1.91,0),.27,3.81,3.34,'86452f',OAK,2)
    y=.032*sin(.13*f)
    box(T(.44,2.975+y,-4.59),3.52,1.4,3.33,'bb1730')
    for i,c in enumerate((MILK,PINE,MILK)):
        box(T(-1.24+.18*i,3+y,-4.59),.145,1.46,3.38,c)
    for i in range(5):
        box(T(-.48+.56*i,3+y,-2.881)@Z(45),.19,.19,.04,SUN)

def pillow_pose(f):
    # A short push, a ballistic drop off the duvet, then a skid across the rug.
    a=phase(f,578,592)
    b=clamp((f-592)/18)
    c=phase(f,610,617)
    bounce=phase(f,616,619)-1.19*phase(f,619,625)+.19*phase(f,625,635)
    scale=1-.48*bounce-.19*phase(f,626,644)
    p=HOME+[.31*a+.46*b+.12*c,.14*sin(a*pi)-2.19*b*b+.35*(scale-1),1.19*a+1.09*b+.29*c]
    return p,scale,-7*sin(pi*b),18*sin(pi*b)

def push_pose(f):
    # Rotate the left sleeve at the shoulder, following the top of the cushion.
    u=phase(f,578,592)
    rise=pulse(f,551,574,593,611)
    angle=87-66*rise
    body=T(-1.23-.51*rise,3.55+.87*rise+.034*sin(.14*f),-4.15-.33*rise+.65*u*rise)@Z(angle)
    shoulder=body@T(-1.5,.58,.03)@Z(-angle)
    hand=shoulder@Y(15)@X(-44-14*u-14*phase(f,592,603))@T(0,-.58,0)
    return body,hand

def kid(f,show_pillow=True):
    sleeping_face()
    awake=phase(f,330,352)-phase(f,368,381)+phase(f,553,574)-phase(f,594,612)
    sit=1-phase(f,47,82)+phase(f,665,698)
    m=T(-1.23-1.66*sit-.32*awake,3.55+.51*awake+.081*sit+.034*sin(f*.14),-4.15+.27*awake)@Z(87*(1-sit)-38*awake)
    e='sleep08'
    if sit>.44:e='sad' if f<662 else 'wow'
    if awake>.35:e='wow' if f<365 or f>548 else 'smile'
    arms={1:m@T(.18,-.33,-.25)}
    if 550<=f<621:
        m,h=push_pose(f)
        arms[0]=h
    if sit>.12:
        arms={i:arm(m,s,62+13*sit+3*sin(f*.12),36) for i,s in enumerate([-1,1])}
    actor('j',m,e,sit=sit,turn=13+15*awake-27*pulse(f,552,575,600,612),nod=3+12*sit+2*sin(.18*f),roll=3*awake,arm_pose=arms)
    if show_pillow and f<664:striped_pillow(*pillow_pose(f))
    if f<140 or 663<=f<715:
        lift=1-phase(f,28,69) if f<140 else phase(f,681,713)
        p=between(np.array([-3.57,2.54,-3.19]),np.array([-2.88,3.8,-2.57]),lift)
        if f>=663:
            phone(T(*p)@X(-76+73*lift)@Z(-14+14*lift),0,'Jax','live_load',1.08)
        else:viewer_phone(T(*p)@X(-76+73*lift)@Z(-14+14*lift),1.08,channel(f))

def night(f):
    bed(f)
    kid(f)
    if f<49:
        u=phase(f,6,46)
        camera((-2.88-.12*u,3.83+.62*u,-2.65-.48*u),1.54+2.55*u,1+8*u,6+16*u,0,.53)
    else:
        a=phase(f,49,93)
        jax_dad(T(1.35-2*a,3.06+.06*sin(.22*f),-1.65)@Y(-48),'sad',f,False,sit=False,leg=25*sin(.34*f)*(1-a),nod=26*a,arms=(15,34))
        camera((-2.48+.43*a,3.86-.22*a,-3.03),4.46+1.87*a,13-27*a,16,0,.56)

def see_star(f):
    u=phase(f,105,135)
    m=T(.62,3.026+.032*sin(.14*f),-.3)
    h=arm(m,1,44+51*u,21)
    a=arm(m,-1,63-16*u,12)
    jax_dad(m,'sad' if f<114 else 'wow' if f<127 else 'smile',f,False,sit=False,arm_pose={0:a,1:h},turn=-23+46*phase(f,106,119)-59*phase(f,122,138),nod=12-15*u)
    p=point(a,.35,-1,.45)
    viewer_phone(T(*p)@X(-9-36*u),1.02,channel(f))
    q=point(h,-.26,-1,.33)
    ginger(T(*q)@Z(8*u),.61)
    camera(between(p,np.array([.61,4.17,.72]),u),1.75+3.01*u,0,9-7*u,0,.58)

def fixed():
    camera((-.33,3.79,-.47),6.87,-4,12,0,.57)

def biscuit(f):
    m=T(.56,3.05+.045*sin(.16*f),-.22)
    small=f<283
    k=pulse(f,227,250,257,279) if small else pulse(f,283,318,324,343)
    hit=251 if small else 320
    radius=.42 if small else 1.04
    h=arm(m,-1,64+39*k,24+19*k)
    b=arm(m,1,23 if small else 60+34*k,12 if small else 24)
    jax_dad(m,'yum' if abs(f-hit)<5 else 'wow' if f>=hit else 'smile',f,True,f>=251,sit=False,
            arm_pose={0:h,1:b},nod=10-8*k+6*sin(f*.75)*pulse(f,hit,hit+2,hit+4,hit+9),turn=-35*phase(f,330,343))
    p=between(point(h,.21,-.91,.45) if small else np.array([.56,3.04,1.42]),point(m,0,1.35-radius*.62,1.27),k)
    ginger(T(*p)@Z(4 if small else 31*(1-k)+4*sin(.23*f)),radius,bite=int(f>=hit))
    crumbs(f-hit,p+[0,radius*.55,0])

def crumbs(dt,p):
    if not 0<=dt<22:return
    t=dt/30
    for i in range(14):
        a=i*4.22
        pos=p+[2.6*t*sin(a),t*(3*cos(a)-10*t),.1+t*(i%4)]
        if pos[1]>TOP:box(T(*pos)@Z(17*dt+42*i),.08,.09,.07,'d9803a' if i%3 else MILK)

def plate(f):
    return plate_pos(f+25)

def giant(f):
    rise=phase(f,416,455)
    peek=pulse(f,442,462,472,490)
    split=phase(f,495,504)
    z=phase(f,504,535)
    m=T(.42-1.54*peek-.43*split,3.06+.12*rise+.04*sin(.28*f),-.27-.29*rise)@Z(16*peek+8*split)@X(-8*rise)
    h={i:arm(m,s,33+72*rise-37*split+15*s*split,-12+9*split) for i,s in enumerate((-1,1))}
    jax_dad(m,'panic' if f>=494 else 'wow',f,True,True,arm_pose=h,sit=False,turn=-57*(1-phase(f,394,411))-27*peek,nod=4+9*rise)
    r=2.72
    # Hold the rim sideways then tip it upright. The inside seam breaks first.
    if f<416:return
    x=.34+.64*peek
    y=2.94+2.24*rise-.21*split-.45*(1-phase(f,410,424))
    for s in [-1,1]:
        c=np.array([x+s*.32*split,y,1.53])
        if s>0:
            c=between(c,np.array([-.35,4.88,1.61]),split)
            c+=np.array([1.32*z,-.01*z,1.12*z])
        else:c+=np.array([-1.5*split,-.76*split,.45*split])
        ginger(T(*c)@X(-87*(1-rise))@Z(-s*(6*split+44*z)),r,s,int(f>=495))
    crumbs(f-495,np.array([.4,4.57,1.86]))

def stage(f):
    bed(f)
    kid(f)
    p,angle=plate(f)
    if f<283:sweets(T(*p))
    else:cookie_plate(T(*p)@Z(angle))
    if f<227:
        mt=T(.57,3.03-1.22*(1-phase(f,181,199)),-.22)
        shush('d',f+61,mt,pulse(f,192,205,215,225))
    elif f<343:biscuit(f)
    else:giant(f)
    if f<495:fixed()
    else:
        a=phase(f,495,514)
        camera(between(np.array([.4,4.,1.4]),p+[.31,.46,.0],a),5.68-2.1*a,3,11,0,.59)

def catch(f):
    p,angle=plate(f)
    m,h,grip=catcher(f+25)
    jax_mom(m,'wow' if f<555 else 'smile',sit=False,arm_pose={0:h},nod=22-16*phase(f,547,564),arms=(0,65))
    cookie_plate(T(*p)@Z(angle))
    k=phase(f,545,564)
    camera(p+[.36+.36*k,.39+.76*k,0],3.59+1.18*k,6,10-5*k,0,.57)

def stumble(f):
    u=phase(f,565,607)
    fall=clamp((f-596)/22)
    cushion=pillow_pose(f)
    recoil=pulse(f,618,626,626,636)
    height=3.04+.136*sin((f-565)*.35)*(1-fall)+.18*recoil
    h=cushion[0][1]+.357*cushion[1]+1.02
    m=T(-.52-1.56*u,(1-fall**2)*height+fall**2*h,-.43-.66*u)@Z(13*sin((f-565)*.15)*(1-fall)+7*recoil)@X(-15*u+21*fall-6*recoil)
    return m,fall

def fall_scene(f,review=False):
    bed(f)
    kid(f)
    m,fall=stumble(f)
    lift=phase(f,603,618)
    rest=phase(f,620,644)
    arms=tuple(86+56*sin(.31*f+s)*(1-lift)+34*lift-87*rest for s in (-1,1))
    jax_dad(m,'panic' if f<618 else 'shut' if f<626 else 'wow',f,True,True,
        sit=lift,nod=-12+46*rest-28*phase(f,647,662),turn=11-48*phase(f,644,662),arms=arms,out=(58-44*rest,69-47*rest),leg=32*sin(.35*f)*(1-lift))
    if f<605 and not review:
        ginger(T(1.2,2.64,1.8)@X(-90),1.29,1,1)
        fixed()
    elif review:
        camera((-3.09,3.46,-3.44),4.17,-45,22,0,.48)
    else:
        a=phase(f,605,618)
        b=phase(f,637,662)
        camera((-2.14,2.6-.48*a+.41*b,-1.12),5.69-.61*a-.53*b,-51+19*b,8+4*a,2*sin(pi*a),.56)

def morning(f):
    bed(f)
    kid(f,False)
    u=phase(f,667,710)
    camera((-2.83,3.05+1.12*u,-3.52),4.13-.47*u,22-20*u,24-21*u,0,.57)

def million(f):
    t=phase(f,LOAD,CLICK-2)
    k=phase(f,MILLION-9,MILLION+22)
    a=sin(pi*phase(f,808,834))
    m=T(0,3.03+.43*a,0)
    p=hero_hold(m,63+5*t+1.44*sin(.14*f)-15*k,'sad' if f<774 else 'wow' if f<809 else 'laugh',-6*k,6-12*k,screens(f))
    if f>=MILLION:confetti(f,MILLION)
    camera(point(p,0,.08-.36*t+.82*k,0),2.58-.74*t+2.31*k,-4+4*t,0,0,.69)

def replay(f):
    # Rephotograph the same push in slow motion. The phone shows the off-axis view.
    source=round(570+33*phase(f,839,899))
    christmas_room(source,False)
    fall_scene(source,True)
    clip=render()
    page=Image.new('RGB',(540,1030),'#182333')
    page.paste(Image.fromarray(clip).resize((540,960)),(0,37))
    d=ImageDraw.Draw(page)
    d.rounded_rectangle((20,49,248,114),23,fill='#c8253d')
    d.text((134,81),'REPLAY',font=font(41),fill='white',anchor='mm')
    d.rectangle((27,995,27+int(486*(source-565)/45),1005),fill='#ff4759')
    christmas_room(f,False)
    u=phase(f,882,915)
    m=T(0,3.05+.044*sin(f*.17),0)
    h=arm(m,-1,70-21*u,36)
    p=T(*(point(h,.5,-1,.67)+[-.41*u,.025-.53*u,.43]))@Z(-4*u)
    jax_dad(m,'wow',f,True,True,sit=False,arm_pose={0:h},nod=19-16*u,turn=-6-38*phase(f,899,919))
    viewer_phone(p,1.34,screen_frame(page,'second_look'))
    ease_in=phase(f,838,853)
    camera(between(point(p,0,.05,.07),np.array([-.31,3.35,.61]),u),1.77-.34*ease_in+3.38*u,3*u,3*u,0,.66)

def return_pose(f):
    m=T(-1.25-1.09*phase(f,934,974),3.64+.044*sin(.18*f),-3.65)@Y(6)
    u=phase(f,943,966)
    hand=arm(m,-1,84-40*u,25-12*u)
    pos=between(point(hand,.66,-1,.42)+[.95*(1-phase(f,927,952)),.15,0],HOME,u)
    return m,hand,pos

def return_it(f):
    bed(f)
    m,h,pos=return_pose(f)
    striped_pillow(pos,1,-12*(1-phase(f,936,966)),61*(1-phase(f,936,966)))
    a=pulse(f,958,979,983,996)
    quiet=pulse(f,982,997,1008,1015)
    r=arm(m,1,48+28*a+69*quiet,6+3*a+53*quiet)
    actor('j',m,'smile' if f<1005 else 'wink',turn=16,nod=18*(1-phase(f,934,961))-7*a,sit=True,arm_pose={0:h,1:r})
    dad=T(.82-.81*a,3.03+.04*sin(.22*f),-1.73-.29*a)@Y(-34)
    head=jax_dad(dad,'wow' if f<993 else 'happy',f,True,False,sit=False,nod=9+13*a,turn=-12)
    dt=max(0,f-981)/30
    if dt<.48:
        ball(T(*(point(head,.07,-.73,.84)+[-2.6*dt,-12*dt**2,dt])),.27,.22,.22,'b65c18')
    if f<960:
        u=phase(f,921,957)
        camera((-3.68+1.33*u,2.76+1.48*u,-3.92+.86*u),2.42+2.6*u,10,31-22*u,0,.57)
    else:camera((-.92,4.46,-2.43),5.15+.48*phase(f,984,1013),9,5,0,.52)

def frame(f):
    if 838<=f<921:replay(f)
    else:
        christmas_room(f,139<=f<343 or 387<=f<605 or f>=1014)
        if f<94:night(f)
        elif f<139:see_star(f)
        elif f<181:start_cam(f+47)
        elif 343<=f<387:
            bed(f)
            kid(f)
            camera((-2.72,3.99,-3.72),3.57-.59*phase(f,344,375),8,19,0,.53)
        elif f<534:stage(f)
        elif f<565:catch(f)
        elif f<663:fall_scene(f)
        elif f<715:morning(f)
        elif f<838:million(f)
        elif f<1014:return_it(f)
        elif f<1052:final_break(f-33)
        else:together(f-30)
    return cv2.LUT(render(),tone(round(phase(f,647,696)*100)))
