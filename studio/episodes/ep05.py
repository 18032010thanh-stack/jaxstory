"""Zero Budget. Real street photography and the small film-club floor set."""
from episodes.ep05_clock import *
from library.backlot import *

def downtown(f):
    skyline(I,True)
    wreck(I,f)
    traffic(I,f)
    if f>=1:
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
    model(f,cut=f>=145)
    recorder()
    if f<145:
        if f<101:mimi(f)
        grab(f)
        actor('j',T(-2.03,3.02,-3.81),'panic',sit=False,turn=26,nod=15-11*phase(f,58,107),arms=(49,65))
    elif f<181:
        a=56+9*phase(f,143,160)-14*phase(f,162,181)
        p=hero_hold(T(-2.03,3.02,-3.81),a,'sad' if f<158 else 'cry',13-12*u,7+6*u,tear=1.25*u)
        at=p[:3,3]+[0,.3+.48*u,0]
        camera(at,2.22+1.97*u,3,13,0,.57)
        return
    if f<101:
        camera((.42,.84+1.79*u,.09),3.56+6.89*u,9,24-6*u,0,1.11)
    elif f<145:
        camera((2.89,2.24+1.69*phase(f,102,128),-2.65),4.57-1.11*u,22,9,0,.72)
    else:
        # Reverse. They turn towards the owner of the little street and mock his zero.
        for s,code in [(-1,'a'),(1,'b')]:
            lag=(s+1)*4
            laugh=phase(f,180+lag,190+lag)
            r=sin(.51*f+lag)*laugh
            m=T(s*2.063,3.032+.072*r,-.35)@Y(180+s*14)
            actor(code,m,'laugh',sit=False,arms=(47+31*r,86+8*r),out=(8,17),
                  turn=s*31*(1-phase(f,182+lag,202+lag)),roll=s*6*r,nod=12-19*laugh+9*r)
        camera((0,4.11,-.35),7.47-.65*u,180,1,0,.88)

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
    d.text((1094,316),'TAKE 01',font=font(51),anchor='rm',fill='#ffe775')
    d.rounded_rectangle((40,745,1100,768),11,'#655b6a')
    d.rounded_rectangle((40,745,40+int(1059*phase(f,291,339)),768),11,'#ff4b4b')
    if 'take05' in texs:texs.pop('take05').release()
    texture('take05',screen)

def loss(f,u):
    model(f,cut=True)
    if f<253:
        a=phase(f,214,238)
        m=T(-1.41,2.06+.06*sin(f*.16),-2.7)@Y(21)
        actor('j',m,'cry' if f<237 else 'sad',nod=34-26*a,turn=-8+16*u,
              arms=(60,24+43*a),sit=False,kneel=T(-1.41,0,-2.7)@Y(21),tear=1.65-u)
        q=arm(m,1,24+43*a)
        kit('building-c',q@T(0,-1.07,.06)@X(24+43*a)@Z(-21*a)@T(0,-.54,0)@S(.69,.64,.72))
        recorder()
        camera((-.81,2.31+.39*u,-1.85),4.88-1.22*u,7,14,0,.7)
    elif f<292:
        recorder()
        draw('ball',T(-.24,.785,2.766)@S(.086),'ff2033' if (f//6)%2 else '7e1523','',1)
        # A focus pull from the tally lamp to the startled filmmaker.
        s=phase(f,264,290)
        m=T(.04,1.99,4.28)@Y(180)
        actor('j',m,'sad' if f<267 else 'wow',sit=False,kneel=T(.04,0,4.28)@Y(180),turn=8-8*s,nod=21-12*s,arms=(40+16*s,53))
        camera((.04,.748+2.34*s,2.98+1.11*s),1.73+1.94*s,167,8-11*s,0,.76)
    elif f<340:
        recorder()
        flat(T(.04,.61,3.218),.72,.505,'take05')
        camera((.04,.61,3.19),1.11-.666*u,0,1,0,.57)
    else:
        recorder()
        act=phase(f,348,364)
        actor('j',T(.04,2+.09*act,4.28)@Y(180),'wow' if f<358 else 'happy',sit=False,
              kneel=T(.04,0,4.28)@Y(180),nod=11-16*act,turn=11-19*act,arms=(34,27+116*act),out=(12,21))
        camera((.04,3.51,4.28),2.27+.84*u,180,-6,0,.74)

def giant(f):
    skyline(I,True)
    wreck(I,59)
    u=phase(f,582,624)
    m=T(.96,8.84+.23*sin(.37*f),-3.17)@Y(-8)@S(2.92)
    actor('a',m,'laugh',sit=False,arms=(56+62*u,102+29*sin(.22*f)),out=(13,23),turn=6+8*sin(.25*f),nod=20+4*sin(f*.34))
    camera((.55,10.97+1.85*u,-2.69),11.6-3.27*u,3,-24,0,.83)
    return render()


# Workbench. The arm and model share an anchor until the roof seats.
def assembly(f):
    setting=f<420
    a=phase(f,380,406) if setting else phase(f,424,445)
    b=phase(f,407,418) if setting else phase(f,446,456)
    angle=72-(37 if setting else 41)*a+27*b
    m=T(.27,2.016,-2.43)
    q=arm(m,1,angle,28)
    palm=q@T(0,-1.003,0)
    return m,q,palm[:3,3],a,b

def bench(f,u):
    model(f,broken=False,cut=True)
    recorder()
    if f<458:
        m,q,hand,a,b=assembly(f)
        lock=406 if f<420 else 445
        pos=assembly(lock)[2]
        h=hand if f<lock else pos
        actor('j',m,'happy' if b>.3 else 'smile',sit=False,kneel=T(.27,0,-2.43),nod=15+10*a-12*b,
              turn=18-8*a,arm_pose={1:q},arms=(35+26*a,0))
        if f<420:
            height=pos[1]-BASE
            kit('building-h',T(*h)@T(0,-height,0)@S(.73,height/1.293,.73))
            lit_sign(T(*h)@T(0,-height*.45,.38),.59,.16,'PLAZA','147c71')
        else:
            scale=(pos[1]-BASE)/1.32
            tread(T(pos[0],BASE,pos[2])@S(scale))
            barrel(T(*h)@S(scale)@T(.08,-.62,.461))
            paper(T(1.96,.317,-.92)@Z(90)@S(.62))
            for j in range(3):box(T(2.68,.252+j*.013,-1.54)@Y(11*j),.69,.011,1.26,'ffe9bc')
        camera((1.13,2.07-.56*a+.29*b,-1.39),3.64-.89*u if f<420 else 3.27-.88*u,26 if f<420 else -21,8+11*u,0,.75)
    else:
        # A practical low-angle camera and a miniature actor on the real board.
        z=-.82+1.69*u
        q=T(.014,BASE+.026,z)@S(.497)
        toy(q)
        actor('j',q@T(0,1.82,-.52)@S(.449),'smile',sit=False,arms=(93,118+22*sin(.4*f)))
        m=T(-1.154,2.02,-1.87+1.69*u)
        a=arm(m,1,12,11)
        actor('j',m,'happy',sit=False,turn=21,nod=22,arm_pose={1:a},kneel=T(m[0,3],0,m[2,3]),arms=(49,0))
        camera((-.19,1.41,1.09),3.87-.83*u,34,15,0,.93)

@lru_cache(None)
def cut_monitor():
    # Three real takes in the edit, kept within the editor display.
    plates=[downtown(40),giant(612),defense(654)]
    return [Image.fromarray(p).resize((232,412),Image.Resampling.LANCZOS) for p in plates]

def timeline(f,u):
    shots=cut_monitor()
    im=Image.new('RGB',(1120,649),'#13233d')
    d=ImageDraw.Draw(im)
    im.paste(shots[min(2,int(u*4))],(444,35))
    d.text((47,68),'JAX  /  CUT 01',font=font(35),fill='#6cdcf7')
    d.text((47,173),'ZERO',font=font(87),fill='white')
    d.text((47,253),'BUDGET',font=font(81),fill='#ffc436')
    for i,shot in enumerate(shots):
        for j in range(5):im.paste(shot.resize((58,101)),(40+350*i+60*j,502))
    d.line((46+1002*u,477,46+1002*u,621),'#ff5446',10)
    d.rounded_rectangle((744,185,1070,288),40,'#15b690' if f>=521 else '#fe3044')
    d.text((907,236),'POSTED!' if f>=521 else 'UPLOAD',anchor='mm',font=font(49),fill='white')
    x=878+116*(1-phase(f,498,521))
    y=260+121*(1-phase(f,498,521))
    d.polygon([(x,y),(x+14,y+76),(x+31,y+52),(x+58,y+45)],'white','#10213b',5)
    if 'editing05' in texs:texs.pop('editing05').release()
    texture('editing05',im)

def editing(f,u):
    box(T(0,2.53,0),8,.22,4,'ce9c67','oak_veneer_01',2)
    kit('computerScreen',T(-2,2.65,.01)@S(10.18))
    box(T(0,4.48,.034),4.01,2.41,.098,'1d2336')
    flat(T(0,4.48,.089),3.89,2.25,'editing05')
    kit('computerKeyboard',T(-1.71,2.65,1.61)@S(9.11))
    kit('computerMouse',T(1.67,2.65,1.64)@S(8.84))
    camera((0,4.15+.24*u,0),5.14-1.22*u,-11,7,0,.72)

def defense(f):
    skyline(I,True)
    wreck(I,57)
    t=phase(f,624,665)
    pos=T(-.16,.025,-1.66+2.27*t)
    toy(pos,36*phase(f,640,662))
    q=pos@T(-.09,1.84,-.565)@S(.527)
    actor('j',q,'smile' if f<656 else 'wow',sit=False,turn=7-15*t,nod=-14-7*t,arms=(82,60+96*phase(f,639,654)),out=(6,19))
    camera((-.08,1.264+.47*t,pos[2,3]),3.81-.99*t,-23,-7,0,.79)
    return render()

def rocket(f,u):
    skyline(I,True)
    wreck(I,57)
    # The return angle looks over the tank along the street to the towering face.
    boss=T(.16,8.84,-6.51)@S(2.92)
    actor('a',boss,'laugh',sit=False,turn=4*sin(f*.3),nod=17,arms=(85,121+17*sin(f*.32)),out=(21,10))
    pos=T(0,.045,3.52)@Y(180)
    toy(pos,46,.7*sin(pi*u))
    actor('j',pos@T(0,1.88,-.52)@S(.52),'happy',sit=False,arms=(101,106))
    def path(t):return (.198+.41*sin(pi*t),2.12+11.29*t,2.75-7.41*t)
    t=clamp((f-667)/25)
    q=T(*path(t))
    paper(q@X(-33)@Y(720*t)@S(1.33))
    for i in range(17):
        z=t-i*.028
        if z<=0:continue
        w=(.12+.05*sin(i*24))*(1-i/17)
        ball(T(*path(z)),w,w,w,'fff0b3')
    camera((0,3.18+9.12*u,1.31-5.67*u),6.41-.93*u,7,-17,0,.83)
    return render()

def payoff(f,u):
    skyline(I,True)
    m=T(.16,8.84,-6.51)@S(2.92)
    t=phase(f,693,701)
    r=phase(f,703,726)
    h=actor('a',m,'panic',sit=False,nod=17-38*t+22*r,roll=9*t-12*r,turn=4-9*r,arms=(85+65*t,121+37*t),out=(17,10))
    # A paper party rocket becomes a red clown nose on contact.
    ball(h@T(0,-.044,.77),.26+.39*t,.26+.39*t,.3+.39*t,'f22e36')
    ball(h@T(-.096,.029,.921+.149*t),.067,.073,.06,'ffcab0')
    for i in range(41):
        a=i*6.93
        v=(f-693)/30
        x=sin(a)*v*(3+i%6)
        y=cos(a)*v*5-3*v*v
        z=3.61+sin(i*6.6)*v
        box(T(x,13.31+y,z-7.3)@Z(i+124*f)@Y(45*i),.083,.286,.076,['fe3745','ffc41f','35bde5','ddffcc'][i%4])
    camera((.16,13.5,-4.5),4.61+2.55*u,0,-6,0,.66)
    return render()


def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if f<58:return downtown(f)
    if 292<=f<340:street_recording(f)
    if 582<=f<624:return giant(f)
    if 496<=f<535:timeline(f,u)
    if 535<=f<582:return downtown(11+f-535)
    if 624<=f<666:return defense(f)
    if 666<=f<693:return rocket(f,u)
    if 693<=f<731:return payoff(f,u)
    workshop()
    if f<216:bullies(f,u)
    elif f<376:loss(f,u)
    elif f<496:bench(f,u)
    elif f<535:editing(f,u)
    else:raise ValueError(f)
    return render()
