"""A place at the table. Positive Z faces the lunch guest."""
from bisect import bisect_right
from library.actions import *
from library.tabletop import prop
from library.street import sign
from episodes.ep07_clock import *

def between(f,a,b):
    return ease((f-a)/(b-a))

def room07():
    school(True,True)
    flat(T(0,5.62,-4.81),8.1,1.59,sign('SCHOOL LUNCH','12505a','fff3a6'))
    for x in (-7.4,7.4):
        desk(x,-1.55)
        chair(x,-3.55)
        for i in range(3):
            prop('soda-can',T(x+i*.7-1,2.52,-1.52)@S(2))
    for x in (-3,3):
        for i in range(4):
            box(T(x+(.5+i)*(-1 if x<0 else 1),7.37-.22*sin(i),-4.6)@Z(45),.61,.61,.07,['ef5553','ffcd50','32bca9','61afff'][i])

def sandwich(m,kind=0):
    cyl(m@T(0,.024,0),1.05,.05,1.05,'fff6ea')
    if kind==2:
        donut(m@T(0,.196,0),.45)
    elif kind==1:
        for x,z in [(-.21,.1),(.19,.11),(0,-.22)]:
            prop('orange',m@T(x,.05,z)@S(2.44))
    else:
        for i,(w,h,col) in enumerate([(.72,.13,'f9ad4c'),(.77,.056,'76c83b'),(.69,.082,'a54226'),(.7,.042,'ffc61a'),(.72,.15,'ffb34e')]):
            y=[.115,.206,.275,.337,.431][i]
            box(m@T(0,y,0)@Y(9*i-12),w,h,w,col)
        for i in range(5):
            ball(m@T(.19*sin(i*1.3),.507,.23*cos(i*1.3)),.044,.023,.099,'ffedb1')

def can(m):
    prop('soda-can',m@Y(-34)@S(2.55))

def tray(m,day=0,slide=0,drink=True):
    box(m@T(0,.05,0),2.98,.1,1.47,'1c899f')
    box(m@T(0,.106,0),2.89,.024,1.4,'9ae9dc')
    sandwich(m@T(-.37,.119,0),day)
    sandwich(m@T(.77,.119 if slide<.2 else .119+.09*sin(pi*(slide-.2)/.8)-.119*between(slide,.87,1),1.29*slide),day)
    prop('orange',m@T(-1.09,.119,.33)@S(2.6))
    if drink:can(m@T(-1.12,.119,-.27))

def limb(m,i,angle,inward=0,forward=0):
    s=i*2-1
    return m@T(1.5*s,.58,forward)@Y(-s*inward)@X(-angle)@T(0,-.58,0)

def palm(a):
    return (a@T(0,-.78,0))[:3,3]

def carry(who,m,face07,nod,leg=0,screen_on=False,turn=0,tears=0,lower=0):
    arms={i:limb(m,i,71-17*lower,8,.53*lower) for i in range(2)}
    actor(who,m,face07,turn,nod,arms=(71,71),sit=lower,leg=leg,arm_pose=arms,tear=tears)
    base=m@T(0,.4-.47*lower,1.33+.45*lower)
    tray(base)
    p=base@T(.04,.94,.53)@X(-7)
    if screen_on:phone(p,0,'Jax','live_result',.81)
    return p

def drop(f):
    k=between(f,0,12)
    return T(.68*(1-k),1.455+1.99*(1-k)+.047*sin(pi*between(f,12,17)),.1)

def books(b):
    for i,c in enumerate(['eb454c','2446ab','fe992d','13776c']):
        p=b@T(0,i*.237+.1185,0)@Y([0,5,-5,2][i])
        box(p,1.72,.233,1.17,c)
        box(p@T(0,0,.038),1.65,.153,1.12,'ffefd4')
        box(p@T(-.67,0,.607),.18,.208,.018,c)

@lru_cache(None)
def sticker():
    im=Image.new('RGB',(512,512),'#ff2443')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((12,12,499,499),52,outline='white',width=13)
    d.text((256,235),'0',font=font(447),anchor='mm',fill='white')
    texture('zero07',im)
    return 'zero07'

def blocked(f,u):
    room07()
    chair(0,0)
    desk(1.73,-3.26)
    tray(T(1.7,2.52,-3.23))
    b=drop(f)
    books(b)
    z=T(2.4+.56*between(f,16,37),3,-.34)
    a=between(f,0,12)
    r=between(f,14,31)
    actor('b',z,'laugh' if f>12 else 'smile',turn=-34,nod=19-21*r+5*sin(.51*f),roll=-6*r,
          sit=False,arm_pose={0:limb(z,0,101-70*a-15*r,63-61*r,.24)},arms=(0,18+12*r))
    lady=T(-1.44,3,-1.64)
    slap=between(f,78,94)
    free=between(f,94,102)
    point=between(f,35,55)*(1-between(f,73,85))
    arm=limb(lady,1,19+59*point+47*slap+49*free,57*point+3*slap-56*free)
    actor('a',lady,'laugh' if f>94 else 'smile',turn=-27+55*slap,nod=14+6*sin(f*.42)-15*free,
          sit=False,arms=(15+42*free,0),arm_pose={1:arm})
    if f>=78:
        pos=palm(arm)
        m=T(*((1-slap)*(pos+np.array([.15,.86,.69]))+slap*np.array([0,2.915,-.59])))@Z(13-17*slap)
        flat(m,1.04,1.04,sticker())
    hurt=between(f,11,23)
    x=-3.42+.74*between(f,0,12)-.34*hurt
    j=T(x,3,1.25)@Y(38)
    p=carry('j',j,'smile' if f<10 else 'wow' if f<28 else 'cry' if f>=120 else 'sad',
            12-14*hurt+24*between(f,120,153),screen_on=True,turn=-13+19*hurt,tears=between(f,125,150))
    if f<45:
        camera((-.48,3.12-.18*sin(pi*between(f,12,18)),.38),8.92-.93*between(f,0,13)+.46*between(f,14,41)+.08*u,-5,10,1.6*(1-r),.74)
    elif f<78:
        camera(p[:3,3],1.57-.23*u,32,10,0,.58)
    elif f<120:
        camera((-.28,3.19+.17*u,-.16),4.17+4.04*between(f,95,114)+.08*u,1,9,0,.73)
    else:
        camera((x,4.53,1.12),2.76-.55*u,70,6,0,.72)

def lunch():
    room07()
    chair(0,0)
    desk(0,2)

def guest_seat():
    # Its back faces the audience, across the table from Jax.
    box(T(0,1.35,4.15),2.29,.21,1.64,'2778ca')
    box(T(0,2.37,4.87),2.29,1.92,.2,'1861b1')
    for x in (-1,1):
        for z in (-.57,.57):box(T(x,.68,4.15+z),.127,1.34,.15,'334863')

def stand(x=0,z=3.07,turn=180):
    box(T(x,2.58,z),1.04,.12,.51,'222739')
    box(T(x,2.9,z),.15,.68,.12,'35354a')
    return T(x,3.64,z)@Y(turn)@X(-8)

@lru_cache(None)
def view07(mode):
    # A real table feed, cached once for each phone state.
    lunch()
    tray(T(0,2.52,1.78))
    actor('j',T(0,2.59,0),'happy' if mode>0 else 'sad',nod=7,arms=(70,73))
    if mode:camera((0,3.86,.47),3.56,0,7)
    else:camera((0,2.86,1.8),3.21,0,53)
    im=Image.fromarray(render()).resize((540,960))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((25,31,170,95),20,'#ef2547')
    d.text((98,61),'LIVE',font=font(38),anchor='mm',fill='white')
    d.text((188,61),'Jax',font=font(43),fill='white',anchor='lm',stroke_width=2,stroke_fill='#302339')
    d.rounded_rectangle((12,632,528,946),28,'#fff6e7')
    d.text((270,702),'Lunch tomorrow?' if mode else 'Lunch alone',font=font(46),anchor='mm',fill='#211d32')
    if mode:
        d.rounded_rectangle((42,773,498,893),60,'#fa1b42' if mode==1 else '#147e70')
        d.text((270,830),'Subscribe' if mode==1 else 'Subscribed',font=font(50),anchor='mm',fill='white')
    else:
        for i in range(3):
            im.paste(im.crop((0,267,540,620)).resize((148,107)),(32+165*i,786))
            d.text((107+i*165,864),['MON','TUE','WED'][i],font=font(28),anchor='mm',fill='white',stroke_width=2,stroke_fill='#29232b')
    key='lunch07'+str(mode)
    texture(key,im)
    return key

def feed_phone(p,mode):
    phone(p,mode='off')
    flat(p@T(0,0,.045),.91,1.72,view07(mode))

def solo(f,u):
    if f<200:
        room07()
        desk(4.5,-.3)
        for x in (-5.8,0):chair(x,-2.5)
        x=2.85-5.6*u
        carry('j',T(x,3+.055*abs(sin(.26*f)),1)@Y(-47),'sad',17,leg=23*sin(.26*f),turn=11,screen_on=True)
        camera((x-.42,3.18,1.21),5.23-.56*u,-11,8,0,.76)
        return
    if 235<=f<270:view07(0)
    lunch()
    tray(T(0,2.52,1.71))
    actor('j',T(0,2.59,0),'wow' if f>=365 and u<.6 else 'smile' if f>=365 else 'sad',
          nod=16+3*sin(f*.21)-18*between(f,370,386),turn=16-18*between(f,377,389),arms=(69,84+6*sin(f*.21)))
    if 320<=f<365:
        camera((0,2.92,1.69),3.54-.31*u,0,49)
    elif 235<=f<270:
        p=stand(0,3.07)
        feed_phone(p,0)
        camera(p[:3,3],1.56-.31*u,171,12,0,.65)
    else:
        guest_seat()
        phone(stand(),mode='off')
        if f<235:camera((0,2.67,1.93),6.99-.68*u,44,27,0,.78)
        else:camera((0,3.56,1.94),5.6+1.29*u,53,17,0,.76)

def toast(who,m,f,start,side=0,delay=0):
    u=between(f,start+delay,start+delay+19)
    a=limb(m,side,90+29*u+2*u*sin(.22*f),14+3*u)
    s=1-2*side
    # At rest the can sits on the tray. Lift it by the palm, upright throughout.
    pos=palm(a)
    base=T(pos[0]+.025*s,pos[1]-.531+.07*u,pos[2]+.62)
    can(base)
    actor(who,m,'happy' if u>.72 else 'smile',nod=9-14*u+3*sin(.24*f),
          roll=5*s*u,arms=(78,77),arm_pose={side:a})

def slide(f):
    return between(f,476,496)

def invite(f,u):
    lunch()
    m=T(0,2.59,0)
    day=0 if f<655 else 1 if f<702 else 2
    move=slide(f) if f<655 else 1
    tray(T(0,2.52,1.78),day,move,drink=f<519 or f>=655)
    if f<519:
        reach=between(f,458,476)-between(f,496,516)
        a=limb(m,1,76+6*reach,33*reach,.05+1.13*move*reach)
        actor('j',m,'smile' if f<481 else 'happy',nod=6+8*sin(pi*reach)+2*sin(.21*f),turn=7*reach,arms=(77,76),arm_pose={1:a})
    elif f<560:
        toast('j',m,f,523)
    else:
        actor('j',m,'happy' if u>.53 else 'smile',nod=4+7*sin(2*pi*u),roll=5*sin(2*pi*u),
              arms=(81,99+27*sin(pi*u)),out=(0,17*sin(4*pi*u)))
    if f<465:
        k=between(f,421,450)
        camera((0,2.89+.93*k,1.76-1.23*k),3.26+.57*k+.08*u,0,48-39*k)
    elif f<519:
        camera((0,3.47-.24*move,1.24),4.26-.27*u,0,20)
    elif f<560:
        camera((0,3.81,.67),3.99-.37*u,0,7)
    else:
        camera((0,3.49,1.17),4.58-.41*u,0,15)

def home(f,u):
    mode=0 if f<600 else 1+int(f>=636)
    view07(mode)
    kitchen()
    m=T(0,2.59,0)
    tray(T(0,2.52,1.78),0,0,not 560<=f<600)
    p=stand(.22,3.07)
    feed_phone(p,mode)
    if f<320:
        actor('k',m,'sad' if f<290 else 'wow',nod=11+4*sin(.19*f),turn=4,arms=(74,79+10*between(f,283,299)))
        if f<297:camera((0,3.58,1.01),5.81-.86*u,-32,16,0,.74)
        else:camera(p[:3,3],1.61-.27*u,186,7,0,.85)
    elif f<600:
        toast('k',m,f,564)
        camera((-.23,3.93,.64),4.52-.37*u,-24,13,0,.66)
    else:
        q=between(f,618,636)-between(f,637,648)
        arm=limb(m,1,91,30*q,.14+1.33*q)
        actor('k',m,'happy',nod=7,arms=(70,92),arm_pose={1:arm})
        camera((.215,3.62,3.07),1.52-.18*u,183,8,0,.82)

def result(f,u):
    room07()
    n,pct=screens(f)
    p=raise_phone('j',T(0,3,0),f/30,pct if f<REVEAL else n,
                  mood='wow',mode='live_load' if f<REVEAL else 'live_result')
    camera((0,3.1 if f<REVEAL else 3.11,1.63),1.72-.092*(f-LOAD)/106,0,7)

def ending(f,u):
    room07()
    for s in (-1,1):
        desk(s*2.42,2)
        chair(s*2.14,0)
    m=T(-2.14,2.59,0)
    if f<910:
        join=between(f,875,903)
        nod=between(f,862,881)
        actor('j',m,'smile' if u<.5 else 'happy',turn=45+12*nod,nod=5*sin(u*9),
              arms=(72,36+44*nod),out=(0,62*nod))
        tray(T(-2.14,2.52,1.78))
        x=5.15-3.01*join
        y=3-.41*between(f,897,906)
        carry('n',T(x,y,0)@Y(-24+24*join),'sad' if f<879 else 'smile',11-10*join,leg=18*sin(.34*f)*(1-join),turn=-28,lower=between(f,897,906))
        phone(stand(-.93,3.21),mode='off')
        camera((.99-.91*join,3.28,.46),9.56-1.44*u,3,11,0,.78)
    else:
        for s,who in ((-1,'j'),(1,'n')):
            tray(T(s*2.14,2.52,1.78),drink=False)
            toast(who,T(s*2.14,2.59,0),f,915,side=0,delay=4 if s>0 else 0)
        camera((-.26,3.62,.6),8.42-.38*u,0,7,0,.8)

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=(f-CUTS[i])/(CUTS[i+1]-CUTS[i]-1)
    if f<155:blocked(f,u)
    elif 270<=f<320 or 560<=f<655:home(f,u)
    elif f<420:solo(f,u)
    elif f<750:invite(f,u)
    elif f<856:result(f,u)
    else:ending(f,u)
    return render()
