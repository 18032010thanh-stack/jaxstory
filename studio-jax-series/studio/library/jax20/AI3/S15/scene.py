"""Demo, unused stock and paid practice portions have separate object identities."""
from ..common.stagecraft import *

TOP=2.47
DEMO='D00'
BATCH=('P01','P02','P03','P04','P05','P06')

def inventory(f):
    sold=sum(f>=a for a in (459,748,803,847,881,897))
    return dict(demo=DEMO,stock=BATCH[sold:],served=BATCH[:sold],
                tagged=f>=172,washed=f>=354,open=phase(f,365,391),
                glaze=phase(f,26,55),guard=phase(f,280,301),paid=sold>0)

def bag(g,p,c,tilt=0):
    m=T(*p)@X(tilt)@Z(-10)
    g.drum(m@T(0,.093,0),.089,.19,.089,INK)
    for i in range(6):
        r=.146+i*.067
        g.drum(m@T(0,.22+.091*i,0),r,.1,r,c)
    g.orb(m@T(0,.78,0),.45,.26,.37,c)
    g.drum(m@T(0,.91,0),.18,.13,.18,GOLD)
    g.orb(m@T(0,1.02,0),.44,.19,.32,c)
    return pos(m,0,.61,0)

def blank(g,m,r):
    g.drum(m@T(0,.03,0),r*2.16,.06,r*2.16,MILK)
    g.drum(m@T(0,.23,0),r*2,.35,r*2,'c77539')
    g.drum(m@T(0,.41,0),r*2.02,.11,r*2.02,'ffdfae')
    for i in range(12):g.orb(m@Y(i*30)@T(0,.47,r*.9),r*.32,.112,r*.32,MILK)

def glazing(g,m,w,h,d,c):
    # Opaque studio shader. Leave the optical aperture clear, mark edges and glints.
    for s in (-1,1):
        for t in (-1,1):
            g.box(m@T(s*w/2,h/2,t*d/2),.053,h,.053,c)
            g.box(m@T(0,(s+1)*h/2,t*d/2),w,.054,.054,c)
            g.box(m@T(t*w/2,(s+1)*h/2,0),.045,.045,max(.04,d),c)
        g.box(m@T(.37*w+.09*s,.74*h,d/2)@Z(-27),.04,.32+.12*s,.041,'cef8ff')

def decorate(g,d):
    f=g.f
    x,y,z=track(f,(0,(-4.99,TOP,-.26)),(37,(-3.77,TOP,-.26)),(125,(-3.77,TOP,-.26)),
                (146,(-3.16,TOP+.24,-.26)),(170,(-2.03,TOP,0)))
    m=T(x,y,z)
    g.box(m@T(0,.051,0),2.36,.102,2.27,MILK)
    lid=m@T(0,.1,-1.13)@X(-96*d['open'])@T(0,0,1.13)
    glazing(g,lid,2.32,1.54,2.24,'6fadb8')
    g.solid('demo.lid.top',lid@T(0,1.54,0),(2.32,.044,2.24))
    if d['tagged']:
        g.box(m@T(0,.32,1.18),1.98,.57,.06,INK)
        g.text(m@T(0,.32,1.22),1.91,.51,'DEMO',RED)
        g.mark('label',pos(m,0,.32,1.25))
    blank(g,m@T(0,.106,0),1.01)
    u=d['glaze']
    snout=m@T(-.25*u,.71,.08+.19*u)@Y(-8*u)
    g.orb(snout,1.31+.45*u,.34,.85,'4bbd6d')
    g.orb(snout@T(0,-.018,.293),1.24+.37*u,.21,.34,'6e2841')
    g.orb(snout@T(0,-.104,.222),1.32+.31*u,.128,.53,'65db77')
    for s in [-1,1]:
        g.orb(snout@T(.58,.193,.23*s),.41,.41,.41,'74cb48')
        if f>=431:
            g.orb(snout@T(.56,.286,.23*s+.143),.255,.27,.21,MILK)
            g.orb(snout@T(.55,.291,.23*s+.235),.114,.15,.067,INK)
    pts=[pos(snout,-.62+i*.17,.03+.033*(-1)**i,.45-.09*((i-4)/4)**2) for i in range(9)]
    for i,p in enumerate(pts):
        t=phase(f,391+6*i,397+6*i)
        if t:g.orb(p,.118,.233*t,.111,MILK)
    tip=pts[min(8,max(0,(f-391)//6))]
    if 391<=f<455:
        hold=bag(g,tip+vec((0,.06,0)),MILK,-65)
        g.state['staffGrip']=hold
    if 215<=f<280:
        n=min(8,(f-215)//6)
        path=[pos(lid,-.78+.18*i,.82+.19*(i%2),1.156) for i in range(n+1)]
        for a,b in zip(path,path[1:]):g.rod(a,b,.031,'d7f4f8')
        g.state['trace']=path[-1]
    tab=pos(lid,-1.27,.22,-.98)
    g.orb(tab,.28,.26,.19,TEAL)
    g.state.update(sample=pos(m),mouth=pos(snout),lidGrip=tab)
    g.mark('snout',pos(snout,0,.07,.48))

def stall(g,d):
    f=g.f
    room(g,'efd8af','96503b','dbcab5')
    bench(g,-.35,TOP,0,13.4,2.95,TEAL)
    for x in [-6.7,5.98]:
        g.box((x,5,-1.19),.16,5.05,.21,TEAL,'kiosk'+str(x))
    for i in range(19):
        x=-6.84+i*.72
        c=[RED,'ffebc6'][i%2]
        g.box(T(x,7.48,.07)@X(12),.72,.14,3.63,c)
        g.orb((x,7.06,1.83),.74,.53,.18,c)
        if i%2:g.orb((x,6.61+.05*sin(f/14+i),1.52),.19,.23,.2,'fff6cb')
    g.box((.2,6.16,-1.26),6.31,1,.1,TEAL)
    g.text(T(.2,6.16,-1.19),6.21,.94,'ICING CLUB',TEAL)
    g.box((-2.52,TOP+.074,-.29),.14,.148*(1-phase(f,121,134))+.002,2.36,TEAL)
    if f>=170:g.box((-2.06,TOP-.008,.05),2.92,.016,2.52,'79bcb6')
    h=2.41*d['guard']
    g.box((-1.2,.355,2.49),3.9,.71,1.97,TEAL)
    g.box((1.61,.146,3.99),2.87,.292,1.15,TEAL)
    if h:
        glazing(g,T(-2.03,TOP,1.47),3.17,h,.042,'5bb9cd')
        g.solid('glass',T(-2.03,TOP+h/2,1.47),(3.17,h,.065))
    bench(g,1.24,2.05,2.46,2.78,1.74,RED)
    bench(g,-8.84,2.42,-4.51,2.65,1.82,TEAL)
    g.asset('bowl',T(-8.31,2.42,-4.19)@S(2.59),False)
    g.rod((-9.28,2.42,-4.48),(-9.28,3.71,-4.48),.085,INK)
    g.rod((-9.28,3.71,-4.48),(-8.31,3.71,-4.48),.085,INK)
    if 306<=f<354:g.rod((-8.31,3.71,-4.48),(-8.31,2.72,-4.48),.048,SKY)
    g.box((3.83,TOP+.055,-.1),3.48,.11,2.18,'7090aa')
    for i,sku in enumerate(BATCH):
        if sku in d['stock']:blank(g,T(2.72+1.09*(i%3),TOP+.11,-.61+i//3),.465)
    g.box((.78,TOP+.69,.07),1.53,1.38,1.35,TEAL)
    g.box((.78,TOP+1.388,.07),.91,.026,.14,INK)
    g.text(T(.78,TOP+.65,.761),1.42,.47,'FUND',INK,GOLD)
    codeplate(g,T(.78,TOP+1.99,.06),1.08)
    g.rod((.78,TOP+1.38,.06),(.78,TOP+1.74,.06),.088,INK)
    if 788<=f<846:
        g.drum(T(.78,4.61-1.11*phase(f,788,843),.07)@X(90),.49,.07,.49,GOLD)
    if d['paid'] and f<901:
        m=T(*track(f,(459,(2.72,TOP+.11,-.61)),(476,(2.78,TOP+.73,1.26)),(486,(2.0,TOP+.65,2.4)),(493,(1.3,2.05,2.4))))
        # Dedicated clean peel passes through the open service bay to the right.
        if f<493:
            q=m@T(0,-.046,0)
            g.box(q,1.14,.085,1.15,'84aac1')
            grasp=vec((2.6,3.25,-.54))
            g.rod(pos(q,.4,0,-.49),grasp,.064,TEAL)
            g.state['peel']=grasp
        blank(g,m,.52)
        pts=[pos(m,.315*cos(i*pi/8),.492,.315*sin(i*pi/8)) for i in range(16)]
        for i in range(16):
            if f>=498+4*i:g.rod(pts[i-1],pts[i],.047,'8345b6')
        if f>564:
            for a in (-1,1):g.orb(m@T(a*.136,.518,.026),.127,.09,.155,INK)
        tip=pts[min(15,max(0,(f-498)//4))]
        if 493<=f<=578:g.state['childGrip']=bag(g,tip+vec((0,.05,0)),'ca98fd',59)
        g.mark('new',pos(m,0,.53,0))
    if f<493:bag(g,(2.22,2.05,2.31),'ca98fd')
    if f>=901:
        for i in range(6):
            q=T(-3.23+1.02*i,1.77,1.56)@Z(5*cos(i*5))
            g.box(q,.92,1.09,.05,MILK)
            g.orb(q@T(0,.06,.05),.76,.71,.04,[TEAL,RED,GOLD,'9b5ddb'][i%4])
            for a in range(i%3+1):
                g.orb(q@T((a-i%3/2)*.22,.16,.096),.133,.168,.04,INK)
            g.box(q@T(0,-.092,.092),.415,.075,.03,MILK)

def build(f):
    g=Set(f)
    d=inventory(f)
    g.state.update(d)
    stall(g,d)
    decorate(g,d)
    p=g.state['sample']
    if f<110:
        push(g,'b',-4.98,-3.82,(-4.98,-2.03),0,p,load=24,lean=9,brace=72)
        sign=T(6.89,3.61,1.37+1.34*phase(f,31,79))
        g.person('mimi','a',(7.35,1.12),-18,'laugh' if f>82 else 'smile',(4,3.5,5),{-1:pos(sign)})
        g.box(sign,3.34,1.16,.12,RED)
        g.text(sign@T(0,0,.074),3.12,.77,'BEST CAKES',RED)
    else:
        grip=(p+vec((0,.39,-.95)) if f<190 else (-8.31,3.04,-4.2) if 305<=f<355 else
              g.state['lidGrip'] if 361<=f<391 else g.state.get('staffGrip'))
        feet=track(f,(110,(-4.98,-2.03)),(179,(-3.61,-2.02)),(270,(-3.61,-2.02)),
                   (309,(-6.81,-2.73)),(349,(-6.81,-2.73)),(387,(-3.73,-1.85)),
                   (449,(-2.38,-1.83)),(490,(1.11,-1.96)),(597,(-2.4,-1.88)))
        washing=304<=f<356
        if 'peel' in g.state:grip=g.state['peel']
        lean=11*(phase(f,355,382)-phase(f,454,473))
        if 124<=f<=180 or 361<=f<455 or 'peel' in g.state:
            # Compensate for forward inclination before solving the rigid shoulder.
            x,y,z=grip
            y+=3.58*(1-cos(radians(lean)))
            z-=3.58*sin(radians(lean))
            feet=stand((x,y,z),0)
        g.person('jax','j',feet,180 if washing else 0,'sad' if f<244 else 'wow' if f<310 else 'happy' if f>569 else 'smile',
                 grip if grip is not None else g.state.get('trace',(1.25,2.58,2.46)),
                 {1:grip} if grip is not None else {},lean=lean,step=walk(f,270,309)+walk(f,349,387)+walk(f,455,490))
    if 188<=f<910:
        grip=g.state.get('trace',g.state.get('childGrip'))
        feet=track(f,(188,(-1.68,5.58)),(214,(-1.68,2.31)),(267,(-1.63,2.31)),
                   (289,(-1.89,4.19)),(489,(2.09,3.67)),(578,(1.94,3.67)),(883,(2.18,4.28)))
        lift=.71*(phase(f,188,214)-phase(f,267,289))+.292*phase(f,421,488)
        if grip is not None:
            feet=stand(vec(grip)-vec((0,lift,0)),180,k=.647)
        root=T(feet[0],lift,feet[1])@Y(180)@S(.647)@T(0,3,0)
        g.person('child','fan9',feet,180,'wow' if f<435 else 'happy' if f>564 else 'smile',
                 grip if grip is not None else p if f<493 else (1.3,2.58,2.4),
                 {1:grip} if grip is not None else {},.647,walk(f,267,289)+walk(f,324,489),root=root)
        if 500<=f<600:g.mark('child',pos(g.people['child']['h'],0,0,.62))
    for i in range(2):
        u=phase(f,59+11*i,128+11*i)-phase(f,503+14*i,595+14*i)
        g.person('guest'+str(i),['fan2','fan7'][i],(4.96+i*3.4+4.61*u,5.49),177,'smile',
                 (7,4,3) if u>.5 else p,k=.81,step=walk(f,503,595))
    if 600<=f<900:
        if f<659:
            g.person('mother','m',(.11,5.55),180,'wow',(.78,4.46,.06),arms=(92,92))
            g.box((.34,3.89,3.99),1.13,2.19,.11,INK)
        else:
            insert(g,'DRAGON' if f>=701 else 'PATTERNS',772,'mother','m',-.09)
            if 671<=f<728:
                u=phase(f,671,698)-phase(f,701,727)
                g.rod((-1.15,3.49,8.52),(-.29-.77*(1-u),3.53,8.195+.18*(1-u)),.085,'ffd1ac')
    return g

def compose(frame,camera_id):
    finish(build(frame),__file__,camera_id)
