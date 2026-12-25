"""One start mark, two turns. Positive Z is down-track."""
from ..common.core import *
from ..common.social import PHONE,phone,layout
CAM={
 'line':cam((-4.65, 3.03, 2.1),16.7,12,17,'Locked both trials. The starter is left of the painted lane.',0.52),
 'reverse':cam((-3.5,3.6,2),16.5,77,3,'Control looking across the near sprinter.'),
 'aid':cam((-.4,4,0),5.5,-38,6,'On request, see the aid and pointing hand.'),
 'phone':PHONE}
PREVIEW=(470,'line')
HIT=815
LANE=-2.35
POST=(-5.3,5.85)

def state(f):
    late=f>=840
    start=944 if late else 462
    signal=phase(f,start,start+19)
    go=start+20
    run=phase(f,go,go+65)
    dip=phase(f,start-48,start-32)*(1-phase(f,start-32,start-17))
    runner,holder=('j','k') if late else ('k','j')
    people={}
    waiting=phase(f,0,22)*(1-phase(f,125,152)) if f<300 else phase(f,370 if not late else 840,start-50)*(1-phase(f,go,go+19))
    ask=phase(f,152,173)*(1-phase(f,218,248))
    reach=phase(f,181,204)
    athlete=pose(runner,0,-.8+17*run,-26,'smile' if run==0 else 'happy',
                 arms=(ask*(148-61*reach)+waiting*32+walk(f,go,go+66,4),waiting*11-walk(f,go,go+66,4)),
                 out=(ask*(36-45*reach),0),leg=walk(f,go,go+66,4),tilt=waiting*26,y=3-.21*waiting)
    people[runner]=athlete
    stop=phase(f,236,260)*(1-phase(f,332,361))
    hand=key(f,(45,155),(80,27),(224,27),(261,160),(357,160),(402,155)) if f<420 else 155-128*signal
    coach=pose('m',-10,5.9,20,'wow' if stop>.3 else 'smile',(hand,131),(-16,22),turn=26)
    people['coach']=coach
    if f<36:
        people['j'],people['b']=push(f,'b',-5.3,5.85,1)
    elif f<329:
        x,z=key(f,(35,(-7.54,6.53)),(125,(-7,6.45)),(214,(-5.3,5.85)),(313,(-5.3,5.85)))
        people['j']=look(pose('j',x,z,88,'sad' if f<151 else 'wow',arms=(0,70*phase(f,283,329)),
                               leg=walk(f,125,214,4)),pt(head(athlete)))
    else:
        people[holder]=pose(holder,*POST,128,'happy' if go<f else 'smile',
                            (6,155-128*signal),(0,-11),turn=10,nod=15*dip)
    if f<344:
        people['a']=pose('a',-5.3,9.5,174,'cool',(107,109),(23,26),nod=4)
        if 36<=f<103: people['b']=pose('b',-3.1,7.7,-43,'cool',leg=walk(f,36,103))
    # Handover cut. Rolled crossbar near face, then open outside lane.
    owner='j' if f<17 else 'a' if f<329 else holder
    wrap=phase(f,18,51)*(1-phase(f,318,355))
    grip=palm(people[owner],1)
    axis=Z(89*wrap+(1-wrap)*signal*139)
    pivot=T(*grip)@axis
    target=pt(pivot,-.88*(1-wrap),1.56,0)
    look(athlete,pt(head(people['j'])) if 131<f<180 else target if f<go+4 else (0,4,25))
    athlete['nod']+=15*dip
    for i,w in enumerate(('d','n')):
        r=phase(f,79,147) if f<248 else 1-phase(f,248,351) if f<352 else run
        people[w]=pose(w,5.15+i*5.1,-.8+21*r,180 if 248<f<351 else 0,'happy' if r>.03 else 'smile',
                       arms=(27+35*sin(f*.27)*min(1,r*9),23-35*sin(f*.27)*min(1,r*9)),
                       leg=walk(f,79,147,4)+walk(f,248,351,5)+walk(f,go,go+66,4),tilt=14*waiting)
    return dict(people=people,holder=owner,runner=runner,grip=grip,pole=pivot,target=target,wrap=wrap,
                drop=signal,coach_drop=signal,launch=go,ui=layout(f,HIT,'d',29) if 742<=f<840 else None)

def field(g,f):
    g.box(T(4,-.18,4),55,.3,75,'539865')
    # Keep the sight line open between Ben's start mark and Jax's flag.
    for i in range(4):
        g.box(T(1,1.07+i*.98,-11-i*1.45),36,1.84,1.47,steel)
        for j in range(24):
            g.box(T(j*1.46-16,2.01+i*.98,-10.8-i*1.45),1.28,.26,1.12,'6382a3' if j%6 else cream)
    g.box(T(0,6.66,-15.4),43,1.47,.24,ink)
    g.plaque(T(-2,6.66,-15.24),13,1.26,'ATHLETICS   /   TRACK  01',ink,gold)
    g.box(T(10,-.1,4),32,.2,65,'b74b3b')
    for i in range(6):
        x=LANE+i*5.1
        g.box(T(x,.018,3),.12,.028,63,cream)
        g.plaque(T(x+2.5,.033,2.8)@X(-90),1.4,2,str(i+1),'9b4036')
        for z in (-6,-1,6,11): g.box(T(x+.32,.015,z),.57,.02,.11,gold)
    g.box(T(10,.022,0),24.7,.025,.19,cream)
    for x in (-16,22):
        for z in range(-19,23,6):
            g.box(T(x,4,z),.25,8,.25,steel)
            for dz in (-3,3): g.bar((x,6.1,z),(x,8,z+dz),.19,cream)
        g.box(T(x,8.1,1),7,.29,49,ink)
        for i in range(4): g.box(T(x+(1 if x<0 else -1)*(2-i),.35+i*.54,1),1.1,.71,49,steel)
    g.desk(-10,2.5,5,2.69,2)
    g.drink(-11.3,2.69,2.3)
    g.box(T(-9.8,3.24,2.3),2.1,1.1,.35,ink)
    g.plaque(T(-9.8,3.24,2.5),2,.8,'PRACTICE',ink,gold)
    for i in range(5):
        g.box(T(i*6-10,1.75,-14),.17,3.5,.17,steel)
    g.box(T(2,3.2,-14),24,.13,.13,cream)
    g.plaque(T(1,2.26,-13.88),10,1.64,'TRAINING   /   STRAIGHT','412472')

def compose(frame,camera_id):
    s=state(frame)
    post=600<=frame<840
    g=Stage(CAM[camera_id],{} if post else s['people'])
    if frame<36:g.e.camera((-3.83,3.52,5.85),10.96,162,25,0,.74)
    elif frame<145 or 228<=frame<330:g.e.camera((-4,3.22,4.5),18.8,143,34,0,.73)
    elif 145<=frame<228:g.e.camera((-.34,3.91,-.67),5.39,-22,4,0,.84)
    if post:
        field(g,frame)
        phone(g,'Coach' if frame<673 else 'Jax','Side + front' if frame<673 else 'Eye > flag > go',
              frame,s['ui'],group=[('Jax','157be1'),('Team','2ba6c8')],
              alert='Practice team' if frame<673 else 'Flag start drill',icon='C' if frame<673 else 'J')
        return
    field(g,frame)
    p=s['pole']
    g.cyl(p@T(0,.77),.115,2.47,.115,ink)
    g.ball(p@T(0,2.05),.22,.22,.22,gold)
    w=1-s['wrap']
    g.cyl(p@T(0,1.38),.17+.24*(1-w),1.33,.17+.24*(1-w),gold)
    for i in range(9):
        a=(i+.5)*w*.209
        q=p@T(-a,1.45,w*.13*sin(i*.71+frame*.13))
        g.box(q,.215*w+.005,1.11,.12,gold if i<7 else red)
    h=head(s['people']['k'])@T(-.68,0,.04)
    g.cyl(h@Z(90),.5,.18,.5,'244456')
    g.cyl(h@Z(90)@T(0,.115),.28,.08,.28,mint)
    g.bar(pt(h,0,.16,0),pt(h,0,.16,.42),.11,steel)
    c=head(s['people']['coach'])
    g.box(c@T(0,-.26,.87),.23,.18,.48,ink)
    g.cyl(c@T(0,-.26,1.12)@Z(90),.34,.28,.34,gold)
    for i in (-1,1):
        g.bar(pt(c,0,-.33,1.12),pt(c,i*.46,-.85,.59),.038,red)
