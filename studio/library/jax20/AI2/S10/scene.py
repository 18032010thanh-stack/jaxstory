"""Two stationary bus states. The hall and curb never change coordinates."""
from ..common.core import *
from ..common.social import PHONE,layout,phone

CAM={
 'queue':cam((0,3.65,7),17.4,174,7,'Street side facing the parked bus, last window and stop marker.'),
 'lobby':cam((0,4.1,-2),24,2,9,'The same stop, two o clock, empty seats and TV.'),
 'ask':cam((4,3.94,-6.5),11.7,-20,8,'Schedule and manager nod, before the screen lights.'),
 'team':cam((0,3.9,-6),20,0,4,'Camera at the entrance, supporters only.'),
 'window':cam((0.41, 4.46, -5.8),24.6,0,0,'Inside the return bus. Frame rail, stop and four raised scarves.',0.9),
 'post':cam((0,4,-6),21,32,7,'Control across the right jamb.'),
 'phone':PHONE}
PREVIEW=(1031,'window')
HIT=878
STOP=(-3.13,7.22,5.2)
GROUP=('n','j','k','d')
MARKS=(-7.05,-2.35,2.35,7.05)
TV=(-12.4,5.65,-6)
WINDOW=10
EVENTS={600:'team link',650:'join',681:'wave',706:'send',733:'alert',746:'look',760:'answer',807:'return hearts',878:'follow'}

def scarf(p,raise_by):
    a,b=palm(p,0),palm(p,1)
    return a,b,(a+b)/2+[0,1.34*raise_by-.21*(1-raise_by),0]

def state(f):
    people={}
    act='queue' if f<120 else 'wait' if f<300 else 'ask' if f<385 else 'arrange' if f<462 else 'game' if f<600 else 'live' if f<900 else 'return'
    wave=phase(f,510,542)*(1-phase(f,565,587))
    chair=phase(f,386,449)
    flag=phase(f,950,1016)
    nod=phase(f,346,359)*(1-phase(f,360,377))
    if f<36:
        people['j'],people['a']=push(f,'a',0,6.2)
    elif f<120:
        people['j']=look(pose('j',2.24,6.88,face='sad'),(2,5,10))
        people['a']=pose('a',-4,7,face='cool')
    if f<120 or f>=900:
        a=phase(f,46,92) if f<120 else 0
        people['b']=pose('b',key(f,(0,6.8),(56,2.2),(900,4.68)),11.51,180,
                         'cool' if f<120 else 'wow' if f<993 else 'smile',
                         (91*a,91*a),turn=0 if f<120 else 59,nod=3,leg=walk(f,0,56),sit=phase(f,47,65) if f<120 else 0,y=3-.94*phase(f,47,65) if f<120 else 3)
    if f<120:
        people['staff']=pose('c',6,7,180,arms=(90,0))
    if 120<=f<600 or f>=900:
        for i,w in enumerate(GROUP):
            x=MARKS[i]
            u=phase(f,932+9*i,967+9*i)
            if f<300:
                person=pose(w,x,3.07,180,'sad' if f<204 else 'wow',arms=(0,82 if w=='j' and f>223 else 0))
                look(person,STOP if f<169 else (-2,7.4,0) if f<211 else TV)
            elif f<385 and w=='j':
                person=pose('j',2,-5.9,73,'smile',(14,94))
            elif f<462:
                person=pose(w,x,-8.22+1.3*chair,0,'smile',(75,75),leg=walk(f,386,449))
            else:
                get=0 if f<900 else u
                up=wave if f<900 else phase(f,962+7*i,998+7*i)
                person=pose(w,x,-5.8,0,'happy',(77+88*up,77+88*up),
                            y=3 if w=='j' and f<600 else 2.06+.94*get,
                            sit=0 if w=='j' and f<600 else 1-get,
                            turn=-51*(1-up) if f<900 else 0,nod=-8*up)
            people[w]=person
    if 300<=f<385: people['manager']=pose('m',6.9,-6,-78,'happy' if f>350 else 'smile',nod=24*nod)
    host=730<=f<806
    ui=layout(f,HIT,'m',34) if 650<=f<900 and not host else None
    send=layout(f,706,'m',-12) if 689<=f<729 else None
    if send:
        # Fire the reaction button on the bottom rail, not the Follow chip.
        send['actor']['m'][1,3]-=send['tip'][1]-1.27
        send['tip']=palm(send['actor'],0,-.49,-.78,0)
        send['pixels']=[180+100*send['tip'][0],320-100*(send['tip'][1]-3.9)]
        send['button']=(234,583,68,44)
    return dict(send=send,people=people,act=act,bus=f<120 or f>=900,sign=phase(f,72,94),hour=2 if f<462 else 3 if f<900 else 5,
                wave=wave,chairs=chair,raise_by=flag,host=host,ui=ui,alert=f>=733,reply=f>=760)

def cloth(g,p,u):
    a,b,c=scarf(p,u)
    for i in range(16):
        t=(i+.5)/16
        v=(1-t)*a+t*b
        v[1]+=sin(pi*t)*(1.34*u-.21*(1-u))
        g.box(T(*v)@Z(degrees(atan2(pi*cos(pi*t)*(1.34*u-.21*(1-u)),3))),.35,.52,.14,('ffbf31' if i in (1,2,7,8,13,14) else '086eb4'))
    for end in (a,b):
        for i in range(3):
            g.box(T(*(end+[(i-1)*.085,-.43,0])),.054,.39,.085,gold)

def bus(g,f,s):
    g.box(T(0,-.16,14.5),30,.33,10,'27354b')
    if f<120:g.box(T(0,4.5,19.3),29,9.1,.28,'577087')
    g.box(T(0,9.2,14),29,.42,10,'29415a')
    for x in (-10,-5.55,6.52,10):
        g.box(T(x,4,10),.32,8,.34,ink)
    for y,h in [(1.03,2.05),(8.44,1.1)]:
        g.box(T(0,y,10),22,h,.29,'1867a6')
        g.box(T(0,y+.3,10),21.9,.22,.36,gold)
    for y in (2.09,7.86):
        g.box(T(0,y,10),21,.13,.43,steel)
    # Air aperture with edge glints on each side. The base shader is opaque.
    for x in (-5.26,5.26):
        for i in range(2):
            g.box(T(x+i*.13,6.83,10.02)@Z(-17),.055,1.45-.37*i,.032,'d2f9ff',kind=1)
    for x in (-8,8):
        g.seat(T(x,0,12)@Y(180))
        g.cyl(T(x,.76,10)@X(90),1.86,.69,1.86,ink)
    if f<120:
        g.seat(T(2.2,0,11.65)@Y(180))
        q=T(*palm(s['people']['staff'],0))@Y(180)@X(180*s['sign'])
        g.box(q,3.05,1.12,.14,ink)
        g.plaque(q@T(0,0,.08),3,1,'FREE BUS','117372')
        g.plaque(q@X(180)@T(0,0,.08),3,1,'BUS FULL',red)
        if f>=53: cloth(g,s['people']['b'],phase(f,46,92))

def hall(g,f,s):
    g.planks(34,20,-10)
    g.box(T(0,6.2,-16.5),33,12.4,.39,'e7d7bc')
    g.box(T(0,-.18,5),150,.26,155,'98a6b1')
    for z in (range(-16,1,4) if not 462<=f<500 else []):
        for sign in (-1,1):
            x=sign*13.2
            g.box(T(x,5.2,z),.42,10.4,.42,'41546a')
            g.bar((x,10,z),(0,12,z),.28,steel)
            g.bar((x,8.7,z),(0,8.7,z),.22,steel)
            for j in range(5):
                g.bar((j*x/5,8.7,z),((j+.5)*x/5,11.8-.4*j,z),.109,steel)
            g.box(T(x*.5,11.23,z)@Z(-sign*8.6),13.5,.18,3.93,'c79662','wood',2)
            g.cyl(T(sign*4,8.42,z),.68,.37,.68,cream)
    for x in (-11,11):
        g.box(T(x,4.35,0),.36,8.7,.33,steel)
        g.box(T(x*.958,6.1,.08)@Z(-9),.062,3,.04,'bceaf4',kind=1)
        g.plant(x,-2)
    g.box(T(0,8.58,0),23,.3,.33,ink)
    g.box(T(0,4.23,-14),25,8,.45,'126575')
    g.plaque(T(0,6.82,-13.74),15,1.49,'COMMONS   /   FOOD HALL')
    for x in (-8,0,8):
        g.desk(x,-11,7,3,2.3)
        g.drink(x+1,3,-11)
        g.box(T(x,4.6,-13.6),5,2,.11,ink)
        for j in range(3): g.box(T(x,4+j*.53,-13.5),3.9-.45*j,.14,.07,cream)
    for i,x in enumerate(MARKS):
        if s['act']=='arrange':
            person=s['people'][GROUP[i]]
            center=(palm(person,0)+palm(person,1))*.5
            g.seat(T(center[0],0,center[2]+1.12))
        else:
            g.seat(T(x+(1-s['chairs'])*.7,0,-7.8+2*s['chairs'])@Y(32*(1-s['chairs'])))
        if i%2:
            g.desk(x-2.35,-2.6,7.76,2.32,2.44)
            g.drink(x-3,2.32,-2.44)
    tv=T(*TV)@Y(63)
    g.box(tv,6.7,3.9,.28,ink)
    g.plaque(tv@T(0,0,.16),6.3,3.4,'SCHOOL TV' if f<462 else 'KICK OFF','29494b' if f<462 else '138854')
    if 462<=f<900:
        g.ball(tv@T(2.6*sin((f-462)*.054),-.93,.39),.45,.45,.45,cream)
    q=T(*STOP)
    if 462<=f<500:return
    g.cyl(T(STOP[0],3.61,STOP[2]),.148,7.22,.148,steel)
    g.box(q,3.51,1.94,.17,ink)
    for angle in (0,180):
        g.plaque(q@Y(angle)@T(0,.36,.1),3.48,.85,'FAN BUS   07','145279')
        g.plaque(q@Y(angle)@T(0,-.47,.1),3.48,.74,'KICKOFF 3 PM',gold,ink)
    if f<120:return
    clk=T(-2,7.4,.05)
    g.cyl(clk@X(90),1.97,.19,1.97,cream)
    for a in range(0,360,30):
        g.box(clk@Z(a)@T(0,.83,.11),.067,.17,.04,ink)
    for a,l in [(0,.74),(-30*s['hour'],.57)]:
        g.box(clk@Z(a)@T(0,l/2,.14),.093,l,.08,red if a else ink)

def broadcast(g,f,s):
    if not s['host']: g.home()
    if f<650:
        phone(g,'Team','School game',f,alert='Join Jax fan room',icon='T')
        return
    phone(g,'Jax','Fan room',f,s['ui'],'host' if s['host'] else 'viewer',
          f>=706,alert='Liv   Do it again!' if f>=733 else 'Jax   Scarves up!')
    if s['send'] and s['send']['tip'][2]<.85:
        from ..common.social import touch
        touch(g,s['send'])
    # Feed proxies use real bridge actors, independent of hall / TV geometry.
    for i,w in enumerate(GROUP):
        a=151 if (681<=f<720 or s['reply']) else 38
        p=pose(w,(i-1.5)*.814,.23,face='happy',arms=(a,a),scale=.188,
               y=3.91,nod=31 if w=='j' and 746<=f<760 else 0)
        actor(**p)
        if a>100: g.bar(palm(p,0),palm(p,1),.091,gold)

def compose(frame,camera_id):
    from library import creator
    s=state(frame)
    g=Stage(CAM[camera_id],s['people'])
    if frame<36:g.e.camera((-1.39,3.49,6.27),10.61,189,15,0,1.59)
    elif frame<74:g.e.camera((1.28,3.82,8.19),18.03,147,16,0,1.25)
    elif frame<94:g.e.camera((2.2,3.84,11.23),6.9,163,5,0,1.64)
    elif frame<120:g.e.camera((3.92,3.73,7.84),14.1,161,13,0,1.25)
    elif frame<300:g.e.camera((0,3.91,3.04),20.23,-19,10,0,.82)
    elif frame<385:g.e.camera((4,3.92,-6),10.1,8,9,0,.97)
    elif 462<=frame<500:g.e.camera((-11.7,5.5,-6.05),9.2,69,6,0,1.15)
    if 500<=frame<600:g.e.camera((0,3.91,-5.84),19.89,0,6,0,.95)
    if s['act']=='live':
        broadcast(g,frame,s)
        return
    hall(g,frame,s)
    if s['bus']: bus(g,frame,s)
    if s['act']=='ask':
        q=T(*palm(s['people']['j'],1))@Y(18)
        g.plaque(q,2.04,1.38,'3 PM   /   TV',cream,ink)
    if s['act']=='game':
        q=T(*palm(s['people']['j'],0))
        g.box(q,2.2,1.34,.15,'d9bd85')
        g.plaque(q@T(0,0,.08),2,1,'GO!',ink,gold)
        for x in (-.18,.18):
            m=T(*palm(s['people']['j'],1))@Z(19+x*57)
            g.cyl(m@T(0,.5),.078,1.32,.078,steel)
            g.ball(m@T(0,1.22),.34,.52,.14,'d1e2ed')
        g.cyl(T(0,2,1.2),.11,4,.11,ink)
        g.box(T(0,4,1.2),.89,1.56,.14,ink)
        g.ball(T(0,4.57,1.1),.2,.2,.1,red)
    if frame>=900:
        for w in GROUP: cloth(g,s['people'][w],s['raise_by'])
