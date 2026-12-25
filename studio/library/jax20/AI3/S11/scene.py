"""Side court. Positive X attacks the board, the service aisle is behind it."""
from ..common.stagecraft import *

def flight(f):
    if f<120:
        return track(f,(0,(-1,4.06,2.6)),(39,(.77,6.77,0)),(53,(-.16,7,.12)),
                     (83,(-2,.37,1.4)),(102,(-3,1.31,2)),(119,(-4,.37,2)))
    if f<501:
        return track(f,(120,(-5.1,1.88,.1)),(215,(-4.4,2.36,.1)),(270,(-4.4,1.96,.1)),
                     (445,(-2,1.94,0)),(480,(-2,1.94,0)),(501,(-1.92,2.89,0)))
    if f<=537:
        t=(f-501)/36
        return vec((-1.92+4.28*t,2.89+1.61*t+4.3*t*(1-t),0))
    if f<=564:
        t=(f-537)/12
        return vec((2.36-.69*t,4.5-.72*t-.13*t*t,0))
    return track(f,(564,(.8075,2.22,0)),(578,(.39,.32,0)),(589,(.06,.91,0)),(602,(-.3,.32,0)))

def hoop(g):
    f=g.f
    drop=phase(f,392,449)
    y=6.4-2.75*drop
    pin=phase(f,375,390)-phase(f,452,467)
    locked=f<375 or f>=467
    g.box((3.45,4,-.18),.45,8,.54,INK,'mast')
    g.box((3.45,.16,0),1.8,.32,2.3,TEAL)
    for yy,c in [(3.65,MINT),(6.4,GOLD)]:
        g.box((3.45,yy,-.18),.53,.17,.62,c)
        g.text(T(3.58,yy,.16),1.07,.29,'KIDS' if yy<5 else 'OPEN',TEAL if yy<5 else INK)
    g.box((3.08,y+.4,0),.77,1.44,.39,TEAL)
    g.box((2.79,y+.84,0),.22,2.38,3.43,MILK,'backboard')
    for a in [-1,1]:
        g.box((2.665,y+.85,a*.65),.034,1.16,.11,RED)
        g.box((2.665,y+.85+.53*a,0),.034,.1,1.34,RED)
    g.ring(T(1.67,y,0),.88,.105,RED)
    g.box((2.62,y,0),.16,.12,.31,RED)
    for i in range(12):
        m=T(1.67,y,0)@Y(i*30)
        for a in [-1,1]:
            g.rod(pos(m,0,0,.87),pos(m,.14*a,-.83,.58),.018,MILK)
    # Cable linkage lets the operator stay on the ground at both heights.
    handle=(3.72,3.36,-1.28-.39*pin)
    g.rod((3.45,y,-.46),(3.72,3.36,-.92),.05,INK)
    g.box((3.72,3.36,-1.03-.39*pin),.17,.18,.7,GOLD)
    g.box(handle,.46,.53,.22,MINT if locked else RED)
    g.box((3.45,y,-.35-.24*pin),.23,.22,.72,GOLD)
    g.text(T(3.58,2.85,.16),1.32,.45,'LOCK' if locked else 'WAIT',TEAL if locked else RED)
    g.mark('lock',(3.58,2.85,.17))
    g.mark('rim',(1.67,y,0))
    g.state.update(height=y,locked=locked,pin=pin,handle=handle)
    for i in range(17):
        g.box((-.6+i*.38,4.2,-4.55),.022,8.4,.022,'7894b1')
    for i in range(22):g.box((2.44,.38*i,-4.55),6.1,.022,.022,'7894b1')
    for x in [-.65,5.5]:g.box((x,4.2,-4.55),.13,8.4,.13,INK)
    g.box((-3.32,.013,0),.1,.023,4,GOLD)
    g.box((-6.25,.012,0),.09,.021,4,MILK)

def whale(g,p):
    m=T(*p)@Z(8)
    g.orb(m,1.86,1.2,1.16,'28bcdc')
    g.orb(m@T(0,-.27,.22),1.59,.68,1,MILK)
    for s in (-1,1):
        g.orb(m@T(.94,.31,.19*s)@Z(34*s),.62,.28,.47,BLUE)
        g.orb(m@T(.19,-.11,.57*s)@Z(-24),.69,.34,.18,BLUE)
    g.orb(m@T(-.49,.15,.5),.17,.18,.12,INK)
    g.orb(m@T(-.51,.19,.555),.05,.05,.04,MILK)

def build(f):
    g=Set(f)
    room(g,'78b4e1','28609a','cfab77')
    for z in (-5,-2,2,5):g.box((0,.01,z),25,.012,.064,MILK)
    g.ring(T(0,.02,0),4.2,.031,TEAL,50)
    hoop(g)
    b=flight(f)
    g.orb(b,.64,.64,.64,'fc782a')
    for a in (0,90):g.ring(T(*b)@Z(f*5)@X(a),.319,.022,'763521',16)
    g.mark('ball',b)
    g.state['ball']=b
    g.box((-5,1.67,-2.4),.16,3.34,.21,INK)
    g.text(T(-5,3.59,-2.28),1.5,.72,'0' if f<552 else '1',INK,GOLD)
    sg=T(-3.77,3.46,-2.24)@X(180*(1-phase(f,301,336)))
    g.box(sg,2,1.28,.1,INK)
    for i,h in enumerate((.37,.78)):
        q=sg@T(i-.5,-.42,.06)
        g.box(q@T(.23,h/2,0),.069,h,.04,MILK)
        g.box(q@T(0,h,.02),.56,.085,.08,GOLD if i else MINT)
        g.orb(q@T(-.12,h-.18,.016),.19,.19,.06,MILK)
    g.box((-3.77,1.49,-2.24),.12,2.98,.14,INK)
    if f<120:
        m=push(g,'b',-2.5,.76,(-1.96,2.16),-28,b,{1:b} if f<8 else None,load=17,lean=10,brace=94)
        g.person('mimi','a',(-5.13,-3.79),0,'laugh' if f>50 else 'smile',(-5,3.59,-2.28),
                 {1:pos(sg),-1:(-5,3.59,-2.28)})
    else:
        feet=track(f,(120,(-1.96,2.16)),(192,(-2.31,-.68)),(310,(-2.36,-.78)),
                   (395,(-2.38,-2.83)),(485,(-2.63,-3.02)),(810,(-2.63,-3.02)),(882,(-1,-1)))
        look=(-2,3.12,2.2) if f<192 else b if f<300 or 501<=f<810 else g.state['handle'] if f<461 else (2.68,4.5,0) if f<501 else (1,3,1)
        hands={-1:pos(sg)} if 297<=f<346 else {1:look} if 346<=f<501 else {}
        m=g.person('jax','j',feet,8 if f<347 else 45 if f<882 else 12,
                   'sad' if f<290 else 'happy' if 558<f<610 or f>920 else 'smile',
                   look,hands,step=walk(f,310,395)+walk(f,810,882))
    badge=m@T(.47,.28,.541)
    g.text(badge,.97,.34,'GUIDE',TEAL)
    codeplate(g,badge@T(0,-.45,0),.52)
    if f>=120:
        foot=track(f,(120,(-5.99,.1)),(215,(-5.29,.1)),(270,(-5.29,.1)),(445,(-2.89,0)),
                   (810,(-2.89,0)),(847,(-.23,.1)),(904,(6,1)),(948,(1.55,.35)))
        prize=track(f,(810,(2.6,3,-1.9)),(849,(.43,2.35,.28)),(904,(6,2.37,1)),(945,(.41,3.73,-.3)))
        focus=b if f<175 or 501<=f<810 else prize if f>=810 else (1.67,g.state['height'],0)
        grips={s:b+vec((0,-.09,-s*.33)) for s in (-1,1)} if f<=501 else {1:prize} if f>840 else {}
        if f<=501:
            dx=sqrt(max(.001,(1.58*.63)**2-(.945-.33)**2-(b[1]-.09-3.58*.63)**2))
            foot=(b[0]-dx,b[2])
        elif f<528:foot=mix((-2.49,0),foot,phase(f,501,528))
        if f>=841:
            grips={s:prize+vec((.02,-.17,-s*.5)) for s in (-1,1)}
            if f>=904:grips={-1:prize+vec((.38,-.51,0))}
            g.state['whale']=prize
        g.person('child','fan9',foot,90 if f<904 else -56,'wow' if f<250 else 'happy' if f>556 else 'smile',
                 focus,grips,.63,walk(f,275,445)+walk(f,848,904),arms=(119,119) if f<548 else (5,5))
        g.mark('child',pos(g.people['child']['h'],0,0,.69))
        if f>=810:
            g.state['whale']=prize
            whale(g,prize)
        if f>=450 and not 628<=f<802:
            g.person('mother','m',(-5.9,3.2),111,'smile',focus,arms=(82,87))
            g.box((-4.49,3.45,2.72),.21,1.64,.97,INK)
    grip=g.state['handle'] if f<810 else prize+vec((.6,0,-.19)) if f<850 else (1.03,2.35,.09)
    g.person('attendant','fan6',stand(grip,0,-1),0,'smile',grip if f<470 else b,
             {-1:grip} if 369<=f<477 or 810<=f<850 else {})
    if 628<=f<802:
        insert(g,'BANK SHOT' if f<710 else 'DRILL 02',764,'mother','m')
        if 671<=f<740:
            touch=phase(f,672,705)-phase(f,712,739)
            tip=(-.23-.66*(1-touch),3.53,8.195+.23*(1-touch))
            g.rod((-1.2,3.06,8.48),tip,.085,'ffd1ac')
    return g

def compose(frame,camera_id):
    finish(build(frame),__file__,camera_id)
