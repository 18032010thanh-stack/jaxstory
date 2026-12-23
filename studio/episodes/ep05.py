"""Zero Budget. Real street photography and the small film-club floor set."""
from episodes.ep05_clock import *
from library.avenue05 import *

def downtown(f):
    canyon()
    wreck(I,f)
    city_cars(f)
    commuters(f)
    if f>=40:
        b=boot(f)
        shoe(b)
        box(b@T(0,2.35,0),.992,3.94,.99,'212036')
    r=sin((f-69)*2.4)*max(0,1-abs(f-69)/10)
    u=phase(f,0,61)
    camera((1.32-.68*u,1.34+.24*u+.079*r,-.3),7.36-1.89*u,-9+6*u,-7.7,1.28*r,.823)
    return render()

def hero_hold(m,angle,mood='sad',turn=0,nod=8,state=(0,None),tear=0,twist=0):
    arms={i:arm(m,s,angle,43) for i,s in enumerate((-1,1))}
    actor('j',m,mood,turn=turn,nod=nod,arm_pose=arms,sit=False,tear=tear)
    q=m@T(0,.54-1.58*cos(radians(angle)),.27+1.35*sin(radians(angle)))@X(-6)@Z(twist)
    n,pct=state
    phone(q,pct if pct!=None else n,'Jax','live_load' if pct!=None else 'live_result',1.126)
    return q

def mimi(f):
    u=phase(f,76,102)
    k=sin(f*.43)*phase(f,82,109)
    turn=phase(f,105,131)-phase(f,152,181)
    m=T(STEP*RATIO-.5,BASE+3.04+.05*k,-.66*RATIO)
    actor('a',m,'laugh',sit=False,turn=-27*u+65*turn,nod=24-11*u+4*k,arms=(43+35*u,56+25*k),out=(22,19))
    shoe(T(STEP*RATIO,BASE+.009,-.66*RATIO))
    shoe(T(STEP*RATIO-1,BASE+.009,-.66*RATIO))

def tower_hand(f):
    # Both inside edges of the mitts determine the width of the crush, even mid-lift.
    lift=phase(f,102,120)
    squeeze=phase(f,120,135)
    m=T(3.045,3.031+.035*sin(f*.59),-3.72)@Y(-9)
    poses={i:arm(I,s,49+32*lift-6*squeeze,9+25*squeeze) for i,s in enumerate((-1,1))}
    edge=point(poses[1],-.49,-1.,0)
    middle=m@T(0,edge[1],edge[2])
    return m,{i:m@pose for i,pose in poses.items()},middle,edge[0],squeeze

def grab(f):
    m,arms,t,w,k=tower_hand(f)
    actor('b',m,'laugh' if f>=129 else 'smile',sit=False,turn=-4+3*sin(f*.32),nod=29-14*phase(f,104,124)+6*k,arm_pose=arms)
    q=t@T(0,-.93+.1*k,0)
    exterior(q@S(w/.81,1-.29*k,1+.11*k),1.62,1.99,.91,2)
    for i in range(4):
        box(q@T(0,.26+i*(.435-.083*k),.463+.076*k)@Z((-1)**i*13*k),w*1.87,.04,.091,'eeeade')
    if k>0:
        for i in range(32):
            a=clamp((f-121-i%6)/18)
            if a<=0:continue
            box(t@T((1+i%3*.44)*sin(i*6.91)*a,.53+sin(a*pi)*.82-2.21*a*a,.33+cos(i)*a)@X(a*393+i*31),.128,.081,.181,['93bdd4','ffe3ab','c68f52'][i%3])

def bullies(f,u):
    model(f,cut=f>=108)
    recorder()
    if f<145:
        if f<108:mimi(f)
        grab(f)
        actor('j',T(-2.03,3.02,-3.81),'panic',sit=False,turn=26,nod=15-11*phase(f,76,107),arms=(49,65))
    elif f<181:
        a=56+9*phase(f,143,160)-14*phase(f,162,181)
        p=hero_hold(T(-2.03,3.02,-3.81),a,'sad' if f<158 else 'cry',13-12*u,7+6*u,tear=1.25*u)
        at=p[:3,3]+[0,.3+.48*u,0]
        camera(at,2.22+1.97*u,3,13,0,.57)
        return
    if f<108:
        camera((.42,.84+1.79*u,.09),3.56+6.89*u,9,24-6*u,0,1.11)
    elif f<145:
        camera((2.916,3.24+.47*phase(f,108,123),-2.409),4.622-.602*u,-2,6,0,.87)
    else:
        # Reverse. They turn towards the owner of the little street and mock his zero.
        for s,code in [(-1,'a'),(1,'b')]:
            lag=(s+1)*4
            laugh=phase(f,180+lag,190+lag)
            r=sin(.51*f+lag)*laugh
            m=T(s*2.063,3.282+.072*r,-.35)@Y(180+s*14)
            actor(code,m,'laugh',sit=False,arms=(47+31*r,86+8*r),out=(8,17),
                  turn=s*31*(1-phase(f,182+lag,202+lag)),roll=s*6*r,nod=12-19*laugh+9*r)
        camera((0,4.08,-.35),7.46-.45*u,180,2,0,1.05)

def street_recording(f):
    if f<322:
        im=downtown(42+f-292)
    else:
        im=giant(f-322+584)
    screen=Image.fromarray(im).resize((612,1088),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(screen,'RGBA')
    for j in range(166):
        d.line((0,j,612,j),(7,12,23,int(195*(1-j/166))))
        d.line((0,1087-j,612,1087-j),(4,9,17,int(233*(1-j/166))))
    d.polygon([(36,36),(36,76),(71,56)],fill='#fafbff')
    d.text((88,54),'PLAYBACK',font=font(29),anchor='lm',fill='white')
    d.rounded_rectangle((429,32,502,78),8,outline='white',width=3)
    d.text((466,55),'4K',font=font(27),anchor='mm',fill='white')
    d.rectangle((526,42,576,67),outline='white',width=3)
    d.rectangle((531,47,563,62),fill='#71f1bc')
    d.rectangle((576,49,581,60),'white')
    d.text((38,962),'CLIP  01',font=font(32),anchor='lm',fill='white')
    d.text((574,962),f'00:0{(f-250)//30}:{(f-250)%30:02}',font=font(36,False),anchor='rm',fill='white')
    d.rounded_rectangle((38,1012,574,1022),5,(250,251,255,112))
    x=int(38+536*(f-284)/60)
    d.rounded_rectangle((38,1012,x,1022),5,'#ffd64c')
    d.ellipse((x-12,1005,x+12,1029),'#ffdb51')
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
        exterior(q@T(0,-1.07,.06)@X(24+43*a)@Z(-21*a)@T(0,-.54,0),.82,1.1,.74,1)
        recorder()
        camera((-.81,2.31+.39*u,-1.85),4.88-1.22*u,7,14,0,.7)
    elif f<292:
        recorder()
        draw('ball',T(-.24,.785,2.766)@S(.086),'ff2033' if (f//6)%2 else '7e1523','',1)
        # Tilt from the tally lamp to the startled filmmaker.
        s=phase(f,264,290)
        m=T(.04,1.99+.033*sin(.21*f),4.28)@Y(180)
        actor('j',m,'sad' if f<267 else 'wow',sit=False,kneel=T(.04,0,4.28)@Y(180),turn=8-8*s,nod=21-12*s,arms=(40+16*s,53))
        camera((.04,.748+2.34*s,2.98+1.11*s),1.75+1.84*s-.18*u,167,8-11*s,0,.76)
    elif f<340:
        recorder()
        m=T(.04,.765,3.285)
        box(m,.624,1.078,.082,'151721')
        box(m@T(0,0,.044),.595,1.043,.016,'4a4d54')
        flat(m@T(0,0,.055),.564,1.003,'take05')
        for j in (-1,1):
            for k in (-1,1):cyl(m@T(.293*j,.519*k,.046)@X(90),.012,.008,.012,'8b8b97')
        for i in range(3):
            cyl(m@T(.358,.19-.122*i,-.10)@X(90),.074,.051,.074,'494a57')
        camera((.04,.765,3.32),.958-.338*u,9-9*u,4-4*u,0,.72)
    else:
        recorder()
        act=phase(f,348,364)
        actor('j',T(.04,2+.09*act,4.28)@Y(180),'wow' if f<358 else 'happy',sit=False,
              kneel=T(.04,0,4.28)@Y(180),nod=11-16*act,turn=11-19*act,arms=(34,27+116*act),out=(12,21))
        camera((.04,3.51,4.28),2.27+.84*u,180,-6,0,.74)

def giant(f):
    canyon(False)
    wreck(I,86)
    u=phase(f,582,624)
    m=T(.96,8.84+.23*sin(.37*f),-3.17)@Y(-8)@S(2.92)
    actor('a',m,'laugh',sit=False,arms=(56+62*u,102+29*sin(.22*f)),out=(13,23),turn=6+8*sin(.25*f),nod=20+4*sin(f*.34))
    camera((.55,10.97+1.85*u,-2.69),11.6-3.27*u,3,-24,0,.83)
    return render()


HOTEL_POS=T(CENTER*RATIO,BASE,-.66*RATIO)@S(RATIO)
ROOF=2.65
TOY_SCALE=.496
CHASSIS=T(-.076,BASE+.022,-.659)@S(TOY_SCALE)
def assembly(f):
    setting=f<420
    target=point(HOTEL_POS,0,ROOF,0) if setting else point(mount(CHASSIS),0,CROWN,0)
    a=phase(f,379,406) if setting else phase(f,423,445)
    b=phase(f,407,419) if setting else phase(f,446,457)
    # Take the front bottom edge of the palm as contact. Solve the kneeling pose
    # backwards from the destination, not from the middle of Jax's arm.
    angle=33+34*(1-a)+36*b if setting else 24+39*(1-a)+31*b
    lock=33 if setting else 24
    def contact(angle):
        return point(arm(I,1,angle,29),0,-1.,-.48)
    origin=target-contact(lock)
    if not setting:origin+=np.array([-.068,0.,-.51])*(1-a+b)
    p=contact(angle)+origin
    m=T(*origin)
    return m,arm(m,1,angle,29),p,a,b

def prop_pose(f):
    setting=f<420
    lock=406 if setting else 445
    offset=assembly(min(f,lock))[2]-assembly(lock)[2]
    return T(*offset)@(HOTEL_POS if setting else mount(CHASSIS))

def tiny_jax(q,mood,arms,turn=0,nod=0):
    # Feet stay on the footrest and the seated figure stays behind the pivot.
    box(q@T(0,.792,-.573),.823,.217,.66,'8a4b2c')
    actor('j',q@T(0,1.417,-.557)@S(.457),mood,sit=True,arms=arms,turn=turn,nod=nod)

def bench(f,u):
    model(f,broken=None if f<420 else False,cut=True)
    recorder()
    if f<458:
        m,q,hand,a,b=assembly(f)
        actor('j',m,'happy' if b>.3 else 'smile',sit=False,kneel=T(m[0,3],0,m[2,3]),nod=17+12*a-12*b,
              turn=18-8*a,arm_pose={1:q},arms=(35+26*a,0))
        if f<420:
            hotel(prop_pose(f))
            camera((.954,1.634-.51*a+.19*b,-.267),3.49-.824*u,17,10+5*u,0,.93)
        else:
            tread(CHASSIS)
            barrel(prop_pose(f))
            paper(T(-.96,.304,-.178)@Z(90)@S(.47))
            camera((-.108,1.018-.228*a+.124*b,-.558),2.12-.264*u,-60,9+3*u,0,1.02)
    else:
        # A practical low-angle camera and a miniature actor on the real board.
        z=-.659+1.551*u
        q=T(-.076,BASE+.022,z)@S(TOY_SCALE)
        toy(q)
        tiny_jax(q,'smile',(93,118+22*sin(.4*f)))
        m=T(-2.37,2.02,-1.672+1.551*u)
        a=arm(m,1,14,0)
        # A stiff wire lets Jax move the toy from behind the rear left tread.
        grip=point(a,0,-1.0,0)
        link(grip,point(q,-.74,.32,-.92),.036,'313645')
        ball(T(*grip),.212,.17,.205,'e64134')
        actor('j',m,'happy',sit=False,turn=21,nod=22,arm_pose={1:a},kneel=T(m[0,3],0,m[2,3]),arms=(49,0))
        camera((-.027,1.459,.18),3.92-.719*u,12,12,0,.914)

@lru_cache(None)
def cut_monitor():
    # Three real takes in the edit, kept within the editor display.
    plates=[downtown(63),giant(612),defense(654)]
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
    canyon(False)
    wreck(I,86)
    t=phase(f,624,665)
    pos=T(-.376,.025,-1.66+2.27*t)
    toy(pos,36*phase(f,640,662))
    tiny_jax(pos,'smile' if f<656 else 'wow',(82,60+96*phase(f,639,654)),7-15*t,-14-7*t)
    camera((-.313,1.204+.39*t,pos[2,3]),3.26-.561*t,-21,-7,0,.83)
    return render()

def rocket(f,u):
    canyon(False)
    wreck(I,86)
    # The return angle looks over the tank along the street to the towering face.
    boss=T(.16,8.84,-6.51)@S(2.92)
    actor('a',boss,'laugh',sit=False,turn=4*sin(f*.3),nod=17,arms=(85,121+17*sin(f*.32)),out=(21,10))
    pos=T(-.376,.045,3.52)@Y(180)
    toy(pos,51,.7*sin(pi*u))
    tiny_jax(pos,'happy',(101,106))
    muzzle=point(tube(mount(pos),51,0),0,0,1.07)
    def path(t):return muzzle*(1-t)+np.array([.16,12.55,-4.11])*t+[.29*sin(pi*t),.21*sin(pi*t),0]
    t=clamp((f-667)/25)
    q=T(*path(t))
    paper(q@X(-34)@Y(720*t)@S(.83+.474*phase(f,667,677)))
    for i in range(17):
        z=t-i*.028
        if z<=0:continue
        w=(.12+.05*sin(i*24))*(1-i/17)
        ball(T(*path(z)),w,w,w,'fff0b3')
    camera((0,3.18+9.12*u,1.31-5.67*u),6.21-.83*u,14-10*u,-15,0,.84)
    return render()

def payoff(f,u):
    canyon(False)
    m=T(.16,8.84,-6.51)@S(2.92)
    t=phase(f,693,700)
    r=phase(f,703,726)
    h=actor('a',m,'panic',sit=False,nod=17-21*t+21*r,roll=9*t-12*r,turn=4-9*r,arms=(85+65*t,121+37*t),out=(17,10))
    # A paper party rocket becomes a red clown nose on contact.
    ball(h@T(0,-.044,.731),.181+.241*t,.181+.241*t,.209+.231*t,'f22e36')
    ball(h@T(-.059,.011,.879+.073*t),.067,.073,.06,'ffcab0')
    for i in range(41):
        a=i*6.93
        v=min(1.5,(f-693)/30)
        x=sin(a)*v*(3+i%6)
        y=cos(a)*v*5-3*v*v
        z=3.61+sin(i*6.6)*v
        box(T(x,13.31+y,z-7.3)@Z(i+124*f)@Y(45*i),.083,.286,.076,['fe3745','ffc41f','35bde5','ddffcc'][i%4])
    camera((.16,13.5,-4.5),4.61+2.55*u,0,-6,0,.66)
    return render()



@lru_cache(None)
def poster(sent):
    im=Image.fromarray(payoff(702,.27)).resize((492,701))
    page=Image.new('RGB',(540,1040),'#fff9ed')
    page.paste(im,(24,143))
    p=ImageDraw.Draw(page)
    p.rounded_rectangle((20,36,129,109),19,'#ed2626')
    p.polygon([(62,52),(62,96),(99,74)],'white')
    p.text((152,72),'Jax',font=font(59),anchor='lm',fill='#14142b')
    p.rectangle((0,0,540,149),fill='#241937')
    p.text((270,50),'Ace',font=font(56),anchor='mm',fill='white')
    p.text((270,109),'100M subscribers',font=font(34),anchor='mm',fill='#ffcf62')
    p.text((270,780),"Jax  /  ZERO BUDGET",font=font(34),anchor='mm',fill='white',stroke_width=4,stroke_fill='#15142b')
    p.rounded_rectangle((28,851,512,1000),72,fill='#0a8756' if sent else '#e52440')
    p.text((270,926),'SHARED!' if sent else 'SHARE',font=font(66),anchor='mm',fill='white')
    texture('sent05' if sent else 'poster05',page)

def audience_screen(f):
    # Every displayed frame has its own absolute time. Never rewind at the lens.
    scene=payoff(f,1-np.exp(-(f-693)/22))
    im=Image.fromarray(scene).resize((972,1728),Image.Resampling.LANCZOS)
    page=Image.new('RGB',(1032,1984),'#fffcef')
    page.paste(im,(30,128))
    d=ImageDraw.Draw(page)
    d.rounded_rectangle((34,32,186,124),20,'#ec1734')
    d.polygon([(90,48),(90,108),(144,78)],'white')
    d.text((224,78),'Jax',font=font(78),anchor='lm',fill='#18202d')
    d.text((516,1922),'ZERO BUDGET',font=font(72),fill='#18202d',anchor='mm')
    if 'view05' in texs:texs.pop('view05').release()
    texture('view05',page)

def viewer_phone(p,w,shot):
    # Full-bleed emissive video inside a narrow bezel. Only the back has lenses.
    m=p@S(w)
    box(m,1,1.88,.086,'121524')
    box(m@T(0,0,-.048),.952,1.83,.021,'455468')
    for x in (-.31,-.111):cyl(m@T(x,.734,-.075)@X(90),.154,.064,.154,'10121f')
    flat(m@T(0,0,.047),.944,1.795,shot)

def crowd(f,u):
    for j,(who,x) in enumerate([('n',-3.42),('k',3.42),('c',0)]):
        lag=(6,9,0)[j]
        s=phase(f,728+lag,746+lag)
        w=s*sin((f+lag)*.51)
        m=T(x,3.023+.073*w,(-1.61 if x else .41))@Y(-x*6)
        a=71+4*sin(f*.19+j)+7*s
        show=phase(f,709+lag,746+lag)
        side=1 if x>0 else -1
        hand=arm(m,side,a,31)
        # Put the phone against the forward palm support plane, never inside the hand.
        grip=hand@T(0,-1.,0)@X(a)@Y(31*side)
        p=grip@T(-.083*side,.06,0)@Y(-side*(5*sin(.29*f+j)*s))@X(-5*show)@Z(-4*show+7*w)
        normal=p[:3,2]
        depth=max(float((point(hand,x,y,z)-p[:3,3])@normal) for x in (-.49,.49)
                  for y in (-1.,-.56) for z in (-.49,.49))
        p=p@T(0,0,depth+.046)
        other=arm(m,-side,26+72*s+14*w,-8)
        actor(who,m,'laugh' if s>.42 else 'wow',sit=False,turn=side*13*(1-s)-4*x*s,
              nod=18-26*s+7*w,arm_pose={0:hand,1:other} if side<0 else {0:other,1:hand})
        viewer_phone(p,.967,'view05')
        if who=='c':anchor=point(p,0,0,.047*.967)
    width,blend=pullback(f)
    target=anchor*(1-blend)+np.array([0,3.85,.531])*blend
    camera(target,width,0,blend,0,.78+.547*blend)

def pullback(f):
    # Same lens move across the nominal shot boundary, fast through the bezel.
    t=clamp((f-693)/73)
    return .715+.005*(f-693)+9.19*(t**3*(10-15*t+6*t*t))**2,phase(f,721,759)

def share_pose(f):
    a=phase(f,788,802)*(1-phase(f,804,815))
    m=T(0,3.03,.41)
    hand=arm(m,-1,80,43)
    tap=arm(m,1,28+10*a,19+23*a)
    # Bring the inside front corner across the glass, then withdraw on the same path.
    target=point(share_phone(),.394,-.842,.054)
    delta=target-point(arm(m,1,38,42),-.49,-1,.49)
    tap=T(*(delta*(.55+.45*a)))@tap
    return m,hand,tap

def feed(f,u):
    m,hand,tap=share_pose(f)
    actor('c',m,'happy' if f<802 else 'laugh',arm_pose={0:hand,1:tap},sit=False,nod=10-12*phase(f,802,823))
    p=share_phone()
    viewer_phone(p,1.13,'sent05' if f>=802 else 'poster05')
    camera(point(p,0,.31-.46*phase(f,782,798),0),2.69-1.02*phase(f,782,801)+.4*phase(f,806,827),-6,2,0,.75)

def share_phone():
    hand=arm(T(0,3.03,.41),-1,80,43)
    return T(*point(hand,-.49,-1,-.49))@T(.39,.05,.05)

def results(f,u):
    if f<REVEAL:
        a=67+3.31*sin(.119*f)
        m=T(.21,3.018,1.3)
        p=hero_hold(m,a,'wow',-3,6+2*sin(.24*f),screens(f))
        camera(p[:3,3]+[0,.16-.56*phase(f,828,864),0],2.54-.76*phase(f,828,866)-.055*u,0,0,0,.65)
    else:
        a=61+3.41*sin(.16*f)
        m=T(.21,3.018,1.3)
        p=hero_hold(m,a,'wow' if f<923 else 'happy',9*u,8-19*u,screens(f))
        camera(p[:3,3]+[0,.12+.59*u,0],1.98+1.49*u,0,1,0,.7)

def costume(q,side):
    # Exposed tape, folded flaps, off-centre pupils and zigzag paper teeth.
    hue='4fc285' if side<0 else 'b578f7'
    box(q,2.17,1.55,1.68,'bc7948')
    box(q@T(0,.3,.854),2.2,1,.063,hue)
    for s in [-1,1]:
        ear=q@T(s*.864,.937,0)@Z(-s*33)
        box(ear,.21,.83,.21,'ffd156')
        ball(ear@T(0,.441,0),.38,.39,.36,hue)
        box(q@T(s*1.19,.18,.1)@Z(-s*29),.42,.69,.27,'edb169')
        box(q@T(s*.57,-.703,.86),.212,.23,.049,'ffce7c')
        ball(q@T(.506*s,.601,.88),.694,.723,.29,'ffffee')
        ball(q@T(.441*s,.61+.091*s*side,1.03),.305,.358,.095,'24192d')
    box(q@T(0,-.278,.871),1.79,.505,.071,'452336')
    for j in range(5):
        box(q@T(-.656+j*.323,-.052,.933)@Z(45),.22,.22,.089,'fff1ce')
    for j in range(4):
        box(q@T(-.49+j*.33,-.509,.933)@Z(45),.19,.19,.089,'fff1ce')

def clapper(q,t):
    box(q,2.11,1.14,.114,'191e34')
    lit_sign(q@T(0,-.188,.066),1.89,.529,'TAKE 02','191e34')
    hinge=q@T(-1,.51,0)@Z(t)@T(1,0,0)
    box(hinge,2.106,.23,.171,'171931')
    for k in range(-3,4):
        box(hinge@T(k*.279,0,.093)@Z(28),.144,.212,.027,'fffdf9')
        box(q@T(k*.279,.247,.069)@Z(-28),.144,.212,.027,'fffdf9')

def finale(f,u):
    if f<1004:
        t=phase(f,953,987)
        for s,code in [(-1,'a'),(1,'b')]:
            a=sin(f*.447+s)
            m=T(s*(2.16-.14*t),3.04+.11*abs(a)*(1-t),-5.41+5.26*t)@Y(-s*11)
            beg=phase(f,975+s*3,992+s*3)
            pose={i:arm(m,r,63+17*beg+10*a,9+33*beg) for i,r in enumerate([-1,1])}
            actor(code,m,'wow' if f<980 else 'happy',sit=False,arm_pose=pose,nod=5+9*a*beg,roll=s*7*beg,leg=39*a*(1-t))
        camera((0,3.72,-1.07),8.7-.39*u,0,1,0,1.02)
    elif f<1044:
        a=27+43*phase(f,1006,1023)
        m=T(0,3.04,2.54)@Y(180)
        pose={i:arm(m,s,a,-8) for i,s in enumerate((-1,1))}
        actor('j',m,'smile' if f<1014 else 'cool',sit=False,arm_pose=pose,nod=10-16*u,turn=13-26*u)
        for i,s in enumerate((-1,1)):
            costume(pose[i]@T(0,-1.03,0)@X(a)@Y(-8*s)@T(0,.125,.893),s)
        camera((0,3.92,2.54),4.11+4.33*phase(f,1005,1020)+.07*u,180,-2,0,.92)
    elif f<1086:
        for s,code in [(-1,'a'),(1,'b')]:
            k=phase(f,1046,1061)
            w=sin(.43*f+s)
            m=T(s*2.1,3.08+.051*w,.31)@Y(-s*(5+11*phase(f,1064,1081)))
            a=46+3*w
            pose={i:arm(m,r,a,24) for i,r in enumerate([-1,1])}
            actor(code,m,'panic' if f>1054 else 'wow',sit=False,arm_pose=pose,
                  turn=-s*38*k,nod=8+11*k+3*w,roll=-s*5*k)
            costume(m@T(0,.56-1.58*cos(radians(a)),1.7)@Z(5*w),-s)
        camera((0,3.86,.87),9.4-.45*u,0,5,0,1.22)
    else:
        k=phase(f,1098,1104)
        a=72+3*sin(f*.37)
        m=T(0,3.05,2.54)@Y(180)
        pose={i:arm(m,s,a,23) for i,s in enumerate((-1,1))}
        actor('j',m,'cool' if f<1105 else 'wink',sit=False,arm_pose=pose,nod=-6+8*k,turn=9-11*u)
        clapper(m@T(0,.47-1.58*cos(radians(a)),1.79),21*(1-k)+4*sin(pi*phase(f,1104,1110)))
        camera((0,3.946,1.64),3.68-.55*u,180,1,0,.68)

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if f<76:return downtown(f)
    if 292<=f<340:street_recording(f)
    if 582<=f<624:return giant(f)
    if 496<=f<535:timeline(f,u)
    if 535<=f<582:return downtown(34+f-535)
    if 624<=f<666:return defense(f)
    if 666<=f<693:return rocket(f,u)
    if 693<=f<782:audience_screen(f)
    if 782<=f<828:poster(f>=802)
    workshop()
    if f<216:bullies(f,u)
    elif f<376:loss(f,u)
    elif f<496:bench(f,u)
    elif f<535:editing(f,u)
    elif f<782:crowd(f,u)
    elif f<828:feed(f,u)
    elif f<953:results(f,u)
    else:finale(f,u)
    return render()
