"""The Last Finisher. One lane, one ribbon, two finishes."""
from library.shorts import *
from episodes.ep06v2_clock import *

RED='ed2441'
GOLD='ffcc49'
BLUE='183259'
HOOK=np.array([-2.77,3.09,0.])
RIM=np.array([4.04,2.03,1.16])

def mix(a,b,u):
    return np.array(a)*(1-u)+np.array(b)*u

def track(f,post=True):
    sky()
    box(T(0,-.19,-5),57,.3,61,'67b97a')
    box(T(0,-.115,-5),17.8,.21,56,'ce6048')
    for x in (-8.8,-3,3,8.8):
        box(T(x,.002,-5),.105,.018,56,'fff6db')
    for j in range(-8,9):
        for i in range(2):
            box(T(.346*j,.007,.34*i-.17),.347,.019,.34,BLUE if (i+j)%2 else 'fffce7')
    for x in (-5.9,0,5.9):
        flat(T(x,.027,-5.4)@X(-90),3.1,1.5,sign(str(int(4+x/5.8)),'ce6048','fff2dc'))
    for s in (-1,1):
        for i in range(4):
            box(T(s*(11.9+i*1.32),i*.65,-6),1.45,.62,42,'eeddc5')
            for j in range(-8,6):
                box(T(s*(11.9+i*1.32),i*.65+.43,j*2.8),1.14,.36,2.57,('1f7787','205676','ffd560')[(i+j//3)%3])
        for j in range(-5,4):
            z=j*4.8
            box(T(s*9.7,1.18,z),.15,2.36,.16,'e1e6ed')
            if j%2==0:
                box(T(s*10.2,4,z),.093,8,.08,'fff3d8')
                box(T(s*10.2,6.6,z)@Y(-s*42+6*sin(f*.069+j)),1.2,3,.06,RED if j%4 else GOLD)
        box(T(s*9.7,2.35,-5),.15,.15,44,'faf4e2')
    for j in range(-6,7):
        x=j*3.5
        box(T(x,2,-21),.48,4,.48,'826051')
        ball(T(x,4.7+sin(j),-21),5,5.9,4,('478958','69a757','a7c95a')[j%3])
    box(T(0,1.27,-18.8),48,2.54,.36,'1b6672')
    box(T(0,2.53,-18.8),48,.21,.41,'ffd656')
    for x in (-8,0,8):flat(T(x,1.34,-18.57),6.8,1.49,sign('FIELD DAY','1b6672','ffffff'))
    if post:
        cyl(T(-2.84,2.52,0),.18,5.04,.18,BLUE)
        cyl(T(-2.84,.135,0),.84,.26,.84,BLUE)
        cyl(T(-2.84,3.09,0),.33,.46,.33,GOLD)
        p=T(-2.83,4.64,0)@Y(-18)
        box(p,.92,1.6,.16,'122640')
        flat(p@T(0,.1,.091),.857,.37,sign('LIVE',RED,'ffffff'))
        box(p@T(.21,.58,-.12),.28,.28,.13,'192338')
        cyl(p@T(.21,.58,-.205)@X(90),.19,.06,.19,'6499c8')
        if f%24<18:ball(p@T(-.28,.57,.11),.12,.12,.08,'ff123c')
    lane_bin()

def lane_bin():
    m=T(4.04,0,1.16)
    cyl(m@T(0,.93,0),1.56,1.86,1.56,'226276')
    cyl(m@T(0,1.86,0),1.79,.23,1.79,BLUE)
    cyl(m@T(0,1.98,0),1.49,.03,1.49,'0b2736')
    for j in range(14):
        box(m@Y(j*360/14)@T(0,.94,.773),.071,1.6,.064,'4593a1')

def bib(m,who):
    col=BLUE if who=='n' else '1163c8'
    box(m,1.34,.91,.035,'fffbee')
    box(m@T(0,.34,.029),1.34,.23,.026,col)
    flat(m@T(0,-.096,.027),1.27,.56,sign('041' if who=='j' else '042','fffbee',BLUE))
    for s in (-1,1):ball(m@T(s*.57,.34,.07),.076,.076,.032,'fff9d5')

def runner(who,m,mood,show=True,**kw):
    h=actor(who,m,mood,sit=False,**kw)
    if show:bib(m@T(0,-.11,.61),who)
    return h

def stripe(a,b,h=.75):
    v=b-a
    w=np.linalg.norm(v)
    if w<.08:return
    x=v/w
    z=unit(np.cross(x,[0,1,0]))
    m=T(*((a+b)/2))
    m[:3,:3]=np.column_stack((x,np.cross(z,x),z))
    box(m,w+.032,h,.045,RED)
    for s in (-1,1):box(m@T(0,s*h*.445,.026),w,.042,.019,GOLD)
    if w>3.2:flat(m@T(0,0,.04),min(3.1,w*.8),h*.91,sign('FINISH',RED,'ffffff'))

def tape(f,a,b,bow=0):
    if bow<=.01:
        stripe(a,b)
        return
    pts=[]
    for i in range(11):
        t=i/10
        p=mix(a,b,t)+[0,-bow*1.8*sin(pi*t),bow*sin(t*pi)*(.6+.33*sin(7*t+f*.51))]
        p[1]=max(.37,p[1])
        pts.append(p)
    for p,q in zip(pts,pts[1:]):stripe(p,q)

def bundle(p,f):
    for j in range(4):
        m=T(*p)@Y(j*26)@Z(25*sin(2*j+f*.06))@T((j-1.5)*.19,j*.052,0)
        box(m,.53,.38,.41,RED)
        box(m@T(0,.092,.21),.54,.048,.02,GOLD)

def grip(m,s,angle,inward=0):
    h=arm(m,s,angle,inward)
    return h,point(h,0,-.815,.24)

def walk(who,x,z,f,mood,speed=.31,power=1,yaw=0,nod=0,turn=0,roll=0):
    v=sin(f*speed)
    m=T(x,3.02+.135*v*v*power,z)@Y(yaw)@Z(3*v*power)
    runner(who,m,mood,nod=nod+3*v,turn=turn,roll=roll,leg=31*v*power,arms=(23-35*v*power,23+35*v*power))
    return m

def thief(f):
    yank=phase(f,21,35)
    throw=phase(f,38,55)
    m=T(4.15+.34*yank,3.04+.14*sin(f*.34),-1.47+.9*throw)@Y(-9+30*throw)
    hand,p=grip(m,-1,70+53*yank-64*throw,13*yank)
    return m,hand,p

def pick(f):
    u=phase(f,308,332)
    k=phase(f,333,362)
    m=T(2.56+.08*u,3.01-.23*(u-k),-.32)@X(13*(u-k))
    h,p=grip(m,1,46-1*u+52*k,4)
    return m,h,p

def held(f,who):
    # Grip at the wrist follows the same transformation as the full arm.
    if who=='j':
        u=phase(f,395,442)
        gait=sin(.36*f)*(1-u)
        m=T(-1.12+5.27*u,3.02+.11*gait*gait,-1.46)@Y(25*(1-u))
        a=59+11*u+1.4*sin(f*.15)
    else:
        u=phase(f,590,621)
        m=T(4.13,3.028-.56*(1-u),-1.43)@X(27*(1-u))
        a=6+64*u+1.34*sin(f*.16)
    h,p=grip(m,-1,a)
    return m,h,p

def stretch(f,who):
    hit=495 if who=='j' else 767
    m,h,p=held(f,who)
    nod=10*sin(pi*phase(f,651,673)) if who=='n' else 5*sin(f*.1)
    release=phase(f,hit,hit+21)
    runner(who,m,'smile' if f<hit else 'happy',arm_pose={0:h},turn=-39,nod=nod,
           leg=20*sin(.35*f)*(1-phase(f,395,442)),arms=(0,12+release*55))
    if f<hit:
        tape(f,HOOK,p,max(0,(1-phase(f,398,439))*.58) if who=='j' else (1-phase(f,587,619))*1.55)
    else:
        end=mix(p,[1.5,.44,2.9],release)
        tape(f,HOOK,end,.03+release)

def frame(f):
    track(f,not (795<=f<836))
    if f<124:
        u=phase(f,21,36)
        t=phase(f,0,36)
        e=phase(f,80,129)
        m,h,p=thief(min(f,79))
        if f<80:m,h,p=thief(f)
        actor('b',m@T(5*e,abs(.18*sin(.33*f))*e,-4*e)@Y(e*110),'cool' if f<34 else 'laugh',sit=False,
              turn=-25,arm_pose={0:h} if f<70 else None,arms=(32,28),leg=34*e*sin(f*.35))
        actor('a',T(-4.17-4*e,3.04+.085*sin(.32*f),-1.48-3*e)@Y(12-126*e),
              'cool' if f<20 else 'laugh',sit=False,turn=17,nod=12*sin(.3*f),
              arms=(6,68+36*sin(.18*f)),leg=35*e*sin(f*.38))
        v=sin(f*.38)*(1-t)
        runner('j',T(0,3.03+.19*abs(v),-5.7+4.17*t)@X(6*t),'wow' if f>=23 else 'smile',
               arms=(30-29*v,42+47*t+31*v-76*phase(f,42,92)),leg=36*v,nod=17*phase(f,50,115))
        if f<35:tape(f,mix(HOOK,p+[-.26,-.73,0],u),p,u*(1-u)*2.4)
        if 34<=f<55:bundle(p,f)
        if 55<=f<70:
            w=(f-55)/15
            bundle(mix(thief(55)[2],RIM,w)+[0,1.11*4*w*(1-w),0],f)
        if f>=70:bundle(RIM,f)
        if f<45:camera((.12+1.55*u,3.57,-.57),8.64-1.95*t,4,2,0,.71)
        elif f<86:camera((4,3.43-1.03*phase(f,49,73),.31),4.49-.94*phase(f,52,77),-8,11,0,.7)
        else:camera((0,3.26,-1.51),10.63-4.51*phase(f,86,126),0,12,0,.69)
    elif f<240:
        w=phase(f,141,161)-phase(f,166,187)
        k=phase(f,193,226)
        m=T(0,3.01+.056*sin(.18*f),-1.53)@Y(-52*k)@X(11-10*k)
        a=arm(m,1,119,51)
        runner('j',m,'shut' if 155<=f<174 else 'sad' if f<209 else 'wow',
               tear=1-.86*phase(f,151,200),nod=14-22*k+4*sin(f*.145),
               roll=7-10*k,turn=-47*k,arm_pose={1:arm(m,1,16+106*w,52*w)},arms=(13,0))
        camera((-.09,4.23+.24*k,-1.15),3.27-.61*phase(f,125,183)+1.31*k,-13-24*k,3,0,.59)
    elif f<301:
        t=phase(f,240,301)
        z=-14.6+2.45*t
        walk('n',.25,z,f,'shut' if f<262 else 'sad',.225,.63,nod=21-9*t,roll=6)
        camera((.18,1.11+2.46*phase(f,245,275),z),3.25+1.99*t,6,-3,0,.67)
    elif f<363:
        m,h,p=pick(f)
        runner('j',m,'sad' if f<339 else 'smile',arm_pose={1:h},turn=20,nod=17-22*phase(f,324,359))
        bundle(mix(RIM,p,phase(f,323,332)),f)
        camera((3.44,2.63+1.59*phase(f,330,359),.51),3.8,-8,9-12*phase(f,330,359),0,.65)
    elif f<396:
        t=phase(f,363,384)
        m=T(-1.12,3.02,-1.46)
        h,p=grip(m,-1,44+26*t)
        runner('j',m,'smile',turn=-22,nod=13,arm_pose={0:h})
        bundle(mix(p,HOOK,t),f)
        camera((-2.44,3.01,.05),2.9-.51*t,21,4,0,.55)
    elif f<544:
        stretch(f,'j')
        z=-9.89+(.081*(min(f,516)-396))+.00012*(min(f,516)-396)**2
        v=phase(f,508,541)
        walk('n',.46*v,z,f,'sad' if f<467 else 'wow' if f<499 else 'happy' if f<516 else 'wow',
             .31,.86*(1-v),yaw=98*v,turn=48*phase(f,512,533),nod=10-16*phase(f,446,487)+9*v)
        if f<452:
            u=phase(f,396,450)
            camera((-1.5+2.4*u,3.23,-.57),4.57+4.85*u,3,9,0,.68)
        elif f<502:camera((.35,3.67,z*.47),6.48-1.28*phase(f,452,502),-5,1,0,.67)
        else:camera((1.12-.61*v,3.49+.61*v,1.21),7.78-2.68*v,-10+35*v,6+4*phase(f,502,544),0,.58)
    elif f<585:
        t=phase(f,544,577)
        m=T(-1,2.94-.48*t,-1.43)@X(26*t)
        h,p=grip(m,-1,42-31*t)
        runner('j',m,'sad',nod=21,arm_pose={0:h})
        tape(f,HOOK,np.array([2.54,.4,.48]),1.54)
        camera((-.91,2.69-.57*t,-.38),4.76-.7*t,-7,15,0,.54)
    elif f<795:
        stretch(f,'n')
        s=phase(f,591,650)
        t=phase(f,749,803)
        x=-.91+.9*s
        m=T(x,2.46+.56*s+.13*abs(sin(.33*f))*t,-1.58+4.66*t)@Y(24*s*(1-t))@X(24*(1-s))
        runner('j',m,'sad' if f<634 else 'wow' if f<704 else 'shut' if f<711 else 'smile' if f<767 else 'happy',
               nod=16-21*s+4*sin(.13*f),turn=26*s*(1-t),tear=.68*(phase(f,689,708)-phase(f,725,760)),
               leg=31*sin(.34*f)*sin(pi*t),arms=(16+95*t,9+117*t))
        if f<685:
            a=phase(f,586,622); k=phase(f,612,656)
            camera((2.69-.54*k,1.25+1.79*a+.94*k,-.41),2.49+4.62*k,3-20*k,8-10*k,0,.6)
        elif f<738:
            camera((0,4.54,-1.48),2.88-.63*phase(f,685,731),40,4,0,.52)
        else:camera((.56,3.54,.27+t),6.78+.89*t,5-12*t,3,0,.64)
    elif f<836:
        m=T(-2.83,4.45,0)
        cyl(m@T(0,-2.17,0),.16,4.34,.16,BLUE)
        page=Image.new('RGB',(540,1030),'#152c49')
        d=ImageDraw.Draw(page)
        d.rounded_rectangle((28,36,207,119),22,fill='#f63551')
        d.text((118,77),'LIVE',font=font(54),anchor='mm',fill='white')
        for i,(s,col) in enumerate([('HE WAITED!','#ffe393'),('GO JAX!','#8affdf'),('BOTH WON','#ff9da7')]):
            x=phase(f,795+i*9,806+i*9)
            d.text((270+570*(1-x),295+171*i),s,font=font(61),anchor='mm',fill=col)
        d.text((270,907),f'{245+27*(f-795)}K views',anchor='mm',font=font(52),fill='white')
        viewer_phone(m,1.2,screen_frame(page,'feed6'))
        camera((-2.83,4.45,0),2.2-.59*phase(f,795,835),-7,2,0,.62)
    elif f<960:
        camera(*stats(f,LOAD,REVEAL,screens(f)))
    else:
        t=phase(f,965,1045)
        for s,who in [(-1,'j'),(1,'n')]:
            actor(who,T(1.83+s*2.01,1.06+.036*sin(f*.17+s),-2.82)@Y(-11*s),'smile' if f<1032 else 'happy',
                  sit=True,turn=-23*s*phase(f,999+s*9,1034),nod=4+5*sin(f*.125+s),arms=(9,6))
        for s,who in [(-1,'j'),(1,'n')]:
            m=T(-2.84+s*.69,2.06,.32)@Z(-6*s+3*sin(f*.14+s))
            bib(m,who)
            link(point(m,0,.44,0),[-2.84,3.09,.24],.064,RED)
        bundle(HOOK+[0,0,.21],f)
        camera((-2.84+4.33*t,2.32-.23*t,.28-2.9*t),3.23+5.67*t,2+7*t,9-6*t,0,.59)
    return render()
