"""One Quiet Bite. A family Christmas shot from the open side of one room."""
from library.shorts import *
from library.furnishings import floor_lamp, gift, bookcase, rug
from library.materials import OAK,FLOOR
from library.tabletop import tripod
from episodes.ep08_clock import *
from math import atan2, degrees

JAM='e32143'
MILK='fff5d9'
PINE='10735d'
SUN='ffc441'
TOP=2.29
TABLE=2.06
FIR=(3.83,0,-3.39)


def pulse(f,a,b,c,d):
    return phase(f,a,b)*(1-phase(f,c,d))

def between(a,b,t):
    t=np.asarray(t)
    return (1-t)*np.array(a)+t*np.array(b)

def shade(a,b,t):
    return ''.join('%02x'%round(i) for i in between(rgb(a),rgb(b),t)*255)

def star_points():
    return [(sin(i*pi/5)*(.52 if i%2 else 1),cos(i*pi/5)*(.52 if i%2 else 1)) for i in range(10)]

@lru_cache(None)
def shard(k):
    # Triangular wedges share an edge at the center so a cookie can split for real.
    name='wedge08'+str(k)
    pts=star_points()
    x,y=pts[k]
    a,b=pts[(k+1)%10]
    v=[];n=[];ids=[]
    def polygon(p,norm):
        start=len(v)
        v.extend(p)
        n.extend([norm]*len(p))
        ids.extend((start,start+1,start+2))
        if len(p)==4:ids.extend((start,start+2,start+3))
    for s in (-1,1):
        z=s*.113
        polygon([(0,0,z),(x,y,z),(a,b,z)],(0,0,s))
    for (x,y),(a,b) in [((x,y),(a,b)),((a,b),(0,0)),((0,0),(x,y))]:
        polygon([(x,y,-.113),(a,b,-.113),(a,b,.113),(x,y,.113)],unit([y-b,a-x,0]))
    geo(name,v,n,[(0,0)]*len(v),ids)
    return name

def ginger(m,r=.54,side=0,bite=0,topper=False):
    m=m@S(r)
    points=star_points()
    for i in range(10):
        if side and ((i<5)!=(side>0)):continue
        if bite and i in (0,9):continue
        if bite==2 and i in (1,2):continue
        draw(shard(i),m,SUN if topper else 'c96c23','',1 if topper else 0)
        if topper:continue
        x,y=points[i]
        a,b=points[(i+1)%10]
        link(point(m,.78*x,.78*y,.136),point(m,.78*a,.78*b,.136),.03*r,MILK)
        if not i%2:ball(m@T(.56*x,.56*y,.147),.139,.139,.107,JAM if i%4==0 else PINE)
    if not topper:
        for i in [-1,1]:
            if not side or i==side:
                ball(m@T(.14*i,.08,.142),.115,.122,.06,'43221f')
                ball(m@T(.21*i,-.05,.142),.12,.062,.051,'ed6b60')
                link(point(m,0,-.17,.147),point(m,.116*i,-.117,.148),r*.021,'672719')

def santa(h,f,crumb=False):
    hat=h@T(0,.71,0)@Z(6)
    draw('fir08',hat@S(.987,1.4,.987),JAM)
    ball(hat@T(0,.015,0),2.04,.47,1.99,MILK)
    ball(hat@T(.14,1.08,.036)@Z(-54),.69,1.22,.69,JAM)
    ball(hat@T(.59,1.24,.02),.56,.56,.56,MILK)
    for i in range(7):
        x=(i-3)*.177
        ball(h@T(x,-.671+.31*(x/.55)**2,.53-.38*x*x)@Z(31*x),.432,.85-.33*abs(x),.515,'fff6e8')
    for s in (-1,1):
        ball(h@T(s*.228,-.294,.706)@Z(-s*14),.61,.18,.194,'ffefd4')
    if crumb:
        for i,(x,y) in enumerate([(.24,-.72),(.39,-.581),(.19,-.88)]):
            if i==0 and f>=897:continue
            ball(h@T(x,y,.823-.27*x*x),.157 if not i else .083,.105,.092,'b75019')

def jax_dad(m,mood,f,hat=True,crumb=False,**kw):
    h=actor('d',m,mood,**kw)
    if hat:santa(h,f,crumb)
    return h

def jax_mom(m,mood,**kw):
    return actor('m',m,mood,**kw)

lathe('fir08',[(0,0,0,-1),(1,0,0,-1),(1,.025,.81,.59),(.05,1,.81,.59),(0,1,0,1)],24)
def lit_fir(f,m):
    cyl(m@T(0,.49,0),.62,.98,.62,'76442e')
    for i,(y,r,h) in enumerate([( .51,1.95,3.5),(1.89,1.62,3.09),(3.14,1.34,2.83),(4.26,1.03,2.6)]):
        draw('fir08',m@T(0,y,0)@S(r,h,r),['095347','0b6950','0a8158','129763'][i])
        for j in range(9):
            a=(j-4)*.355+i*.11
            q=m@Y(degrees(a))@T(0,y+.31+.12*cos(4*a),r*.943)
            if j%2==i%2:
                ball(q,.32,.33,.32,(JAM,SUN,'f4495a','ffcb44')[(i+j//2)%4])
                cyl(q@T(0,.165,0),.085,.081,.085,'f1ae44')
            else:
                v=.122+.048*sin(f*.095+3*j+i*2)
                draw('ball',q@S(v),'fff3a4','',1,False)
    ginger(m@T(0,6.95,0)@Y(-12),.63,topper=True)
    for i in range(4):
        gift(m@T(-1.41+.91*i,.5,1.53+.32*cos(i*4))@Y(i*22)@S(.7),[JAM,PINE,'f58246','188cb0'][i],i%2)

def window(f,m,t):
    box(m,5.22,5.31,.31,'653731')
    box(m@T(0,0,.182),5,5.08,.06,shade('193863','a4d9f1',t),'',1,False)
    for i in range(11):
        v=m@T(-2.22+.452*i,-2.37,.241)
        draw('fir08',v@S(.42,.8+.4*cos(i*21),.056),shade('0c2445','5095a4',t),'',1,False)
    for i in range(45):
        v=m@T(2.34*sin(37.31*i+.18*sin(.018*f+i)),2.44-(i*1.53+f*(.014+.002*(i%5)))%4.85,.269)
        draw('ball',v@S(.025+.017*(i%4)),'fff5db','',1,False)
    for i in (-1,0,1):
        box(m@T(i*2.41,0,.32),.146,5.13,.14,MILK)
        box(m@T(0,i*2.45,.32),4.91,.147,.14,MILK)
    for s in (-1,1):
        for j in range(5):
            cyl(m@T(s*(2.42+.195*j),0,.42+.057*cos(j*2.8)),.28,6.15,.37,'a82e49' if j%2 else 'ca3252')
    box(m@T(0,-2.61,.37),5.45,.22,.82,MILK)

def christmas_room(f,table=True):
    t=phase(f,649,714)
    for i in range(4):
        box(T(0,-.16,-6.6+4.36*i),32,.31,4.36,'f4cfac',FLOOR,2,False)
    box(T(0,6,-8.53),35,17,.32,shade('285475','87b3b8',t),'',0,False)
    for x in range(-13,14):
        box(T(x,1.16,-8.24),.983,2.3,.17,'173854')
    box(T(0,2.36,-8.16),30,.201,.19,'ffc694',OAK,2)
    window(f,T(-2.22,5.21,-8.19),t)
    bookcase(T(7.66,0,-7.14)@S(.88))
    floor_lamp(T(-6.55,0,-5.71))
    lit_fir(f,T(*FIR))
    rug(T(0,0,.55)@S(.9))
    for i in range(-12,13):
        x=i*.68;y=7.97+.42*cos(i*.58)
        link([x,y,-7.32],[x+.68,7.97+.42*cos((i+1)*.58),-7.32],.024,'3e281c')
        draw('ball',T(x,y-.116,-7.32)@S(.14,.217,.14),['ffaf60','fff6b4','ff5757'][i%3],'',1,False)
    if table:
        box(T(-1.41,TOP-.16,1.84),6.94,.32,2.22,'ffcb93',OAK,2)
        box(T(-1.41,TOP-.352,1.84),6.81,.105,2.16,'874729')
        for x in (-4.41,1.65):
            box(T(x,.96,1.97),.42,1.94,1.49,'a85532',OAK,2)
        box(T(-1.78,TOP+.018,1.86),1.21,.04,2.34,'ae2236')
        box(T(-1.78,TOP-.44,2.99),1.21,.94,.04,'ae2236')

def sleeping_face():
    if 'facesleep08' in texs:return
    im=Image.new('RGBA',(512,512))
    d=ImageDraw.Draw(im)
    for x in (169,343):d.arc((x-41,227,x+41,287),5,175,'#392337',13)
    d.ellipse((232,347,280,389),'#57303b')
    texture('facesleep08',im)

def winter_bed(f,wake=0):
    sleeping_face()
    m=T(-1.24,0,-4.73)
    box(m@T(0,1.16,0),7.09,1.88,3.24,'945638',OAK,2)
    box(m@T(0,2.07,0),7.22,.59,3.42,'fff4dd')
    box(m@T(-3.64,1.91,0),.27,3.81,3.34,'86452f',OAK,2)
    box(m@T(-1.54,2.57,.08)@Z(-6),2.13,.405,2.6,'eac6ad')
    # Rest on one side. The torso and head rotate as a unit and the quilt breathes.
    u=pulse(f,17,36,64,91)+pulse(f,332,373,390,410)+pulse(f,570,636,660,682)
    v=.038*sin(f*.115)+.04*u
    if wake<=0:
        mat=T(-1.05,3.15+v,-4.55)@Z(87)@Y(4)
        actor('j',mat,'sleep08',sit=False,arm_pose={1:mat@T(.21,-.31,-.38)},turn=3+18*u,nod=-7+8*u+1.2*sin(f*.16),roll=6+7*u,arms=(0,0))
    else:
        mat=T(-1.05-1.41*wake,3.16+.31*wake,-4.55)@Z(87*(1-wake))
        actor('j',mat,'sleep08' if wake<.5 else 'wow' if wake<.83 else 'smile',
              arm_pose={1:arm(mat,1,54,28)} if wake>.68 else {1:mat@T(.21,-.31,-.38)},sit=wake,turn=13*wake,nod=10*wake+3*sin(f*.21),arms=(48*wake,38*wake))
    x=.04+.26*wake
    box(T(x,2.937+v,-4.55),4.26-.52*wake,1.48,3.31,'b62641')
    for j in range(4):
        xx=x-1.97+.26*wake+j*.18
        box(T(xx,3.01+v,-4.55),.143,1.46,3.38,(MILK,'d94149',PINE,MILK)[j])
    for i in range(6):
        box(T(x-1.12+.5*i,3.04+v,-2.883)@Z(45),.176,.176,.03,SUN)

def cookie_plate(m):
    cyl(m,2.04,.118,2.04,'b7d5dd')
    cyl(m@T(0,.074,0),2.125,.089,2.125,'f7f2e6')
    cyl(m@T(0,.128,0),1.99,.035,1.99,'138270')
    cyl(m@T(0,.152,0),1.79,.032,1.79,'fffaf2')

def sweets(m):
    cookie_plate(m)
    for i,(x,z) in enumerate([(-.36,.12),(.38,.24),(.085,-.36)]):
        ginger(m@T(x,.26+i*.052,z)@X(-90)@Z(i*47),.474)

def present(f):
    t=phase(f,1,24)
    bump=pulse(f,19,23,23,29)
    m=T(-1.87+.76*t,3.04+.08*abs(sin(.28*f))*(1-t),-2.12+2.08*t)@Y(12)
    a=70+11*bump+4*sin(f*.14)
    arms={i:arm(m,s,a,23) for i,s in enumerate((-1,1))}
    p=m@T(0,.52-1.54*cos(radians(a)),1.62)@Z(7*bump+2*sin(f*.26))
    jax_dad(m,'smile' if f<19 else 'wow',f,False,sit=False,arm_pose=arms,turn=-29*phase(f,26,47),nod=15-16*phase(f,21,33),leg=27*sin(.28*f)*(1-t))
    gift(p,'cd263c',1)
    for s in (-1,1):
        for j in range(12):
            a=j*pi/6
            box(p@T(s*(.287+.282*cos(a)),.945+.15*sin(a)+.087*cos(a)+.17*bump,.0)@Z(s*(90+degrees(a))),.186,.052,.19,SUN)
    k=phase(f,4,32)
    jax_mom(T(2.57-.67*k,3.06+.043*sin(.2*f),-2.53+1.56*k)@Y(-21),'smile' if f<24 else 'wow',sit=False,turn=-17*k,
            arms=(28+82*k,19),leg=23*sin(.31*f)*(1-k))
    sweets(T(.71,TOP+.062,1.73))
    camera((-.52+.51*t,3.56+.57*t,.39),5.66+.66*t,-8+11*t,11-9*t,0,.59)

def channel(f):
    im=Image.new('RGB',(540,1030),'#fff8ec')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((34,51,126,116),17,'#f21d3e')
    d.polygon([(71,65),(71,104),(103,85)],'white')
    d.text((147,83),'Studio',font=font(55),anchor='lm',fill='#191e36')
    im.paste(headshots['Jax'].resize((127,127)),(46,199))
    d.text((199,243),'Jax',font=font(64),anchor='lm',fill='#24203a')
    d.text((270,428),'0',font=font(164),anchor='mm',fill='#18172b')
    d.text((270,553),'Subscribers',font=font(51),anchor='mm',fill='#19182a')
    d.rounded_rectangle((42,652,498,952),35,fill='#11695e')
    pts=[(270+138*x,811-137*y) for x,y in star_points()]
    d.polygon(pts,fill='#cf6c29',outline='#ffbe55',width=8)
    d.line([(270+96*x,811-96*y) for x,y in star_points()+[(0,1)]],fill='white',width=7)
    return screen_frame(im,'jax_cookie8')

def discovery(f):
    sweets(T(.77,TOP+.063,1.86))
    gift(T(-3.71,TOP+.572,1.83),JAM)
    p=T(-1.17,TOP+.107,1.925)@X(-90)@Z(8)
    viewer_phone(p,1.18,channel(f))
    u=pulse(f,95,113,121,137)
    m=T(-1.84,3.05,-.21)
    hand=arm(m,1,43+4*u,13+7*u)
    jax_mom(m,'sad',sit=False,arm_pose={1:hand},nod=29,turn=12)
    t=phase(f,92,137)
    camera((-1.03+.86*phase(f,119,141),TOP+.12,1.85),2.39-.77*phase(f,90,112)+1.48*phase(f,117,140),-3,77-9*t,0,.57)

def idea(f):
    u=phase(f,138,170)
    jax_mom(T(-3.04,3.02+.034*sin(.23*f),-.39)@Y(31),'sad' if f<162 else 'smile',sit=False,nod=13-12*u,arms=(14,56))
    jax_dad(T(.91,3.03+.035*sin(.19*f),-.043)@Y(-8),'sad' if f<150 else 'wow' if f<164 else 'smile',f,False,
            sit=False,nod=21-26*u,turn=7-47*u,arms=(32+75*u,25))
    sweets(T(.77,TOP+.063,1.86))
    gift(T(-3.71,TOP+.572,1.83),JAM)
    camera((.71-1.1*u,2.88+1.41*u,1.48-1.61*u),2.59+3.04*u,12-8*u,21-17*u,0,.57)

def start_cam(f):
    k=pulse(f,186,207,213,231)
    m=T(-3.15,3.06,-.11)@Y(14)
    h=arm(m,1,66+15*k,21*k)
    jax_mom(m,'smile' if f<210 else 'happy',sit=False,arm_pose={1:h},nod=14+3*sin(.16*f))
    # Place the tripod switch immediately under the inner edge of Mom's hand.
    touch=point(arm(m,1,81,21),-.3,-1,-.4)
    base=T(touch[0]+2.53,TOP-2.52,touch[2]-3.33+.37)
    tripod(base)
    led=base@T(-2.73,3.92,3.7)
    if f>=207:draw('ball',led@S(.185),'ff1032','',1,False)
    sweets(T(.54,TOP+.061,1.56))
    u=phase(f,185,231)
    camera(point(led,-.21, .29,-.28),3.54-1.72*u,25-10*u,10-6*u,0,.63)

def shush(who,f,m,t):
    # The inner top corner of the rotated hand covers the lower lip.
    h=arm(m,-1,61+54*t,28+26*t)
    pose={0:h}
    if who=='d':
        return jax_dad(m,'wow' if t>.6 else 'smile',f,sit=False,nod=3*sin(f*.21),arm_pose=pose,turn=-32*phase(f,277,295),arms=(0,22))
    return actor('j',m,'smile' if t>.49 else 'happy',sit=False,arm_pose=pose,nod=4+4*sin(.16*f))

def quiet(f):
    winter_bed(f)
    u=phase(f,236,260)
    v=pulse(f,248,265,275,292)
    shush('d',f,T(.323,2.96-2.36*(1-u)+.047*sin(f*.18),.05),v)
    sweets(T(.74,TOP+.07,1.84))
    camera((-.45-.34*phase(f,265,300),3.84,.27),4.68+.87*phase(f,269,301),-10,4,0,.62)

def rest(f):
    winter_bed(f)
    u=phase(f,56,92) if f<92 else phase(f,357,396) if f<396 else phase(f,624,655)
    camera((-2.55,3.15,-4.51),3.31-.92*u,9-9*u,21-10*u,0,.53)

def eating_pose(f,take):
    start,peak,end=[(304,329,352),(400,438,465),(472,512,536)][take]
    u=pulse(f,start,peak-3,peak+2,end)
    r=[.46,.81,1.51][take]
    big=take==2
    jitter=phase(f,peak,peak+3)*(1-phase(f,peak+4,peak+13))*sin(.64*f)
    m=T(0,3.04+.032*sin(.14*f)+.062*jitter,-.15)
    h=arm(m,-1,62+(37-7*take)*u,17+(23-10*take)*u)
    right=arm(m,1,58+(27*u if big else 0)-14*phase(f,524,543),13+4*u)
    grip=point(h,0,-.84,0)
    pos=grip+[.37+r*.16,.56,.252]
    mouth=point(m,0,1.32,.926)
    target=mouth+[-.055,-.64*r,.0]
    if big:target=mouth+[0,-.18,.31]
    place=between(pos,target,u)
    if big:
        place[0]=0
        place[1]+=1.08*pulse(f,475,492,497,510)
        place[2]+=.21
    return m,h,right,place,u,r,peak,jitter

def eating(f,take):
    m,h,right,place,t,r,hit,jitter=eating_pose(f,take)
    mood='wow' if f<hit-4 else 'yum' if f<hit+6 else 'wow' if take!=1 else 'happy'
    nod=9-12*t+7*jitter
    jax_dad(m,mood,f,True,f>=329,sit=False,nod=nod,turn=-26*phase(f,340,356) if take==0 else 2*sin(.2*f),arm_pose={0:h,1:right})
    k=phase(f,hit,hit+17)
    tilt=Z(8*sin(.125*f)*(1-t))
    if take<2:ginger(T(*place)@tilt,r,bite=int(f>=hit))
    else:
        for s in (-1,1):
            pos=place+[s*.76*k,-.3*k,0]
            pos[1]=max(3.18,pos[1])
            ginger(T(*pos)@Z(-s*29*k),r,s,int(f>=hit))
    if f>=hit:
        dt=(f-hit)/30
        for i in range(12):
            a=i*7.35
            v=.82+.41*(i%4)
            p=point(m,.04+dt*v*cos(a),1.24+dt*(2.33*sin(a)-9*dt),1.01+dt*v)
            if p[1]>TOP:box(T(*p)@Z(177*dt*a),.07,.065,.071,'d9772f' if i%3 else MILK)
    p=T(*plate_pos(f)[0])
    if take<2:sweets(p)
    else:cookie_plate(p)
    if take==0:
        v=phase(f,300,353)
        camera((-.27+.24*v,4.19+.26*v,.51),3.68-1.19*v,-13+11*v,8-5*v,0,.56)
    elif take==1:
        v=phase(f,396,470)
        camera((-.056,4.19,.41),4.31-1.06*v,19-20*v,4,0,.63)
    else:
        v=phase(f,525,556)
        camera((1.19*v,4.07-1.37*v,.78+.79*v),4.83-1.68*v,-6+21*v,6+13*v,0,.59)

def catcher(f):
    u=phase(f,536,572);up=phase(f,578,613)
    m=T(5.78-1.04*u,3.04-1.86*(u-up)+.043*sin(f*.21)*up,.152)@X(6*(u-up))
    h=arm(m,-1,47+31*u+7*up,5)
    return m,h,point(h,-.21,-1.002,.501)

def plate_pos(f):
    # Slide until the centre is beyond the table, fall under gravity and follow the catch.
    t=phase(f,529,557)
    v=clamp((f-557)/15)
    p=np.array([.86+1.31*t,TOP+.062,1.61])
    if f>=557:
        target=catcher(572)[2]+[0,.06,0]
        p=between(p,target,[v,v*v,v])
    if f>=572:p=catcher(f)[2]+[0,.06,0]
    return p,(-26*sin(pi*v)+2.2*sin(.46*f)*phase(f,572,580))

def save_plate(f):
    p,tilt=plate_pos(f)
    m,h,grip=catcher(f)
    u=phase(f,577,610)
    jax_mom(m,'wow' if f<609 else 'smile',sit=False,arm_pose={0:h},nod=12+18*phase(f,548,574)-31*u,
            turn=-33+11*sin(.094*f),arms=(0,41+35*u),leg=34*(1-u))
    dm=T(0,3.04+.037*sin(.15*f),-.15)
    jax_dad(dm,'happy' if f>=655 else 'wow',f,True,True,sit=False,nod=27-29*u,turn=38-72*u+67*phase(f,656,680),arms=(33,52-16*u))
    cookie_plate(T(*p)@Z(tilt))
    if f>=655:
        v=phase(f,655,699)
        camera((1.96-.92*v,4.07+1.91*v,.54-2.4*v),7.85-.81*v,1,3-8*v,0,.56)
    elif f<583:camera(p+[.29,.32,0],3.67-.23*phase(f,550,580),4,8+4*phase(f,557,577),-5*sin(pi*phase(f,548,580)),.59)
    else:camera((3.02-1.08*u,2.11+1.94*u,.54),3.82+4.05*u,18-22*u,10-7*u,0,.56)

def opening_day(f):
    k=phase(f,701,729)
    winter_bed(f,max(.0001,k))
    p=T(-2.45,2.51,-3.56)@X(-84)@Z(-79)
    phone(p,mode='off',w=.88)
    v=phase(f,705,740)
    jax_dad(T(1.24+2.47*v,3.06-.32*v,-5.61)@Y(-23),'wow',f,True,True,
            sit=False,nod=21*v,leg=27*sin(.34*f)*(1-v),arms=(14,52))
    camera((-.94-.93*k,3.75+.46*k,-4.14),7.38-1.93*k,1,12,0,.63)

def clue(f):
    t=phase(f,902,940)
    m=T(2.35-.49*t,3.04+.03*sin(f*.23),-3.65)@Y(-16)
    h=jax_dad(m,'wow' if f<925 else 'smile',f,True,True,sit=False,nod=5+5*sin(pi*t),turn=10,arms=(23,34))
    pos=point(h,.24,-.72,.809)
    dt=max(0,f-897)/30
    if 897<=f<921:
        q=pos+[-.56*dt,-.035-7*dt*dt,.43*dt]
        ginger(T(*q)@Z(480*dt),.197,1)
    camera((pos[0]-.28*t,pos[1]+.57*t-.146*sin(pi*phase(f,894,917)),pos[2]),1.46+2.43*t,4,1,0,.54)

def final_arms(m,f):
    t=phase(f,998,1014)
    lift=phase(f,977,994)
    hs=[arm(m,s,78+8*lift,31-15*t) for s in (-1,1)]
    pieces=[]
    for s,h in zip((-1,1),hs):
        center=point(h,-s*.34,-.94,.35)
        center[0]=m[0,3]+s*(.025+.63*t)
        pieces.append(T(*center)@Z(-s*(3+22*t)))
    return hs,pieces

def final_break(f):
    m=T(0,3.06+.043*sin(.19*f),-.11)
    hs,pieces=final_arms(m,f)
    actor('j',m,'smile' if f<1001 else 'happy',sit=False,nod=11-10*phase(f,998,1017),arm_pose=dict(enumerate(hs)))
    for s,g in zip((-1,1),pieces):ginger(g,.844,s)
    camera((0,3.68+.24*phase(f,987,1022),1.31),2.85+1.94*phase(f,985,1022),3-7*phase(f,977,1020),5,0,.59)

def together(f):
    u=phase(f,1021,1044)
    t=pulse(f,1038,1054,1058,1077)
    box(T(2.61,TOP-.16,1.84),4.39,.32,2.22,'ffcb93',OAK,2)
    box(T(2.61,TOP-.352,1.84),4.37,.105,2.16,'874729')
    for x in (-3.58,0,3.58):
        box(T(x,1.59,-.43),2.18,.33,1.89,'894130')
        box(T(x,.78,-.43),1.63,1.62,1.63,'874729')
    cookie_plate(T(.16,TOP+.065,1.92))
    m=T(0,2.78+.048*sin(f*.31),-.33)
    hs=[arm(m,s,78+13*u-55*phase(f,1047,1075),19-45*u+18*phase(f,1047,1075)) for s in (-1,1)]
    actor('j',m,'smile' if f<1048 else 'laugh',sit=True,turn=-17+32*phase(f,1035,1075),nod=7*sin(.21*f),arm_pose=dict(enumerate(hs)))
    for s,who in [(-1,'m'),(1,'d')]:
        q=T(3.58*s,2.84+.06*sin(f*.28+s),-.42)@Y(-s*21)
        a=arm(q,-s,77+26*t,8+26*t)
        mood='smile' if f<1044 else 'yum' if f<1059 else 'happy'
        if s>0:jax_dad(q,mood,f,True,True,sit=True,nod=5+6*sin(.2*f),arm_pose={0:a},arms=(0,30))
        else:jax_mom(q,mood,sit=True,nod=5+6*sin(.2*f),arm_pose={1:a},arms=(26,0))
        start=point(hs[(s+1)//2],s*.15,-.99,.46)
        end=point(a,s*.32,-.98,.13)
        end=between(end,point(q,0,1.08,1.07),t)
        pos=between(start,end,phase(f,1028,1043))
        ginger(T(*pos)@Z(-20*s),.741-.18*phase(f,1054,1064),s,int(f>=1054))
    camera((0,3.54,.11),6.38+3.51*phase(f,1022,1059),-2+7*phase(f,1021,1080),7,0,.54)

def frame(f):
    christmas_room(f,not (697<=f<976))
    if f<56:present(f)
    elif f<92 or 357<=f<396 or 624<=f<655:rest(f)
    elif f<138:discovery(f)
    elif f<184:idea(f)
    elif f<232:start_cam(f)
    elif f<300:quiet(f)
    elif f<357:eating(f,0)
    elif f<470:eating(f,1)
    elif f<548:eating(f,2)
    elif f<624 or 655<=f<697:save_plate(f)
    elif f<751:opening_day(f)
    elif f<880:camera(*stats(f,LOAD,REVEAL,screens(f)))
    elif f<940:clue(f)
    elif f<976:
        shush('j',f,T(0,3.03+.038*sin(f*.18),0),pulse(f,941,956,964,979))
        camera((-.14,4.37,.45),3.25-.49*phase(f,939,978),13,5,0,.53)
    elif f<1021:final_break(f)
    else:together(f)
    im=render()
    day=phase(f,654,712)
    return cv2.LUT(im,tone(round(100*day)))

@lru_cache(None)
def tone(day):
    v=np.arange(256,dtype=float)[:,None]
    a=day*.01
    return np.clip(v*(between([.97,.898,.944],[1.08,1.018,.954],a))+
                   between([3.,2.,8.],[3.,1.,0.],a),0,255).astype('uint8').reshape(256,1,3)
