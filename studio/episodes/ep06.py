"""The postcard and the ten-foot drop. Distance units are shared with the cast."""
from episodes.ep06_clock import *
from library.backlot import *
from bisect import bisect_right

# Square of paving from -5 to 5. Texture coordinates increase towards the stand.
N=1280
def pt(x,z):
    return round((x+5)*N/10),round((z+5)*N/10)

def grain(im,amount=6):
    a=np.asarray(im).astype(np.int16)
    n=np.random.default_rng(48).normal(0,amount,(N,N,1)).astype(np.int16)
    return Image.fromarray(np.clip(a+n,0,255).astype('uint8'))

@lru_cache(None)
def stone():
    im=Image.new('RGB',(N,N),'#aea7a5')
    p=ImageDraw.Draw(im)
    rng=random.Random(51)
    for i in range(8):
        for j in range(8):
            b=rng.randint(199,221)
            p.rectangle((i*160+2,j*160+2,i*160+158,j*160+158),(b,b-7,b-19),outline='#f1e6d8',width=2)
    return grain(im,5)

@lru_cache(None)
def sunset():
    im=stone().copy()
    p=ImageDraw.Draw(im)
    rnd=random.Random(189)
    def poly(xy,c):p.polygon([pt(*v) for v in xy],fill='#'+c)
    colors=['334bca','7f5fee','fb618b','ffac50','ffd778','75eeee','088aca','233890']
    for i in range(790):
        t=6.999*i/790
        a,b=map(lambda s:ImageColor.getrgb('#'+s),colors[int(t):int(t)+2])
        col=tuple(int(x+(y-x)*(t%1)) for x,y in zip(a,b))
        y=i+230
        p.line((181+rnd.randint(-13,13),y,1099+rnd.randint(-12,12),y),col,3)
    for j in range(55):
        x,y=rnd.randrange(200,1080),rnd.randrange(245,505)
        p.ellipse((x,y,x+4,y+4),'#fff3ab')
    p.ellipse((480,368,800,688),'#ffc465')
    p.ellipse((496,384,784,672),'#fff7b3')
    for s in (-1,1):
        def ridge(coords,c):poly([(s*x,z) for x,z in coords],c)
        ridge([(3.57,-1.3),(2.9,-1.9),(2.3,-1.1),(1.6,-1.47),(.3,.1),(3.57,.15)],'793b85')
        ridge([(3.57,-1.84),(2.94,-.98),(2.53,-1.24),(1.67,-.21),(.65,.09),(3.57,.21)],'342e70')
        ridge([(3.57,-1.84),(2.94,-.98),(3.42,-1.26)],'ffc2aa')
        ridge([(3.57,1.5),(2.4,1.9),(1.67,2.64),(.1,2.93),(3.57,3)],'15204d')
        for i in range(8):
            x=2.12+.19*i
            z=2.52-.132*i
            h=.5+rnd.random()*2.05
            for k in range(4):
                ridge([(x,z-h+k*h*.14),(x-.16-.04*k,z-.41*h+k*h*.15),(x+.16+.04*k,z-.41*h+k*h*.15)],'142352')
    for i in range(90):
        y=.12+rnd.random()*2.53
        x=rnd.uniform(-1,1)*(.65+y*.28)
        p.line([pt(x-.17,y),pt(x+.14,y)],rnd.choice(['#ffea90','#ff8b59','#ffdfda']),rnd.randint(1,7))
    for x,y in [(0,-1.96),(.61,-2.15),(-.53,-1.65)]:
        p.line([pt(x-.18,y-.07),pt(x,y),pt(x+.19,y-.11)],'#48234e',6)
    return grain(im,12)

# Project points below the pavement back along the sight rays of the phone.
MARK=(0,1.32,0)
WIDTH,LENS,ANGLE=8.5,.84,32
EY=MARK[1]+WIDTH/LENS*sin(radians(ANGLE))
EZ=WIDTH/LENS*cos(radians(ANGLE))
def project(x,d,z):
    k=EY/(EY+d)
    return k*x,EZ+k*(z-EZ)

@lru_cache(None)
def abyss():
    im=stone().copy()
    p=ImageDraw.Draw(im)
    rng=random.Random(640)
    n=64
    rim=[]
    for i in range(n):
        a=i*2*pi/n
        r=rng.uniform(.915,1.07)
        rim.append((r*3.96*cos(a),r*3.39*sin(a)))
    def layer(d,s=1):
        return [pt(*project(x*s,d,z*s)) for x,z in rim]
    def wash(poly,c):p.polygon(poly,'#'+c)
    for i,(x,z) in enumerate(rim):
        if i%3:continue
        path=[pt(x,z)]
        for j in range(1,6):
            path.append(pt(x*(1+.051*j)+rng.uniform(-.13,.13),z*(1+.056*j)+rng.uniform(-.14,.14)))
        p.line(path,'#fffdec',10)
        for k in range(5):p.line(path[k:k+2],'#282637',10-2*k)
    wash(layer(0,1.033),'fff9db')
    wash(layer(0,1.012),'34253d')
    wash(layer(0),'0e0724')
    outer=im.copy()
    # Far wall pillars, cut rock strata and radial joints occluded by the front lip.
    for i in range(32,64):
        j=(i+1)%n
        levels=[(0,1),(.17,.991),(.43,1.02),(1.0,1.02),(1.12,.972),(1.56,.962),(2.6,1.006),(4,.85),(6,.71)]
        shades=[['e2b589','ffdc98','c5936b'],['a04b3c','c06846','7f463e'],['6a3646','83434a','a24b41'],['f69d55','b65c40'],['752737','813940','57263f'],['401939','531938','35153b'],['28102b','230f32'],['130821','150923']]
        for t,(a,b) in enumerate(zip(levels,levels[1:])):
            hi,lo=layer(*a),layer(*b)
            corners=[hi[i],hi[j],lo[j],lo[i]]
            wash(corners,rng.choice(shades[t]))
            if t>=1:
                wash([hi[i],lo[j],lo[i]],rng.choice(shades[min(7,t+1)]))
            p.line([hi[i],lo[i]],'#2b152a',3)
            if t in (1,3):p.line([hi[i],hi[j]],'#ffc865',3)
    inside=Image.new('L',im.size)
    m=ImageDraw.Draw(inside)
    m.polygon(layer(0),255)
    im=Image.composite(im,outer,inside)
    p=ImageDraw.Draw(im)
    # Only render the subsurface inside the jagged footprint.
    for i in range(32):
        v,w=layer(0)[i:i+2]
        p.line([v,w],'#3d2137',7)
    # Shadow below the cliff cap. Pillars lose contrast with depth.
    dark=Image.new('RGB',im.size,'#130925')
    fade=np.clip((np.arange(N)-292)*.48,0,201).astype('uint8')
    shade=Image.fromarray(np.minimum(np.asarray(inside),fade[:,None]))
    im=Image.composite(dark,im,shade)
    p=ImageDraw.Draw(im)
    for x in (-1.04,1.04):
        a=1 if x>0 else -1
        wash([pt(x-.48*a,-1.33),pt(x+.49*a,-1.78),pt(x+.36*a,-1.28),pt(x-.21*a,-1.12)],'260d29')
        wash([pt(x-.42*a,-1.35),pt(x+.39*a,-1.69),pt(x+.26*a,-1.29),pt(x-.13*a,-1.25)],'ff7624')
        p.ellipse([pt(x-.069,-1.55),pt(x+.069,-1.27)],'#fff8ab')
    # Two curved rows of gums around an almost black throat.
    def mouth(x,y,rx,ry,col):
        p.ellipse([pt(x-rx,y-ry),pt(x+rx,y+ry)],'#'+col)
    for s,c in [(1.06,'381032'),(1,'a11246'),(.946,'eb3547'),(.886,'610831'),(.825,'150825'),(.61,'07051a')]:
        mouth(0,1.12,2.32*s,1.77*s,c)
    for i in range(34):
        a=i*2*pi/34
        r=rng.uniform(.27,.47)
        x=2.24*cos(a); z=1+1.72*sin(a)
        p.line([pt(x*.74,1+(z-1)*.74),pt(x*r,1+(z-1)*r)],'#311233',3)
    for i in range(22):
        a=(i+.5)*2*pi/22
        def gum(a):return pt(2.12*cos(a),1.12+1.6*sin(a))
        left,right,base=gum(a-.125),gum(a+.125),gum(a)
        k=.33 if i in (13,19,2,8) else rng.uniform(.54,.76)
        tip=pt(k*2.12*cos(a),1.12+1.6*k*sin(a)+.13)
        wash([left,base,right,tip],'ffe1ae')
        wash([left,base,tip],'fffbe1')
        wash([base,right,tip],'ffb17d' if sin(a)>0 else 'e59672')
        p.line([left,tip,right],'#672038',3)
        p.line([left,base],'#ffffff',5)
    # Foreground rim and chipped outline.
    front=layer(0)
    for i in range(32):
        x,z=rim[i];a,b=rim[i+1]
        wash([front[i],front[i+1],pt(a*.936,b*.936),pt(x*.936,z*.936)],rng.choice(['e69b6b','bb7365','f9c378']))
        p.line([front[i],front[i+1]],'#38233a',5)
    im=Image.composite(im,outer,inside)
    return grain(im,8)

def puddle(f):
    im=sunset().copy()
    if f<13:return im
    p=ImageDraw.Draw(im)
    a=phase(f,12,41)**.56
    rng=random.Random(241)
    for i in range(52):
        ang=i*2*pi/52
        r=rng.uniform(1,2.8)*a
        x,z=cos(ang)*r,-.65+sin(ang)*r*.69
        size=rng.uniform(.022,.115)*a
        p.ellipse([pt(x-size,z-size),pt(x+size,z+size)],'#130f25')
        if i%4==0:p.line([pt(0,-.65),pt(.83*x,-.65+.83*(z+.65))],'#130e1c',max(2,int(22*a)))
    p.polygon([pt(cos(i*pi/64)*a*(1.7+.13*sin(i*.49)), -.65+sin(i*pi/64)*a*(1.38+.16*cos(i*.73))) for i in range(128)],'#100d1e')
    for j in range(3):
        r=.92+j*.16
        p.arc([pt(-r*a,-.65-.81*r*a),pt(r*a,-.65+.81*r*a)],190+88*j,246+88*j,'#56506e',6)
    if f>=88:
        z=-.46+phase(f,88,113)*2.81
        for i in range(33):
            x=.33+i*.034
            p.line([pt(x,-.65),pt(x-.16,z+rng.random()*.31)],'#191325' if i%7 else '#36244a',7)
    if f>=162:
        for i in range(16):
            x=-.86-1.76*phase(f,167,197)
            p.line([pt(-.45,-.68+i*.051),pt(x-.16*sin(i),-.4+i*.051)],'#231931',8)
    return im

def ground(f):
    if f>=533 and 'done06' in texs:
        draw('plane',X(-90)@T(0,0,-.5)@S(10,10,1),'ffffff','done06',0,False)
        return
    if f<325:im=puddle(f)
    elif f<533:
        # Reveal the chalk work along the artist's stroke.
        im=puddle(241)
        progress=phase(f,325,377)*.33+phase(f,377,425)*.31+phase(f,472,533)*.36
        edge=round(N*progress)
        # Frame tightly on the advancing edge so no straight wipe crosses a face.
        if edge:
            stencil=Image.new('L',im.size)
            a=ImageDraw.Draw(stencil)
            a.polygon([(0,0)]+[(edge+int(29*sin(i*33)),i) for i in range(0,N+32,16)]+[(0,N)],255)
            im.paste(abyss(),(0,0),stencil)
    else:im=abyss()
    if 'chalk06' in texs:texs.pop('chalk06').release()
    texture('chalk06' if f<533 else 'done06',im)
    draw('plane',X(-90)@T(0,0,-.5)@S(10,10,1),'ffffff','chalk06' if f<533 else 'done06',0,False)

def plaza(f):
    sky()
    if 'limestone' not in texs:texture('limestone',stone())
    for i in range(-2,3):
        for j in range(-2,3):
            if i or j:draw('plane',T(10*i,0,10*j)@X(-90)@T(0,0,-.5)@S(10,10,1),'ffffff','limestone',0,False)
    ground(f)
    for i in range(-3,4):
        x=i*6.9
        kit('building-a',T(x,0,-18)@S(6.8,7+i%3,6.8))
        a=T(x,0,-13)
        box(a@T(0,3,0),6.84,6,2,['ffc092','f69a76','f9d98c'][i%3])
        for j in (-1,0,1):
            box(a@T(j*2,2,1),1.85,3.64,.08,'1c3651')
            box(a@T(j*2,2.5,1.05),1.7,2.35,.03,'3e7589')
            box(a@T(j*2,1.94,1.09),1.7,.08,.03,'fff8d9')
        for j in range(12):
            c='fff7dc' if j%2 else ['ed474a','159d87','fc922e'][i%3]
            box(a@T((j-5.5)*.55,4.1,1.67)@X(22),.552,.18,1.6,c)
            box(a@T((j-5.5)*.55,3.68,2.38),.552,.34,.12,c)
        lit_sign(a@T(0,5.17,1.05),3.5,.87,['BLOOM','STUDIO','CAFE'][i%3],'25344c')
    for side in (-1,1):
        for j in range(-2,3):
            x,z=side*(8.4+abs(j)*.72),j*5.5
            kit('tree_blocks',T(x,0,z)@S(4.25))
            box(T(x,.32,z),2.2,.64,2.2,'bd6d46')
            box(T(x,.72,z),2.36,.17,2.36,'ffd293')
            box(T(x,.86,z),2.03,.18,1.98,'589048')
            kit('building-a',T(18*side,0,z)@Y(-90*side)@S(6.5))
    for x in (-5.7,5.7):
        box(T(x,.34,-8.7),3.8,.68,1.7,'ffc798')
        for j in range(6):ball(T(x-1.45+.58*j,1,-8.7),1,1.3+.36*cos(j*6),1.3,'4bac56')
    for i in range(18):
        x=(i-8.5)*1.18
        box(T(x,7+.012*x*x,-9.5)@Z(-x),.59,.68,.035,['e73658','10bcca','ffaf0c'][i%3])

def can(m):
    cyl(m,1.42,1.52,1.42,'ff592c')
    cyl(m,1.44,.66,1.44,'ffeab2')
    for y in (-.74,.74):cyl(m@T(0,y,0),1.49,.118,1.49,'a5bac6')
    cyl(m@T(0,.81,0),1.36,.04,1.36,'100b1a')
    for j in range(5):
        a=m@Y(72*j)
        ball(a@T(0,-.04,.73),.26,.37,.047,'150f21')
        ball(a@T(0,.115,.73),.13,.21,.043,'150f21')

def pour(f):
    u=phase(f,0,13)-phase(f,39,64)
    m=T(-2.31,3.01,-2.92)@Y(15)
    a=69+14*u
    hand=arm(m,1,a,5)
    q=hand@T(0,-1,0)@X(a)@Y(-10)@T(.63,0,.18)@X(25+78*u)
    return m,hand,q

def spill(f):
    m,hand,q=pour(f)
    actor('a',m,'laugh' if f>22 else 'cool',turn=13,nod=5+7*sin(.34*f),sit=False,arm_pose={1:hand},arms=(31+13*sin(f*.27),0))
    can(q)
    actor('b',T(2.12,3.04,-2.78)@Y(-18),'laugh',turn=-13,nod=5+6*sin(.42*f),sit=False,arms=(53,11),out=(4,12))
    # The pail handle visibly joins the band to Mimi's mitten.
    link(point(hand,0,-.86,.1),point(q,-.63,.51,0),.075,'30203b')
    if 5<=f<45:
        tip=point(q,0,.81,.59)
        def drip(t):
            return tip*(1-t)+np.array([0,.02,-.65])*t+np.array([.052*sin(f*.54+t*5),.52,0])*4*t*(1-t)
        for j in range(22):
            u=j/21
            if u>phase(f,5,13) or u<phase(f,35,45):continue
            w=.34+.076*sin(j*.7-f*.75)+.065*sin(f*.34)
            ball(T(*drip(u)),w,.54,w,'0a0712')
        for j in range(30):
            k=((f+j*5)%14)/14
            if f-j%14<12 or f>36+j%9:continue
            ball(T(1.92*k*sin(j*52),2.9*k*(1-k),-.65+1.6*k*cos(j*52)),.12,.21,.12,'100b19')

def knee(x,z,yaw=0,lean=18):
    return T(x,0,z)@Y(yaw)@T(0,1.53,0)@X(lean)
def work(f,x,z,yaw,a=5,mood='sad',tool='',tear=0):
    base=T(x,0,z)@Y(yaw)
    m=knee(x,z,yaw,21)
    h=arm(m,1,a+4*sin(f*.38),20)
    actor('j',m,mood,nod=24-5*cos(f*.21),turn=22+6*sin(f*.15),tear=tear,arms=(15,0),arm_pose={1:h},sit=False,kneel=base)
    tip=point(h,0,-1,.24)
    if tool=='wipe':
        box(T(tip[0],.112,tip[2])@Y(12),1.17,.215,1.05,'ffc44e')
        for i in range(6):box(T(tip[0]-.4+.15*i,.09,tip[2]+.42),.13,.16,.26,'e28a36')
    if tool=='draw':
        pos=(tip[0],.075,tip[2]+.31)
        link(tip,pos,.115,'fff9d7')
        ball(T(*pos),.245,.15,.25,'ffffff')
        for j in range(13):
            k=(f+j)%11/11
            ball(T(pos[0]-.46*k,.05+.60*k*(1-k),pos[2]+.28*sin(j)*k),.041,.05,.041,'fff9ce')
    return tip

def stand():
    m=T(0,EY,EZ)@X(-ANGLE)
    for i in range(3):
        a=2*pi*i/3
        link((0,2.5,EZ),(1.22*sin(a),.03,EZ+1.22*cos(a)),.061,'26243b')
    cyl(T(0,(EY+1.43)/2,EZ),.138,EY-3.57,.138,'262337')
    box(m@T(0,-1.25,0),1.31,.27,.29,'141629')
    link((0,EY-1.15,EZ),point(m,0,-1.22,0),.094,'212735')
    phone(m,mode='off',w=1.34)
    ball(m@T(.34,1.04,-.105),.073,.073,.056,'ff3030')
    return m

def drag_pose(f):
    u=phase(f,88,113)
    return T(1.41-.16*u,3+.52*(1-phase(f,80,88)),-.58+2.81*u)@Y(-6)
def slap(f):
    t=phase(f,118,133)-phase(f,136,151)
    a=22+94*t
    poses=[]
    for s in (-1,1):
        m=T(s*(2.74-.75*t+.052*phase(f,141,160)*(f-141)),3.016+.07*sin(.39*f),-2.92)@Y(s*67*phase(f,142,161))
        hand=arm(m,-s,a)
        poses.append((m,hand))
    return poses
def opening(f,u):
    if f<80:
        spill(f)
        if f<44:
            # Jax kneels at the left edge.
            m=knee(-3.35,-.46,35,11)
            actor('j',m,'wow' if f<16 else 'panic',nod=14-42*phase(f,12,28),turn=14,sit=False,kneel=T(-3.35,0,-.46)@Y(35),arms=(19,7+57*phase(f,12,34)))
            camera((-.44,.69+u*1.05,-.66),8.56-.69*u,-5,45-24*u,0,.87)
        else:
            camera((-.63,3.82,-2.45),5.88-.79*u,-8,2-7*u,0,.85)
    elif f<117:
        m=drag_pose(f)
        # Isolate the dragging foot, with a single planted support leg.
        box(m@T(-.5,-1.82,0),.99,1.64,.99,'ea3b4d')
        box(m@T(-.5,-2.8,.03),.995,.4,1.08,'fff8ee')
        box(T(2.28,1.2,-.75),.99,1.64,.99,'ea3b4d')
        box(T(2.28,.2,-.72),.995,.4,1.08,'fff8ee')
        # Keep the trousers continuous above both shoes in the extreme close-up.
        box(m@T(-.5,.85,0),.99,3.7,.99,'ea3b4d')
        box(T(2.28,3.85,-.75),.99,3.7,.99,'ea3b4d')
        for j in range(9):
            k=clamp((f-88-j%4)/12)
            if 0<k<1:ball(T(.9+sin(j*4)*k*1.39,2.4*k*(1-k),-.51+cos(j*4)*k),.13,.18,.13,'151022')
        camera((.53,.42,-.68+1.84*u),3.54-.39*u,-61,32,0,.84)
    else:
        for i,(m,h) in enumerate(slap(f)):
            actor('ab'[i],m,'laugh',turn=24-48*i,nod=7+6*sin(.35*f),arms=(26,26),arm_pose={1-i:h},sit=False,leg=26*sin(.35*f)*phase(f,143,158))
        camera((0,3.91,-1.98),7.37+.98*u,0,9,0,.78)

def loss(f,u):
    if f<207:
        tip=work(f,-1.63-1.78*phase(f,167,197),-.73,0,22,'sad','wipe')
        camera((tip[0],.32,-.24),3.69-.49*u,-19,49,0,.81)
    elif f<247:
        m=knee(-1.52,-.69,0,7)
        actor('j',m,'sad' if f<216 else 'cry',nod=3+6*u,turn=8-13*u,tear=u,sit=False,kneel=T(-1.52,0,-.69))
        camera((-1.51,3.07,-.41),2.92-.83*u,6,5,0,.68)
    elif f<282:
        # Mirror the actual rig on the dark painted surface.

        camera((-.24,0,-.64),2.08+.27*u,0,74,0,.64)
    elif f<303:
        m=knee(-1.62,-.92)
        actor('j',m,'wow',turn=-14+38*u,nod=-4-47*u,arms=(0,36),sit=False,kneel=T(-1.62,0,-.92))
        camera((-1.62,3,-.34),2.74-.39*u,-4,1,0,.78)
    else:
        m=stand()
        camera((0,EY-.24,EZ),3.41-.85*u,180,-21,0,.85)

def paintwork(f,u):
    if f<425 or f>=472 and f<533:
        if f<377:x,z=-4.85+3.12*u,-1.08+.34*sin(u*5)
        elif f<425:x,z=-2.65+2.93*u,-2.36+.42*cos(u*6)
        else:x,z=-.88+2.47*u,1.93+.23*sin(9*u)
        tip=work(f,x,z,0,13,'wow','draw')
        for i in range(1,19):
            offset=i*.048
            box(T(tip[0]-offset,.012,tip[2]+.31+.04*sin(7*offset))@Y(14*cos(offset*7)),.082,.021,.081,'fff6cc')
        camera((tip[0],.44,tip[2]+.34),3.6-.72*u,6 if f<377 else -22,42 if f<425 else 28,0,.72)
    else:
        m=stand()
        if f<472:
            a=sin(f*.48)*(1-u)
            actor('j',T(-2.34,3.07+.17*abs(a),3.5+5.87*u)@Y(15+86*u),'wow',leg=31*a,arms=(22-52*a,22+52*a),sit=False,nod=-18*u)
            camera((-1.51,3.21+u,6.6+2*u),6.2-1.46*u,44,8,0,.89)
        else:
            actor('j',T(-2.32,3.04,9.91)@Y(128+33*u),'smile',turn=-18+31*u,nod=-22+17*u,sit=False,arms=(30,97+44*sin(u*8)))
            camera((-1.23,4.78,9.71),4.96-1.46*u,178,5,0,.72)

def rivals(f):
    go=phase(f,582,640)
    for i,s in enumerate((-1,1)):
        panic=phase(f,710+9*i,732+9*i)
        k=sin(f*.39+i*2.2)*(1-go)
        grab=phase(f,753,777)
        fall=phase(f,779+4*i,803+4*i)
        x=s*(2.11-.28*go-.47*grab+.13*fall)
        z=-8.4+4.59*go-.66*panic
        a=fall*88
        m=T(x,0,z)@Y(-s*(3+23*grab))@T(0,.53,0)@X(-a)@T(0,2.49+.09*abs(k),0)
        mood='panic' if panic>.36 else ('laugh' if f<646 else 'cool')
        arms=[25+21*k+panic*(101+sin(f*.54)*33),23-21*k+panic*(117+24*cos(f*.54))]
        poses={}
        if grab:
            poses[1-i]=arm(m,-s,139-55*grab,52*grab)
        actor('ab'[i],m,mood,turn=9*s*sin(f*.099),nod=5-12*panic+5*sin(f*.26)+24*fall,
              sit=False,leg=26*k,arms=arms,out=(10+13*panic,8+14*panic),arm_pose=poses)

def crowd(f):
    for i,(x,z,c) in enumerate([(-3.7,-5.9,'n'),(3.5,-5.8,'c'),(.1,-3.58,'k')]):
        u=clamp((f-834-3*i)/27)
        h=sin(u*pi)
        m=T(x,3.06+1.58*h+.046*sin(f*.4+i),z+h*.67)@Y(-x*5)@Z(h*(11-6*i))
        actor(c,m,'laugh',sit=False,leg=41*h,arms=(54+85*h,47+101*h),out=(28,21),nod=4+6*sin(.42*f))
    for i in range(6):
        m=T((i-2.5)*3.12,2.66+.04*sin(f*.37+i),-8.3)@S(.873)
        actor('fan'+str(i),m,'happy',sit=False,arms=(19,90+44*sin(f*.22+i)),out=(10,15))

def through(f,party=False):
    plaza(f)
    if party:crowd(f)
    else:rivals(f)
    camera(MARK,WIDTH,0,ANGLE,0,LENS)
    return render()

@lru_cache(None)
def lcd():
    image=Image.fromarray(through(689)).resize((540,1040))
    p=ImageDraw.Draw(image)
    p.rounded_rectangle((21,29,163,85),radius=13,fill='#e41a36')
    p.text((92,57),'● REC',font=font(30,False),anchor='mm')
    p.ellipse((223,923,317,1017),'#f12438','#fffafa',9)
    texture('finder06',image)
def viewfinder(f,u):
    lcd()
    plaza(f)
    rivals(f)
    q=stand()
    flat(q@T(0,0,.061),1.24,2.405,'finder06')
    actor('j',T(-2.17,3.05,8.92),'happy',nod=-16,sit=False,arms=(10,118+7*sin(.19*f)))
    camera((-.91*(1-u),EY-.63*(1-u),EZ),4.73-3.49*u,6*(1-u),23+9*u,0,.72)

def result(f,u):
    a=64+2.3*sin(.158*f)
    m=T(0,3.035,4.36)
    n,pct=screens(f)
    arms={i:arm(m,s,a,43) for i,s in enumerate((-1,1))}
    actor('j',m,'wow' if f<1011 else 'happy',nod=8-17*phase(f,1003,1036),arm_pose=arms,sit=False)
    q=m@T(0,.54-1.58*cos(radians(a)),.27+1.35*sin(radians(a)))@X(-6)
    phone(q,pct if pct!=None else n,'Jax','live_load' if pct!=None else 'live_result',1.126)
    v=phase(f,927,964)
    k=phase(f,1003,1049)
    camera(q[:3,3]+[0,.21-.55*v+1.02*k,0],2.88-1.11*v+.97*k,0,1,0,.74)

def sparrow(m,t):
    ball(m@T(0,.49,0),.91,.76,.73,'f79c23')
    ball(m@T(.141,.46,.112),.73,.61,.68,'ffe397')
    ball(m@T(.28,.91,0),.761,.768,.785,'ffc32d')
    box(m@T(.67,.868,0)@Z(34),.241,.181,.24,'f54818')
    for s in (-1,1):
        ball(m@T(.46,1.003,s*.311),.101,.13,.096,'241132')
        ball(m@T(-.17,.566,.321*s)@X(s*28*sin(t*2)),.72,.411,.201,'b96818')
        box(m@T(.05,.146,.19*s),.056,.26,.057,'aa4c18')
        box(m@T(.121,.051,.19*s),.23,.08,.088,'bc5517')
    box(m@T(-.46,.691,0)@Z(-28),.68,.19,.294,'663446')

def prod(f):
    a=1-phase(f,1109,1124)+phase(f,1129,1139)
    m=knee(-1.31,-2.13,0,24)
    h=arm(m,1,5+29*a,5)
    # The inside bottom corner settles against the pavement.
    y=min(point(h,x,-1,z)[1] for x in (-.49,.49) for z in (-.49,.49))
    return m,T(0,.015+.57*a-y,0)@h

def ending(f,u):
    if f<1105:
        k=(f-1052)/13
        x=(f-1052)*.13-3.52
        q=T(x,.41*abs(sin(pi*k)),.94)@Z(-7*sin(k*pi))@Y(18)
        sparrow(q,f*.43)
        camera((x*.72,.7,.94),4.89-.56*u,7,24,0,.91)
    elif f<1140:
        m,h=prod(f)
        actor('b',m,'wow',sit=False,nod=-5,turn=20,arm_pose={1:h},kneel=T(-1.31,0,-2.13))
        camera((-.41,.8+.46*u,-.92),3.96-.43*u,23,15,0,.86)
    else:
        k=phase(f,1140,1155)
        actor('j',T(.2,3.04,1.11),'cool' if f<1164 else 'wink',sit=False,turn=-11+14*u,nod=9-18*k,fold=k,arms=(79*k,78*k))
        camera((.21,4.021,1.11),4.45-1.22*u,-7,-9,0,.78)

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if 678<=f<758:return through(f)
    if 827<=f<927:return through(f if f<882 else 839+(f-882)*.5,True)
    if 637<=f<678:viewfinder(f,u)
    else:
        plaza(f)
        if f<162:opening(f,u)
        elif f<325:loss(f,u)
        elif f<582:paintwork(f,u)
        elif f<637:
            rivals(f)
            camera((0,3.38,-7.18+3.62*u),7.8-.57*u,2,2,0,.9)
        elif f<827:
            rivals(f)
            d=phase(f,777,816)
            camera((0,4.17-3.16*d,-4.48-1.2*d),6.47+2.43*d,2+11*d,5+31*d,0,.87)
        elif f<1052:result(f,u)
        else:ending(f,u)
    return render()
