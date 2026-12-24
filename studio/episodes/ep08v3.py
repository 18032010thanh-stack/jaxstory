"""Don't Ring the Bell. Staged from the doorway to the breakfast table."""
from stage import *
from library.actions import portrait_icons
from library.furnishings import gift
from library.tabletop import tripod
from library.party_room import link
from library.materials import FLOOR,OAK
from episodes.ep08v3_clock import *

RED='ba223c'
WHITE='fff5dd'
INK='351f29'
SKIN='ffd1ac'
BRASS='ffb622'
PINE='0b675b'
WOOD='ad593a'
TOP=2.32
def at(m,*xyz):
    return (m@np.array([*xyz,1]))[:3] if xyz else m[:3,3].copy()

def t(f,a,b):
    return ease((f-a)/(b-a))

def blend(a,b,u):
    return np.asarray(a)*(1-u)+np.asarray(b)*u

def keys(f,values):
    a,x=values[0]
    for b,y in values[1:]:
        if f<=b:return blend(x,y,t(f,a,b))
        a,x=b,y
    return np.asarray(x)

def tint(a,b,u):
    return ''.join('%02x'%round(v*255) for v in blend(rgb(a),rgb(b),u))

def hoop(m,r,thick,col,n=24):
    for i in range(n):
        box(m@Z(360*i/n)@T(0,r,0),6.42*r/n,thick,thick,col)

lathe('firBell',[(0,0,0,-1),(1,0,0,-1),(1,.001,.8,.6),(.02,1,.8,.6),(0,1,0,1)],32)
lathe('chime',[(0,0,0,-1),(.54,.02,0,-1),(.54,.08,1,0),(.41,.18,.8,.6),(.34,.55,1,.2),(.27,.67,.7,.7),(0,.76,0,1)],38)

def star(m):
    for i in range(5):
        draw('firBell',m@Z(i*72)@T(0,.04,0)@S(.27,.69,.14),'ffcd43')
    cyl(m@X(90),.66,.21,.66,BRASS)

def brass_chime(m):
    draw('chime',m,'ffbd26')
    cyl(m@T(0,.075,0),1.1,.08,1.1,'ffd957')
    cyl(m@T(0,.17,0),.89,.055,.89,'a95c0b')
    cyl(m@T(0,.86,0),.18,.4,.18,'743024')
    ball(m@T(0,1.09,0),.32,.28,.32,'aa2432')
    for s in (-1,1):
        ball(m@T(.165*s,.75,.2)@Z(23*s),.43,.225,.15,'ff2139')
    ball(m@T(0,.74,.27),.21,.18,.15,RED)
    ball(m@T(-.165,.48,.316),.083,.23,.042,'fff5b0')

def quarters(f):
    day=t(f,688,733)
    box(T(0,-.17,-1),36,.34,28,'dca57a',FLOOR,2,False)
    box(T(0,6,-9),35,18,.2,tint('243553','81abb1',day),'',0,False)
    for x in range(-11,12):
        box(T(x,1.04,-8.8),.981,2.08,.18,'19314a')
    box(T(0,2.1,-8.64),24,.14,.25,'995039')
    box(T(-2.88,5.55,-8.65),5.42,5.8,.36,'69312b')
    box(T(-2.88,5.55,-8.41),5.08,5.46,.22,tint('142753','ffd9a0',day),'',1,False)
    for i in range(49):
        ball(T(-5.32+(i*3.11)%4.85,8.12-(i*.72+.021*f)%5.08,-8.24),.061,.061,.061,WHITE)
    for i in [-1,1]:
        box(T(-2.88+i*2.71,5.55,-8),.56,6.03,.6,RED)
    box(T(-2.88,5.55,-8.1),.1,5.6,.24,WHITE)
    box(T(-2.88,5.55,-8.12),5.3,.11,.22,WHITE)
    # Hallway, door jamb and the open leaf.
    box(T(2,3.67,-8.53),5.36,7.4,.49,WHITE)
    box(T(2,3.5,-8.19),4.95,7.07,.25,'13162e','',1,False)
    leaf=T(4.43,3.47,-7.97)@Y(-102)@T(2.43,0,0)
    box(leaf,4.86,6.92,.28,'834730',OAK,2)
    for k in [-1,1]:box(leaf@T(0,k*1.58,0),4.18,2.78,.37,'79402d',OAK,2)
    ball(leaf@T(3.94,-.35,.28),.36,.36,.36,BRASS)
    tree=T(4.57,.04,-3.9)
    cyl(tree@T(0,.49,0),.62,1,.62,WOOD)
    for j in range(4):
        r=2.03-.34*j
        level=tree@T(0,.57+j*1.27,0)
        draw('firBell',level@S(r,2.82,r),['094834','0a6140','128061','1b9576'][j])
        for i in range(9):
            b=level@Y((i-4)*22)@T(0,.38+.13*cos(i*1.5),r*.86)
            if i%2:ball(b,.29,.29,.29,RED if (i+j)%3 else BRASS)
            else:draw('ball',b@S(.12+.031*sin(.1*f+i)),'ffd574','',1,False)
    star(tree@T(0,7.15,0))
    for i in range(22):
        p=T(-8+.77*i,7.87+.35*sin(.75*i),-7.66)
        draw('ball',p@S(.15,.23,.15),'ffdc95','',1,False)
    cyl(T(.2,.012,-1.4),11,.028,7.6,'8a2535')
    cyl(T(.2,.035,-1.4),10.52,.024,7.15,'f0b367')
    cyl(T(.2,.052,-1.4),10.23,.02,6.83,'a33339')

def table():
    box(T(0,TOP-.2,1.98),8.65,.4,2.6,'e09c5b',OAK,2)
    box(T(0,TOP-.42,1.98),8.48,.1,2.42,WOOD)
    for s in (-1,1):box(T(s*3.8,.96,2.12),.47,1.94,1.86,'a35636')
    box(T(1.03,TOP+.012,1.96),1.69,.034,2.63,PINE)
    box(T(1.03,TOP-.41,3.31),1.69,.88,.05,PINE)
    for i in (-1,0,1):box(T(1.03+.45*i,TOP-.4,3.345)@Z(45),.22,.22,.03,WHITE)

def segment(a,b,w,c):
    d=b-a
    length=np.linalg.norm(d)
    if length<.01:return
    y=d/length
    ref=np.array([0,0,1]) if abs(y[2])<.95 else np.array([1,0,0])
    x=unit(np.cross(y,ref))
    m=T(*((a+b)/2))
    m[:3,:3]=np.array([x,y,np.cross(x,y)]).T
    box(m,w,length+.16,w,c)

def joint(a,b,pole,length):
    line=b-a
    normal=unit(line)
    side=np.array(pole)-normal*np.dot(pole,normal)
    return (a+b)*.5+unit(side)*sqrt(max(.009,length**2-np.dot(line,line)*.25))

def cap(h,f):
    base=h@T(0,.72,-.04)@Z(-8)
    draw('firBell',base@S(.94,1.31,.99),RED)
    ball(base,2.13,.46,2.05,WHITE)
    ball(base@T(.41,1.02,.01)@Z(54),1.14,.56,.58,RED)
    ball(base@T(.78,.78+.05*sin(.4*f),.02),.49,.49,.49,WHITE)

def family_joints(who,m,f,mood,targets=None,yaw=0,pitch=0,tilt=0,hat=False,feet=None,lean=0):
    # Separate hips, ribcage, head and three linked sections on each limb.
    dad=who=='d'
    fabric={'d':'a62c3c','m':'be82df','j':'177dea'}[who]
    top=m@T(0,-.32,0)@X(lean)@T(0,.32,0)
    if who=='j':draw('Torso',top,'ffffff','hoodie')
    else:
        box(m@T(0,-.68,0),1.98,.65,.99,fabric)
        box(top@T(0,.31,0),2,1.4,1.02,fabric)
        if dad:
            for i in range(-2,3):
                box(top@T(.39*i,.03,.52),.059,1.91,.018,'541824')
                box(top@T(0,.4*i,.525),2,.05,.017,'541824')
        else:
            for s in [-1,1]:box(top@T(.33*s,.78,.53)@Z(30*s),.44,.31,.04,WHITE)
    for i,s in enumerate([-1,1]):
        hip=at(m,.49*s,-.91,0)
        foot=at(m,.49*s,-2.78,0) if feet is None else np.array(feet[i])
        knee=joint(hip,foot,[.13*s,0,1],.948)
        for a,b in [(hip,knee),(knee,foot)]:segment(a,b,.88,'29304a')
        box(T(*foot),.96,.42,1.15,WHITE)
        shoulder=at(top,s*1.28,.61,0)
        hand=at(top,s*1.41,-1.12,.46) if targets is None or targets[i] is None else np.array(targets[i])
        elbow=joint(shoulder,hand,[.72*s,-1,-.34],1.04)
        wrist=blend(elbow,hand,.78)
        segment(shoulder,elbow,.74,fabric)
        segment(elbow,wrist,.71,fabric)
        segment(blend(elbow,hand,.71),wrist,.72,WHITE)
        box(T(*hand)@Z(-s*6),.66,.56,.65,SKIN)
    h=top@T(0,1.56,0)@Y(yaw)@X(pitch)@Z(tilt)
    draw('head',h@S(.91 if who=='j' else 1),SKIN,face(mood),3)
    key={'d':'dad','m':'rosa','j':'jax'}[who]
    draw(key,h@T(0,.065 if who!='j' else 0,0)@S(1.12 if dad else 1.075 if who=='m' else 1),'ffffff',key)
    if dad:
        for s in (-1,1):hoop(h@T(.294*s,-.04,.693)@Y(12*s),.26,.049,INK)
        box(h@T(0,-.04,.719),.11,.044,.04,INK)
        if hat:
            for i in range(-4,5):
                ball(h@T(i*.137,-.68+.017*i*i,.53-.022*i*i),.34,.51,.39,WHITE)
            for s in (-1,1):ball(h@T(.226*s,-.25,.709)@Z(21*s),.49,.14,.17,WHITE)
    if hat:cap(h,f)
    return h

def rest_face(opened):
    label='peek' if opened else 'doze'
    if 'face'+label not in texs:
        img=Image.new('RGBA',(512,512))
        d=ImageDraw.Draw(img)
        for x in (166,346):
            if opened:d.ellipse((x-22,276,x+22,296),fill='#321e31')
            else:d.arc((x-31,230,x+31,286),8,172,fill='#321e31',width=12)
        d.ellipse((240,363,272,398),fill='#432334')
        texture('face'+label,img)
    return label

def sleeper(f):
    m=T(-1.19,0,3.91) if f<181 else T(-1.19,0,-5.14)
    box(m@T(0,1,0),7.3,2,3.25,WOOD,OAK,2)
    box(m@T(0,2.19,0),7.34,.41,3.22,WHITE)
    box(m@T(-2.55,2.56,0),2.13,.4,2.96,'ffded3')
    ey=(57<=f<74 or 447<=f<461)
    n=t(f,425,448)-t(f,452,472)
    m1=m@T(-.76,3.41+.029*sin(f*.16)+.32*n,0)@Z(90-17*n)
    # The duvet hides his limbs and lower body. Only his collar rises off the pillow.
    draw('Torso',m1@T(0,.51,0)@S(.34,.49,.89),'ffffff','hoodie')
    head=m1@T(0,1.5,0)@Y(5+10*n)@X(3*sin(f*.26))
    draw('head',head@S(.907),SKIN,face(rest_face(ey)),3)
    draw('jax',head,'ffffff','jax')
    y=3.05+.038*sin(.19*f)
    box(m@T(.94,y,0),5.22,1.79,3.33,'ad2836')
    for i,c in enumerate([WHITE,PINE,WHITE]):box(m@T(-1.51+.19*i,y,0),.17,1.79,3.36,c)
    for i in range(5):box(m@T(-.38+.8*i,y,1.66)@Z(45),.25,.25,.035,'f5c372')

def parcel(f):
    k=clamp((f-17)/15)
    x=1.92-.026*min(f,17)-3.28*k
    return np.array([x,3.32-.49*k*k+.72*sin(pi*k)+.17*max(0,sin((f-32)*.43))*max(0,1-(f-32)/9),-5.36+.19*min(f,17)+3.15*k])

def opening(f):
    sleeper(f)
    box(T(-2.71,1.1,1.04),3.21,2.21,2.49,'8f5039',OAK,2)
    box(T(-2.71,2.24,1.04),3.37,.08,2.61,'ebc188',OAK,2)
    phone(T(-3.63,2.36,1.1)@X(-90),0,'Jax','live_result',1.01)
    p=parcel(f)
    gift(T(*p)@Z(-31*sin(pi*clamp((f-17)/15))),'12a298')
    lift=t(f,119,137)
    brass_chime(T(*(p+[-.08,.57+1.27*lift,.09]))@S(.64))
    trip=t(f,14,23)-t(f,29,48)
    hop=t(f,14,21)-t(f,26,37)
    u=min(f,17)
    pos=np.array([1.92-.026*u-.24*trip,3.06+.22*trip+.081*sin(f*.57),-6.96+.19*u+1.61*t(f,17,42)])
    if f>=105:pos=np.array([-.14,3.03,-.14])
    foot=pos+[-.56,.24-pos[1]+1.29*hop,.52+1.04*hop]
    star(T(*(foot+[0,-.16,.46]))@X(-82+83*hop)@Z(16*min(f,27)) if 15<=f<105 else T(.82,.14,-1.12)@X(-85) if f>=105 else T(1,.17,-3.18)@X(-85))
    reach=t(f,16,24)
    hands=[blend(p+[s*.83,0,0],pos+[2.06*s,1.24*trip,.51],reach) for s in (-1,1)]
    if f>=105:hands=[p+[.03,1.31+1.2*lift,0],None]
    family_joints('d',T(*pos),f,'smile' if f<15 else 'panic' if f<38 else 'wow',hands,yaw=-31*t(f,27,52),pitch=21*t(f,25,45),tilt=-12*trip,lean=-15*trip,feet=[foot,pos+[.51,.25-pos[1],-.4+.45*cos(.4*f)]])
    mom=T(-1.89,3.05+.024*sin(.17*f),-5.79)@Y(32)
    hands=[at(mom,s*(1.46-1.09*reach),-.71+1.94*reach,1.01) for s in (-1,1)]
    family_joints('m',mom,f,'wow' if f>=15 else 'smile',hands,yaw=12)
    if f<52:camera((-.8,3.17,-.97),9.18-.83*t(f,2,39),-14,23+11*t(f,13,34),0,.53)
    elif f<82:camera((-3.51,3.41,3.91),2.97-.27*t(f,52,79),0,3,-90,.46)
    elif f<105:camera((-.21,3.65,-3.73),6.41-.54*t(f,82,105),9,15,0,.54)
    else:
        k=.08*t(f,105,116)+.92*t(f,116,138)
        camera((-3.54+1.68*k,2.44+1.92*k,1.17),1.7+1.02*k,-33*k,77-42*k,0,.57)

B=np.array([.87,TOP+.038,1.78])
def glass_cover(m):
    for y,r in [(0,.78),(.02,.81),(1.48,.56)]:
        hoop(m@T(0,y,0)@X(90),r,.042,'d0f9ff')
    for s in (-1,1):
        for a in [-1,1]:
            link(at(m,s*.64,0,a*.43),at(m,s*.46,1.48,a*.32),.021,'97d6e4')
    ball(m@T(0,1.59,0),.31,.31,.31,'c9effe')

def clementine(p,f):
    m=T(*p)@Z((305-min(f,305))*12+12*sin(f*.18))
    ball(m,1.12,1.06,1.13,'ff770a')
    ball(m@T(.144,.54,.07)@Z(28),.51,.18,.23,'29a043')
    cyl(m@T(0,.54,0),.084,.18,.08,'835326')
    ball(m@T(-.26,.24,.425)@Z(-29),.13,.22,.051,'ffd288')

def iced_man(m,bitten):
    dough='be6428'
    ball(m,1.06,1.28,.34,dough)
    for s in (-1,1):
        ball(m@T(.41*s,-.79,0)@Z(27*s),.49,.99,.33,dough)
        if not (s==1 and bitten):
            ball(m@T(.65*s,.34,0)@Z(72*s),.45,1.06,.34,dough)
            box(m@T(.87*s,.42,.149)@Z(18*s),.095,.37,.06,WHITE)
        box(m@T(.46*s,-.9,.153)@Z(27*s),.39,.09,.044,WHITE)
    cyl(m@T(0,.997,0)@X(90),1.29,.34,1.29,dough)
    hoop(m@T(0,.997,.188),.53,.052,WHITE)
    for s in (-1,1):ball(m@T(s*.21,1.08,.21),.135,.156,.103,INK)
    for i in range(-4,5):
        ball(m@T(.059*i,.72+.009*i*i,.203),.091,.083,.07,WHITE)
    for j,c in enumerate(['e61931','04a267','ed2238']):
        ball(m@T(0,.32-.27*j,.19),.192,.184,.12,c)

def hotcakes(m,i):
    cyl(m,1.86,.265,1.86,'ffbd60')
    cyl(m@T(0,.117,0),1.82,.096,1.82,'ae4a19')
    cyl(m@T(0,.167,0),1.62,.013,1.62,'d67b2b')
    for k in range(5):
        a=2.13*i+k*2.31
        cyl(m@T(.59*cos(a),.179,.58*sin(a)),.155,.014,.145,'b26120')
    if i==9:
        cyl(m@T(0,.19,0),1.28,.031,1.31,'86351e')
        box(m@T(.08,.265,-.14)@Y(24),.6,.14,.55,'ffe672')

def roll(f):
    return keys(f,[(254,[-5.24,2.86,1.76]),(300,[-.51,2.86,1.76]),(307,[-.42,3.23,1.68]),(319,[-.83,4.91,1.39]),(333,[-1.19,3.85,1.54]),(347,[-1.27,4.05,1.56]),(360,[-1.88,3.18,1.64])])

def biscuit_pose(f):
    q=t(f,370,405)-t(f,475,505)
    return T(-1.44+.66*q,2.89+1.18*q,1.5-.53*q)@Z(-9+18*q)@Y(8*q)@S(.87)

def save(f):
    return keys(f,[(577,B),(599,B),(612,[1.76,2.81,1.46]),(626,[1.75,3.24,1.43]),(651,[1.58,3.11,1.32]),(685,B)])

def cakes(f,h):
    k=t(f,510,545)
    base=np.array([-4.8+3.35*k,TOP+.2,1.69])
    cyl(T(*base),2.65,.185,2.69,'00a68d')
    cyl(T(*(base+[0,.08,0])),2.51,.08,2.54,WHITE)
    for i in range(10):
        wobble=.01*i*i*(sin(f*.22)*.25*t(f,541,578)+1.08*t(f,562,609))
        p=base+[wobble,.26+i*.307,0]
        u=t(f,596+(9-i)*2,622+(9-i)*3)
        if i<3:u=0
        if i==9:
            finish=at(h,0,0,.944)
        else:finish=np.array([-.76+(i-3)*.427,TOP+.235+(i-3)*.052,2.02+.45*cos(i)])
        p=blend(p,finish,u)+[0,.42*sin(u*pi),0]
        angle=-10*wobble-44*sin(pi*u)
        hotcakes(T(*p)@Z(angle)@X(90*u if i==9 else -21*sin(u*pi))@Y(15*i),i)

def record_start(f):
    table()
    u=t(f,149,167)
    m=T(-1.85,3.04+.031*sin(.2*f),0)
    family_joints('m',m,f,'happy' if f>167 else 'smile',[None,[-.37,4.27-.24*u,1.54]],yaw=20,pitch=15)
    tripod(T(2.08,TOP-2.52,-1.53))
    if f>=166:draw('ball',T(-.65,3.75,2.13)@S(.21),'ff183c','',1,False)
    family_joints('d',T(1.76,3.05,0),f,'smile',[[.93,3.76,1.17],None],yaw=-25,hat=True)
    brass_chime(T(.92,2.84,1.31))
    k=t(f,147,181)
    camera((-.23,4.15-.36*k,.66+1.21*k),6.38-3.65*k,-11+14*k,7,0,.6)

def challenge(f):
    table()
    sleeper(f)
    a=t(f,196,210)-t(f,225,238)
    glance=t(f,420,447)-t(f,470,492)
    flinch=t(f,607,621)-t(f,629,647)
    offset=-.03+.79*t(f,570,613)-.28*t(f,645,685)
    dad=T(offset,3.1+.034*sin(.18*f)-.28*flinch,-.19)@Z(8*flinch)
    bell=save(f)
    c=keys(f,[(240,B),(257,B+[0,1.74,0]),(281,B+[2.81,1.76,0]),(298,B+[3.81,-.32,0])])
    if f<296:glass_cover(T(*c))
    mood='smile'
    left=at(dad,-1.14+1.14*a,-.32+1.52*a,1.34)
    right=at(dad,1.11,.24,1.51)
    pitch=10
    if f<254: right=blend(right,c+[0,1.68,0],t(f,228,241))
    if 254<=f<360:
        p=roll(f)
        clementine(p,f)
        right=c+[0,1.68,0] if f<281 else blend(c+[0,1.68,0],[1.54,2.82,1.27],t(f,280,297))
        catch=p+[0,-.746,0]
        catch[1]=max(2.619,catch[1])
        if f<307:catch=np.array([-.379,2.643,1.64])
        left=blend(left,catch,t(f,277,299))
        if 307<=f<=333:left[1]-=.85*sin((f-307)*pi/26)
        mood='panic' if 284<f<333 else 'happy' if f>=336 else 'wow'
        pitch=22-29*t(f,302,320)+23*t(f,320,339)
    if 360<=f<510:
        q=biscuit_pose(f)
        iced_man(q,f>=406)
        left=at(q,-.36,-.53,0)
        mood='yum' if 397<=f<=409 else 'wow' if f>409 else 'smile'
        pitch=7+9*t(f,377,402)-17*t(f,409,438)
        if 406<=f<432:
            dt=(f-406)/30
            for i in range(16):
                x=at(q,.79,.4,.09)+[1.7*dt*cos(i*4),dt*(1.96*sin(i*7)-10*dt),dt*.8]
                if x[1]>TOP:box(T(*x)@Z(i*29+326*dt),.083,.093,.056,'cf7937')
    if f>=510:
        grab=t(f,571,597)
        left=blend([-2.24+.58*t(f,518,548),3.71,1.22],bell+[-.58,.46,.08],grab)
        right=blend([.03,3.67+.4*sin(.19*f),1.23],bell+[.56,.5,.05],grab)
        mood='wow' if f<558 else 'panic' if f<620 else 'shut' if f<651 else 'smile'
        pitch=-13+34*t(f,563,586)-26*t(f,597,619)+12*t(f,655,678)
    brass_chime(T(*bell))
    h=family_joints('d',dad,f,mood,[left,right],yaw=-54*glance-13*(t(f,532,559)-t(f,566,586)),pitch=pitch,tilt=7*flinch,hat=True)
    if f>=510:cakes(f,h)
    if f>=653:
        u=t(f,653,683)
        mom=T(5.47-2.33*u,3.02+.1*sin(f*.53),-.42)@Y(-25)
        family_joints('m',mom,f,'laugh',[at(mom,-.23,1.12,1.02),None],yaw=-14)
    if f<240:
        camera((-.44,3.93,-.45),6.82,-4,13,0,.56)
    elif f<303:
        u=t(f,250,301)
        camera((.12-.63*sin(u*pi),3.31-.45*u,1.65),4.71-.97*u,1,16,0,.58)
    elif f<360:
        u=t(f,302,321)
        camera((-.37,3.06+.71*u,1.11),4.22+1.06*u,3,9,0,.54)
    elif f<439 or 473<=f<510:camera((-.51,3.78,-.37),6.15,-6,13,0,.6)
    elif f<473:camera((-3.42,3.63,-5.04),3.16,10,15,0,.52)
    elif f<569:camera((-.55,3.66,.36),6.67,-4,10,0,.53)
    elif f<612:
        k=t(f,568,602)
        camera((-.18+.86*k,4.37-.87*k,1.45),5.17-1.21*k,7,10,0,.57)
    else:
        k=t(f,641,690)
        camera((.55,4.06,.68),4.95+3.57*k,2,10,0,.58)

def thumbnail():
    if 'breakfast' not in texs:
        quarters(631)
        challenge(631)
        im=Image.fromarray(render()).resize((404,718),Image.Resampling.LANCZOS)
        texture('breakfast',im.crop((0,180,404,475)))

def dawn(f):
    if f>=862:thumbnail()
    quarters(f)
    gift(T(-2.05,.72,.2),'12a298')
    u=t(f,727,767)
    k=t(f,851,882)
    y=3.04+.03*sin(f*.27)+.31*sin(pi*t(f,867,889))
    p=np.array([-.88+.83*u,1.16+2.25*u-.51*k+.024*sin(.17*f),1.67])
    m=T(0,y-.63*(1-u),0)@X(14*(1-u))
    e='wow' if f<866 else 'laugh' if f<886 else 'smile'
    hands=[p+[s*.78,-.2,-.15] for s in [-1,1]]
    family_joints('j',m,f,e,hands,yaw=-14*t(f,882,895),pitch=19-22*k,tilt=5*sin(.23*f))
    n,pct=screens(f)
    v=T(*p)@X(-47*(1-u))@Z(8*(1-u))
    phone(v,n if pct==None else pct,'Jax','live_load' if pct!=None else 'live_result',1.28)
    if f>=862:
        flat(v@T(0,.18,.067),.61,.45,'breakfast')
        for i in range(55):
            q=(f-862)/30
            side=2*(i%2)-1
            box(T(side*(.87+i%9*.44)*q,4.38+(4.4+.65*(i%7))*q-8*q*q,-.23+sin(i*2))@Z(13*f+i*42),.19,.085,.064,[RED,BRASS,'15b6ad'][i%3])
    if f<773:camera((-.64+.64*u,2.3+1.63*u,.97),5.9-2.43*u,16-16*u,20-19*u,0,.57)
    else:
        r=t(f,773,800)
        camera((-.05,3.61-.68*r+.52*k,1.56),2.72-.86*r+2.59*k,0,1,0,.64)

def reunion(f):
    table()
    rise=t(f,946,952)
    startle=sin(pi*t(f,946,966))
    hug=t(f,1019,1049)
    squeeze=sin(pi*t(f,1048,1078))
    peel=t(f,985,1009)
    reach=t(f,966,986)
    shake=sin(.83*(f-941))*(t(f,937,943)-t(f,951,962))
    d=T(1.35-.57*hug,2.67+.47*rise+.29*startle-.19*hug+.029*sin(f*.23),-.14)@Y(-5-39*peel)@Z(5*hug)
    j=T(-1.94+1.39*hug,3.09+.035*sin(.16*f)+.16*squeeze,.08+.36*hug)@Y(26+35*hug)@Z(-8*hug)
    bell=keys(f,[(896,[-.38,2.35,1.72]),(914,[-.38,2.35,1.72]),(938,[-.8,3.27,1.74]),(955,[-.78,3.21,1.76]),(971,[-.38,2.35,1.72])])
    sounder=T(*(bell+[.13*shake,.19*abs(shake),0]))@T(0,1,0)@Z(33*shake)@T(0,-1,0)
    brass_chime(sounder)
    arms=[blend([.38,2.7+1.72*startle,1.31],at(j,0,.35,-.83),hug),blend([2.47,2.73+1.7*startle,1.36],[-.79,.11*squeeze+3.42,1.36],hug)]
    head=family_joints('d',d,f,rest_face(False) if not rise else 'panic' if f<975 else 'smile' if f<1033 else 'happy',arms,yaw=-24*rise+11*hug,pitch=33*(1-rise)-17*startle+8*peel,hat=True)
    stuck=at(head,0,-.02,.97)
    cake=blend(stuck,[-1.86,2.53,1.99],peel)
    hotcakes(T(*cake)@X(89*(1-peel))@Z(-11+11*peel),9)
    right=blend(at(j,1.43,-.56,.91),at(sounder,0,1.11,0),t(f,899,919))
    right=blend(right,cake+[-.69,.03,.07],reach)
    right=blend(right,at(d,-.25,.34,-.85),hug)
    left=blend(at(j,-1.43,-.19,.67),[.84,3.43+.1*squeeze,1.3],hug)
    family_joints('j',j,f,'smile' if f<945 else 'laugh' if f<971 else 'happy' if f>1034 else 'smile',[left,right],yaw=15,pitch=15-23*reach,tilt=9*hug)
    if f>1019:
        x=5.64-2.71*t(f,1020,1060)
        mom=T(x,3.06+.027*cos(.28*f),-.64)@Y(-37)@Z(11)
        family_joints('m',mom,f,'happy',[at(mom,-1.4,.05,.86),at(mom,.69,.32,1.15)])
    if f<933:
        v=t(f,896,925)
        camera((1.24-1.49*v,4.02-.36*v,1.01),3.11+3.23*v,-7,11,0,.58)
    elif f<979:camera((-.28,3.92,1.05),5.74+.34*startle,-4,6,0,.54)
    elif f<1021:camera((-.12-.33*peel,4.41-.13*peel,.87),4.97+.33*peel,1,7,0,.52)
    else:camera((-.21+.82*hug,4.1+.21*hug,.34),5.84+.49*hug,1+6*hug,6,0,.53)

def frame(f):
    if 720<=f<896:dawn(f)
    else:
        quarters(f)
        if f<139:opening(f)
        elif f<183:record_start(f)
        elif f<720:challenge(f)
        else:reunion(f)
    return render()
