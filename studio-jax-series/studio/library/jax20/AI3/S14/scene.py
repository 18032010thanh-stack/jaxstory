"""One pass per lane. The rear axle has a direct drive and no reverse torque."""
from ..common.stagecraft import *

R=.305
START=-3.6
GOAL=2.35
DECK=2.55
LANE=1.36

def travel(f,fast=False,turns=3):
    # Work per turn calibrated to rolling loss for one wheel revolution.
    a=2.38 if fast else .625
    v0=6.08 if fast else sqrt(2*a*2*pi*R*turns)
    t=max(0,(f-(182 if fast else 463))/30)
    t=min(t,v0/a)
    d=v0*t-.5*a*t*t
    return dict(z=START+d,v=max(0,v0-a*t),spin=degrees(d/R),distance=d)

def course(g):
    f=g.f
    bench(g,0,DECK,.5,5.84,10.69,BLUE)
    for s in [-1,1]:
        m=T(s*LANE,DECK,0)
        g.box(m@T(0,.012,.49),2.58,.024,10.41,'d1ece9' if s<0 else 'ffe4bb')
        for i in range(21):
            g.box(m@T(-1.19,.032,-4.4+i*.49),.12,.014,.044,INK)
        for i in range(3):
            g.ring(m@T(0,.036,GOAL),1.11-.32*i,.035,[INK,RED,TEAL][i],36)
        g.drum(m@T(0,.047,GOAL),.21,.033,.21,RED)
        g.box(m@T(0,.032,START),2.46,.016,.064,MILK)
        g.box(m@T(0,.23,-4.6),1.05,.46,.25,INK)
        ready=(f>=170 if s>0 else f>=448)
        g.orb(m@T(0,.26,-4.46),.63,.31,.08,MINT if ready else GOLD)
        g.mark('target'+str(s),pos(m,0,.071,GOAL))
    g.box((0,DECK+.065,.52),.17,.13,10.4,INK)
    for j in range(48):
        g.box((0,DECK+.137,GOAL+.2*(j-33)),.16 if j%5==3 else .09,.015,.021,GOLD if j==33 else MILK)
    g.text(T(0,DECK-.48,5.862),3.91,.5,'CLOSEST WINS',INK)
    for s in [-1,1]:g.box((s*2.83,DECK+.089,.5),.08,.18,10.7,TEAL)

def vehicle(g,s,race,wind):
    f=g.f
    m=T(s*LANE,DECK+.032+R,race['z'])
    color=BLUE if s<0 else 'ed5251'
    g.box(m,.93,.25,1.52,color)
    for a in (-1,1):
        g.drum(m@T(0,0,a*.47)@Z(90),.1,1.3,.1,INK)
        for b in (-1,1):
            q=m@T(.57*b,0,.47*a)@X(race['spin'])@Z(90)
            g.drum(q,2*R,.19,2*R,INK)
            g.drum(q@T(0,-b*.101,0),.39,.028,.39,MILK)
            g.box(q@T(0,-b*.12,.08),.049,.018,.19,color)
    g.box(m@T(0,.144,.09),.81,.03,.94,INK)
    for b in [-1,1]:
        g.box(m@T(b*.425,.231,.09),.08,.21,.99,color)
        g.box(m@T(b*.28,.04,.767),.25,.12,.024,GOLD)
    g.box(m@T(0,.18,.67),.11,.075,.16,MILK)
    opened=(phase(f,6,24)-phase(f,421,445)) if s<0 else 0
    lid=m@T(0,.34,-.39)@X(-110*opened)@T(0,0,.48)
    g.box(lid,.89,.064,.96,color)
    g.box(lid@T(0,.039,0),.18,.014,.91,MILK)
    if s==1 or f<108:
        drawer=m@T(0,.233,.09)
        if s<0:
            p=track(f,(25,pos(drawer)),(56,(-1.36,3.86,-3.51)),(88,(2.63,3.85,-5.33)),(107,(3.8,3.64,-6)))
            g.state['tray']=p
            drawer=T(*p)
        g.box(drawer,.74,.13,.83,TEAL)
        for a in [-1,1]:g.drum(drawer@T(.17*a,.08,0)@X(90),.24,.67,.24,GOLD)
    if s<0:
        p=track(f,(288,(-3.97,2.88,-1.94)),(324,(-2.83,3.37,-3.2)),(351,pos(m,0,.23,-.53)))
        q=T(*p)@X(360*wind-race['spin'])
        g.drum(q@Z(90),.19,1.26,.19,'697288')
        g.drum(q@T(-.66,0,0)@Z(90),.36,.1,.36,GOLD)
        g.box(q@T(-.718,.086,0),.021,.15,.052,INK)
        g.box(m@T(-.47,.24,-.56),.14,.23,.06,GOLD)
        g.state.update(axle=p,cap=opened,empty=f>=56,grip=pos(q,-.75,0,0))
        if f>=351:
            for a in [-1,1]:g.rod(pos(m,.13*a,.261,.42),pos(q,.115*a,.083,0),.026,'ef8454')
        if f>=870:
            shell=m@T(0,.77+.99*(1-phase(f,870,917)),.02)
            g.state['shell_grip']=pos(shell,-.36,0,0)
            g.drum(shell@Z(90),.81,.63,.81,'eda45b')
            for a in [-1,1]:
                pts=[pos(shell,.33*a,.026*j*cos(j*.82),.026*j*sin(j*.82)) for j in range(15)]
                for p1,p2 in zip(pts,pts[1:]):g.rod(p1,p2,.037,'914834')
    g.mark('car'+str(s),pos(m,0,.41,0))

def build(f):
    g=Set(f)
    g.race=True
    g.overhead=f>=104
    workshop(g)
    course(g)
    bench(g,-4.05,DECK,-1.67,2.04,2,TEAL)
    g.box((-4.05,2.64,-1.67),1.86,.18,1.74,INK)
    g.box((-4.05,3.32,-2.48),1.88,1.39,.12,TEAL)
    g.text(T(-4.04,3.61,-2.405),1.76,.46,'3 TURNS',INK,GOLD)
    codeplate(g,T(-3.58,3.02,-2.4),.62)
    for i in range(3):g.ring(T(-4.71+i*.31,3.08,-2.4)@X(90),.113,.043,GOLD,14)
    wind=3*clip((f-353)/68)
    slow,fast=travel(f),travel(f,True)
    if f>=870:
        # Fresh heat, both cars back at the starting tape.
        slow,fast=travel(463+max(0,f-951)),travel(0,True)
        wind=3
    g.state.update(slow=slow,fast=fast,wind=wind,remaining=max(0,wind-slow['spin']/360))
    vehicle(g,-1,slow,wind)
    vehicle(g,1,fast,0)
    wheel=g.state['grip']
    if f<104:
        push(g,'a',-3.98,-4.92,(-5.55,-3.98),82,(-1.36,3,-3.6),load=15,lean=11,brace=22)
        feet=track(f,(0,(.14,-5.84)),(42,(.14,-5.16)),(98,(3.61,-5.65)))
        g.person('ziggy','b',feet,0,'cool' if f>54 else 'smile',g.state['tray'],{-1:g.state['tray']},step=walk(f,56,98))
    else:
        focus=(-1.36,3,-3.6) if f<123 else (3.63,4,1.12) if f<182 else (LANE,3,fast['z']) if f<267 else wheel if f<463 else (-LANE,3,slow['z'])
        feet=track(f,(104,(-5.55,-3.98)),(275,(-4.15,-4.43)),(351,stand((-2.11,3.12,-4.13),90,1)),
                   (462,stand((-2.11,3.12,-4.13),90,1)),(559,(-3.88,1.35)),(852,(-3.88,1.35)),(913,(-3.6,-3.64)))
        if 288<=f<351:feet=stand(wheel,90,1)
        if 870<=f<=918:feet=stand(g.state['shell_grip'],90,1)
        hand={1:wheel} if 288<=f<463 else {1:g.state['shell_grip']} if 870<=f<918 else {}
        g.person('jax','j',feet,90,'sad' if f<255 else 'wow' if f<311 else 'happy' if 603<f<713 else 'smile',focus,hand,
                 arms=(107,101) if 560<=f<705 else (6,6),step=walk(f,465,559)+walk(f,858,913))
        release=(2,3.12,START)
        launch=stand(release,-90,-1)
        g.person('ziggy','b',mix(launch,(4.14,-2.81 if f<463 else .26),phase(f,182,228)),-90,'laugh' if 480<f<529 else 'wow' if f>560 else 'cool',
                 focus,{-1:release} if f<182 else {},arms=(95,112) if 560<=f<705 else (6,6),lean=15 if f>916 else 0)
    away=2.96*phase(f,198,271)
    board=T(4.11+away,3.58+1.62*(phase(f,115,141)-phase(f,181,197)),3.78)
    g.person('referee','fan6',(4.36+away,2.32),-15,'smile',(-1,3,GOAL),{-1:pos(board,-1,0,0),1:pos(board,1,0,0)})
    g.box(board,2.73,1.81,.09,INK)
    g.text(board@T(0,.57,.06),2.57,.47,'1 TRY',INK,GOLD)
    for i in range(3):g.ring(board@T(0,-.22,.061)@X(90),.14+.17*i,.055,[RED,MILK,MILK][i],19)
    if 600<=f<870:
        g.person('ben','k',(-4.4,4.41),128,'wow' if f<702 else 'smile',(-.15,2.69,GOAL))
        if f>=705:insert(g,'WIND TEST',820,'ben','k')
    if 559<=f<705:
        for name in ('jax','ziggy'):
            for j,p in enumerate(g.people[name]['tips']):g.mark(name+str(j),p)
        g.mark('tick',(0,DECK+.156,GOAL))
    return g

def compose(frame,camera_id):
    finish(build(frame),__file__,camera_id)
