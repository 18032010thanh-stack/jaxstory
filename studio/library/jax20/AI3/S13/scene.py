"""Adjacent cutaway stages. Two one-way graphic buses, neither samples a screen."""
from ..common.stagecraft import *

def signals(f):
    return dict(aperture=phase(f,378,416)-phase(f,584,599),
                move=phase(f,471,553),rain=phase(f,557,585),drop=phase(f,261,285),
                fan=phase(f,796,829),wind=phase(f,844,882),
                monitor='YARD_CAMERA',porch='STUDIO_CAMERA',replay=('STUDIO_416','YARD_581'))

def panel(g,m,w,h,c):
    g.box(m,w+.22,h+.22,.18,c)
    q=m@T(0,0,.11)
    g.box(q,w,h,.04,INK)
    return q@T(0,0,.032)

def studio_signal(g,m,a,fan):
    # A graphic proxy of the wide studio camera, including the obstructed chart.
    g.box(m,3.6,2,.04,'5d5498')
    g.box(m@T(-.76,.21,.035),1.51,1.06,.02,SKY)
    for x,c,hair in [(-.77,GOLD,'fe70a9'),(.56,BLUE,'ffd54c')]:
        q=m@T(x,-.46,.062)
        g.box(q,.59,.87,.04,c)
        g.box(q@T(0,.63,0),.49,.47,.04,'ffd1ac')
        g.box(q@T(0,.86,.015),.55,.16,.04,hair)
        for s in (-1,1):g.box(q@T(.1*s,.65,.034),.043,.062,.014,INK)
    if g.f>=53:g.text(m@T(-.75,-.05,.115),1.37,.62,'GO!',RED)
    if fan:
        for i in range(7):g.box(m@T(.93,-.21,.12)@Z((i-3)*21*fan)@T(0,.32,0),.18,.64,.021,MILK if i%2 else RED)
    elif g.f>=323:
        g.box(m@T(.98,.08,.1),.05,1.32,.04,MILK)
        g.orb(m@T(.98,.56,.14),.17+1.39*a,.79-.31*a,.05,'24ead2')
        g.box(m@T(1.25,-.55,.13),.54,.49,.03,MILK)
    g.orb(m@T(-1.61,.85,.068),.13,.13,.045,RED)

def yard_signal(g,m,move,drop):
    g.box(m,3.6,2,.04,SKY)
    g.box(m@T(0,-.7,.03),3.59,.58,.02,'bc815b')
    g.box(m@T(-1.1,.71,.05),1.37,.23,.02,TEAL)
    for i in range(3):
        g.box(m@T(.14+i*.53-1.6*move,-.16,.063),.41,.62,.03,MILK)
        g.orb(m@T(.14+i*.53-1.6*move,-.14,.09),.31,.3,.04,[RED,TEAL,GOLD][i])
    if drop:g.orb(m@T(.91,.89-.39*drop,.108),.19,.29,.068,BLUE)

def studio_layout(g):
    g.box((-6,4,-6),12,8,.2,'433675','map.wall')
    for i in range(9):g.box((-11.6+1.35*i,7.39,-5.87),1.28,.11,.07,'ee83bc')
    g.box((-7.9,4.1,-5.83),4.9,3.9,.12,SKY)
    for i in range(4):g.orb((-8.7+i*.66,4.6-.3*i,-5.68),1.6,1.27,.15,'65c68a')
    g.orb((-9.41,5.28,-5.54),.8,.8,.12,GOLD)
    for a in (-1,1):g.box(T(-7,.024,-3.16)@Y(a*46),1.57,.035,.15,GOLD)
    bench(g,-4.8,2.6,-.1,4.64,1.32,TEAL)
    g.box((-7.72,3.89,5.75),1.35,1,.8,INK,'camera')
    g.drum(T(-7.72,3.89,5.13)@X(90),.74,.7,.74,'36465d')
    g.orb((-7.72,4.5,5.69),.24,.22,.22,RED)
    for i in range(3):g.rod((-7.72,3.4,5.75),pos(T(-7.72,0,5.75)@Y(i*120),0,0,1.2),.064,INK)

def studio(g,d):
    f=g.f
    studio_layout(g)
    q=panel(g,T(-2,3.3,2.7)@Y(-128)@S(.77),3.6,2,TEAL)
    yard_signal(g,q,d['move'],d['drop'])
    g.rod((-2,0,2.7),(-2,3.24,2.7),.084,INK)
    g.text(T(-2,3.31,2.84),1.5,.42,'YARD IN',TEAL)
    board=track(f,(0,(-10,1.7,.41)),(76,(-8.21,4.24,-1.52)))
    g.box(board,3.23,2.07,.13,RED,'placard')
    g.text(T(*board)@T(0,0,.078),3.05,1.47,'GO!',RED)
    mic=track(f,(0,(-6.74,4.2,.4)),(66,(-8.09,4.4,.42)))
    g.rod((-11.4,6,-1.65),mic,.056,INK)
    g.orb(mic,.46,.33,.44,INK)
    if f<68:push(g,'b',-7,-3.16,(-4.55,-1.98),20,(-4,2.6,-.74),retreat=(-7.23,-.65),load=20,lean=7,brace=57)
    else:
        feet=track(f,(68,(-4.55,-1.98)),(301,(-4.55,-1.98)),(369,(-3.65,-2.42)))
        g.person('jax','j',feet,10*phase(f,290,370),'sad' if f<165 else 'wow' if f<322 else 'smile' if f<566 else 'happy',
                 (-2,3.3,2.7) if f<303 else (-1.85,4,-1) if f<411 else (-6,3.89,5.1),
                 {-1:(-6,2.6,-.74)} if f<290 else {1:track(f,(302,(-3.05,3.07,-.49)),(368,(-1.9,3.59,-1.13)))},
                 step=walk(f,301,369))
        g.person('ziggy','b',(-7.23,-.65),-6,'panic' if f>872 else 'cool',(-7.72,3.89,5.13),
                 arms=(20,54))
        if f>=780:
            hat=T(-7.23-7*d['wind'],5.94+3*d['wind'],-.65)@Z(121*d['wind'])
            g.drum(hat,2.09,.15,1.9,TEAL)
            g.drum(hat@T(0,.26,0),1.49,.47,1.41,MINT)
    g.person('mimi','a',(-10.83+.96*phase(f,19,70),1.48-4.61*phase(f,19,70)),15,'smile' if f<77 else 'laugh',mic,
             {1:board,-1:(-10.7,5.5,-1.4)})
    grip=track(f,(0,(-3.05,3.07,-.49)),(303,(-3.05,3.07,-.49)),(368,(-1.9,3.59,-1.13)))
    a=d['aperture']
    if f<780:
        if f<304:g.drum((-3.05,2.84,-.49),.29,.48,.27,TEAL)
        g.rod(grip,grip+vec((0,2.8,0)),.071,INK)
        crown=T(*grip)@T(0,2.84,0)
        for i in range(14):
            m=crown@Y(i*360/14)
            tip=pos(m,0,-1.87+1.29*a,.25+1.64*a)
            g.rod(pos(m),tip,.046,MILK)
            for j in range(5):
                t=(j+.5)/5
                w=(.25+1.64*a)*t
                h=1.87-1.29*a
                g.box(m@T(0,-t*h,w)@X(degrees(atan2(h,.25+1.64*a))),.46*w+.1,.1,.43,
                      '1fd9bf' if i%2 else '109ba1')
        g.mark('canopy',pos(crown,0,-.28,1.08))
    else:
        for i in range(11):
            g.box(T(*grip)@Z((i-5)*14*d['fan'])@T(0,.87,0),.41,1.72,.06,RED if i%2 else MILK)
    g.box((-2.89,3.26,-.21),1.14,1.32,.07,MILK)
    g.orb((-2.89,3.29,-.15),.77,.68,.06,RED)
    g.mark('jax',pos(g.people['jax']['h'],0,0,.73))
    g.state.update(studio_grip=grip,board=board)

def yard_layout(g):
    g.box((6,4,-6),12,8,.16,'a4c9dc')
    g.box((8.4,7,-2),7.1,.34,7.5,TEAL)
    for x in (5.04,11.6):g.box((x,3.45,-4),.25,6.9,.27,INK,'awning'+str(x))
    for z in (-4,-2,0):g.box((8.46,6.73,z),6.7,.1,.15,MILK)
    bench(g,2.69,2.32,2.41,4.31,1.47,'8a5438')
    bench(g,8.52,2.32,-.19,4.31,1.47,'8a5438')

def yard(g,d):
    f=g.f
    yard_layout(g)
    q=panel(g,T(7.15,4.68,-2.91)@Y(-19)@S(1.32),3.6,2,GOLD)
    g.box((7.15,5.91,-3.05),.16,2,.19,INK)
    studio_signal(g,q,d['aperture'],d['fan'])
    g.mark('tv',pos(q,.98,.56,.21))
    g.mark('tv_left',pos(q,-1.8,0,.06))
    g.mark('tv_right',pos(q,1.8,0,.06))
    g.box((1.04,4,-1.8),.89,.82,.68,INK)
    g.rod((1.04,0,-1.8),(1.04,4,-1.8),.085,INK)
    g.drum(T(1.04,4,-1.32)@X(90),.59,.38,.59,TEAL)
    if d['drop']:g.orb((1.12,4.22-.27*d['drop'],-1.09),.14,.23,.105,SKY)
    for i in range(3):
        u=phase(f,465+7*i,534+8*i)
        p=mix((1.33+1.34*i,2.96,2.42),(7.15+1.34*i,2.96,-.19),u)
        p[1]+=.46*sin(pi*u)
        g.box(p,1.09,1.28,.063,MILK)
        g.orb(p+vec((0,0,.05)),.75,.81,.045,[GOLD,RED,TEAL][i])
    for i in range(2):
        x,z=mix((2.17+3.55*i,4.12),(7.8+3.4*i,1.64),d['move'])
        watch=165+i*55<=f<451 or f>=780
        g.person('artist'+str(i),['fan0','fan4'][i],(x,z),145 if watch else 179,
            'wow' if 424<f<481 else 'smile',(7.15,4.7,-2.91) if watch else (x,8,1) if f<473 else (x,2.96,z-1.7),
            k=.83,step=walk(f,471,553),arms=(148,147) if f>845+i*7 else (149,22) if 443<f<473 else (65,65))
        if f>=780:g.drum((x,4.89,z),1.93,.23,1.68,[RED,TEAL][i])
    g.mark('watcher',pos(g.people['artist0']['h']))
    if 557<=f<780:
        for i in range(23):
            x=.78+(i*1.37)%3.9
            y=((13.81*i-.33*f)%5.5)
            if i==0:y=max(0,4.3-.4*(f-557))
            if y>.1:g.rod((x,2.32+y,2.35),(x-.03,2.65+y,2.35),.022,SKY)
            elif i%3==0:g.ring(T(x,2.34,2.35),.16,.024,SKY,9)
        g.orb((2.53,2.334,2.41),1.62*d['rain']+.01,.023,.51,'658ca1')

def build(f):
    g=Set(f)
    d=signals(f)
    g.state.update(d)
    room(g,'393550','211f37','58536c')
    g.box((0,11.64,-1),43,.22,29,'292841')
    g.box((6,.011,1),12,.02,15,'bdaca0')
    studio(g,d)
    yard(g,d)
    if 600<=f<780:
        bench(g,0,2.68,7,8,1.69,INK)
        for i in range(15):
            g.box((-3.2+.42*i,2.75,7.44),.3,.13,.28,[RED,TEAL,MINT][i%3])
        for s in [-1,1]:
            m=panel(g,T(1.96*s,3.94,6.73),3.6,2,GOLD if s<0 else TEAL)
            if s<0:studio_signal(g,m,1,0)
            else:yard_signal(g,m,1,1)
        g.person('ben','k',(4.68,7.13),-69,'happy',(0,3.94,6.73),{-1:(3.12,2.81,7.44)})
        g.text(T(0,2.21,7.86),4.1,.56,'JAX / WEATHER',INK)
        if f>=697:insert(g,'ART CLUB',756,'art club','fan0')
    return g

def compose(frame,camera_id):
    finish(build(frame),__file__,camera_id)
