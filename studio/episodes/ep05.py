"""Zero Budget. Real street photography and the small film-club floor set."""
from episodes.ep05_clock import *
from library.backlot import *

def downtown(f):
    skyline(I,True)
    wreck(I,f)
    traffic(I,f)
    if f>=0:
        b=boot(f)
        shoe(b)
        box(b@T(0,1.2,0),.992,1.64,.99,'212036')
    r=sin((f-45)*2.4)*max(0,1-abs(f-45)/12)
    camera((.15,1.55+.14*phase(f,0,36)+.12*r,-.3),6.26-.51*phase(f,0,56),0,-8.2,1.6*r,.91)
    return render()

def hero_hold(m,angle,mood='sad',turn=0,nod=8,state=(0,None),tear=0,twist=0):
    arms={i:arm(m,s,angle,43) for i,s in enumerate((-1,1))}
    actor('j',m,mood,turn=turn,nod=nod,arm_pose=arms,sit=False,tear=tear)
    q=m@T(0,.54-1.58*cos(radians(angle)),.27+1.35*sin(radians(angle)))@X(-6)@Z(twist)
    n,pct=state
    phone(q,pct if pct!=None else n,'Jax','live_load' if pct!=None else 'live_result',1.126)
    return q

def mimi(f):
    u=phase(f,57,91)
    k=sin(f*.43)*phase(f,72,109)
    turn=phase(f,105,131)-phase(f,152,181)
    m=T(CENTER*RATIO+.5,BASE+3.04+.05*k,-.66*RATIO)
    actor('a',m,'laugh',sit=False,turn=-27*u+65*turn,nod=24-11*u+4*k,arms=(43+35*u,56+25*k),out=(22,19))
    shoe(T(CENTER*RATIO,BASE+.051,-.66*RATIO))
    shoe(T(CENTER*RATIO+1,BASE+.051,-.66*RATIO))

def tower_hand(f):
    u=phase(f,98,126)
    squash=phase(f,126,135)
    m=T(3.69,3.021+.044*sin(f*.59),-3.7)
    a=arm(m,-1,12+86*u,0)
    t=a@T(0,-1.02,0)@X(12+86*u)
    return m,a,t,squash

def grab(f):
    m,a,t,k=tower_hand(f)
    actor('b',m,'laugh' if f>=125 else 'smile',sit=False,turn=-24+5*sin(f*.32),nod=25-23*phase(f,101,126),arm_pose={0:a},arms=(0,27+85*phase(f,115,133)))
    base=t@T(0,-1.96+.94*k,0)
    kit('building-m',base@Z(7*k)@S(.584,.62*(1-.48*k),.584))
    if k>0:
        for i in range(20):
            w=clamp((f-126-i%4)/19)
            box(t@T((1+i%3*.21)*sin(i*6.91)*w,-1.13+sin(w*pi)*.52-1.76*w*w,cos(i)*w)@X(w*393+i*31),.16,.1,.19,['93bdd4','ffe3ab','c68f52'][i%3])

def bullies(f,u):
    model(f)
    recorder()
    if f<145:
        mimi(f)
        grab(f)
        actor('j',T(-2.03,3.02,-3.81),'panic',sit=False,turn=26,nod=15-11*phase(f,58,107),arms=(49,65))
    elif f<181:
        a=60+20*phase(f,143,160)-15*phase(f,162,181)
        p=hero_hold(T(-2.03,3.02,-3.81),a,'sad' if f<158 else 'cry',13-12*u,12+13*u,tear=1.25*u)
        at=p[:3,3]+[0,.3+.48*u,0]
        camera(at,2.22+1.97*u,3,5,0,.57)
        return
    if f<101:
        camera((.42,.84+1.79*u,.09),3.56+6.89*u,9,24-6*u,0,1.11)
    elif f<145:
        camera((2.89,2.24+1.69*phase(f,102,128),-2.65),4.21-1.13*u,8,5,0,.72)
    else:
        # Reverse. They turn towards the owner of the little street and mock his zero.
        for s,code in [(-1,'a'),(1,'b')]:
            lag=(s+1)*4
            laugh=phase(f,180+lag,190+lag)
            r=sin(.51*f+lag)*laugh
            m=T(s*1.847,3.032+.072*r,-.35)@Y(180-s*14)
            actor(code,m,'laugh',sit=False,arms=(47+31*r,86+8*r),out=(8,17),
                  turn=-s*25*(1-phase(f,182+lag,202+lag)),roll=s*6*r,nod=12-19*laugh+9*r)
        camera((0,4.11,-.35),6.32-.61*u,180,-5,0,.88)

def street_recording(f):
    if f<322:
        im=downtown(15+f-292)
    else:
        im=giant(f-322+584)
    preview=Image.fromarray(im).resize((450,800),Image.Resampling.LANCZOS)
    screen=Image.new('RGB',(1140,800),'#101824')
    screen.paste(preview,(345,0))
    d=ImageDraw.Draw(screen)
    d.polygon([(57,62),(57,129),(114,95)],fill='white')
    d.text((47,188),'PLAY',font=font(48),fill='white')
    d.text((1094,88),'TAKE 01',font=font(51),anchor='rm',fill='#ffe775')
    d.rounded_rectangle((40,745,1100,768),11,'#655b6a')
    d.rounded_rectangle((40,745,40+int(1059*phase(f,291,339)),768),11,'#ff4b4b')
    if 'take05' in texs:texs.pop('take05').release()
    texture('take05',screen)

def loss(f,u):
    model(f)
    if f<253:
        a=phase(f,214,238)
        m=T(-1.41,2.06+.06*sin(f*.16),-2.7)@Y(21)
        actor('j',m,'cry' if f<237 else 'sad',nod=34-26*a,turn=-8+16*u,
              arms=(60,24+43*a),sit=False,kneel=T(-1.41,0,-2.7)@Y(21),tear=1.65-u)
        q=arm(m,1,24+43*a)
        kit('building-c',q@T(0,-1.07,.06)@X(24+43*a)@Z(-21*a)@T(0,-.54,0)@S(.69,.64,.72))
        recorder()
        camera((-.81,2.31+.39*u,-1.85),4.69-1.01*u,10,9,0,.7)
    elif f<292:
        recorder()
        # A focus pull from the tally lamp to the startled filmmaker.
        s=phase(f,264,290)
        m=T(.04,1.99,4.28)@Y(180)
        actor('j',m,'sad' if f<267 else 'wow',sit=False,kneel=T(.04,0,4.28)@Y(180),turn=8-8*s,nod=31-18*s,arms=(40+16*s,53))
        camera((.04,.748+2.34*s,2.98+1.11*s),1.73+1.94*s,167,8-18*s,0,.76)
    elif f<340:
        recorder()
        flat(T(.04,.61,3.216),.72,.505,'take05')
        camera((.04,.61,3.19),1.11-.666*u,0,1,0,.57)
    else:
        recorder()
        act=phase(f,348,364)
        actor('j',T(.04,2+.09*act,4.28)@Y(180),'wow' if f<358 else 'happy',sit=False,
              kneel=T(.04,0,4.28)@Y(180),nod=24-29*act,turn=11-19*act,arms=(34,27+116*act),out=(12,21))
        camera((.04,3.51,4.28),2.27+.84*u,180,-6,0,.74)

def giant(f):
    skyline(I,True)
    wreck(I,59)
    u=phase(f,582,624)
    m=T(.96,8.84+.23*sin(.37*f),-3.17)@Y(-8)@S(2.92)
    actor('a',m,'laugh',sit=False,arms=(56+62*u,102+29*sin(.22*f)),out=(13,23),turn=6+8*sin(.25*f),nod=28+7*sin(f*.34))
    camera((.55,10.97+1.85*u,-2.69),10.7-3.83*u,3,-38,0,.83)
    return render()

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if f<58:return downtown(f)
    if 292<=f<340:street_recording(f)
    if 582<=f<624:return giant(f)
    workshop()
    if f<216:bullies(f,u)
    elif f<376:loss(f,u)
    else:raise ValueError(f)
    return render()
