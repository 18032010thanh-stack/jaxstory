"""Zero Budget. Real street photography and the small film-club floor set."""
from episodes.ep05_clock import *
from library.avenue05 import *

def downtown(f):
    canyon()
    wreck(I,f)
    city_cars(f)
    if f>=40:
        b=boot(f)
        shoe(b)
        box(b@T(0,2.35,0),.992,3.94,.99,'212036')
    r=sin((f-69)*2.4)*max(0,1-abs(f-69)/10)
    u=phase(f,0,61)
    camera((.275,1.34+.24*u+.079*r,-.3),5.89-.64*u,0,-7.7,1.28*r,.823)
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
    m=T(CENTER*RATIO+.5,BASE+3.04+.05*k,-.66*RATIO)
    actor('a',m,'laugh',sit=False,turn=-27*u+65*turn,nod=24-11*u+4*k,arms=(43+35*u,56+25*k),out=(22,19))
    shoe(T(CENTER*RATIO,BASE+.051,-.66*RATIO))
    shoe(T(CENTER*RATIO+1,BASE+.051,-.66*RATIO))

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
    kit('building-m',q@S(w/.62,(1.99-.29*k)/3.15,.748+.11*k))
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
        im=downtown(38+f-292)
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
    d.text((574,962),f'00:0{(f-254)//30}:{(f-254)%30:02}',font=font(36,False),anchor='rm',fill='white')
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
        kit('building-c',q@T(0,-1.07,.06)@X(24+43*a)@Z(-21*a)@T(0,-.54,0)@S(.69,.64,.72))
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
    skyline(I,True)
    wreck(I,86)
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
    if f>=420:
        h=assembly(406)[2]
        height=h[1]-BASE
        kit('building-h',T(*h)@T(0,-height,0)@S(.73,height/1.293,.73) if f>=458 else T(2.64,BASE,-.25)@S(.73,height/1.293,.73))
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
        q=T(-.095,BASE+.026,z)@S(.422)
        toy(q)
        actor('j',q@T(0,1.394,-.62)@S(.449),'smile',sit=False,arms=(93,118+22*sin(.4*f)))
        m=T(-2.29,2.02,-1.91+1.69*u)
        a=arm(m,1,14,0)
        # A stiff wire lets Jax move the toy from behind the rear left tread.
        grip=point(a,0,-1.0,0)
        link(grip,point(q,-.74,.32,-.92),.036,'313645')
        ball(T(*grip),.212,.17,.205,'e64134')
        actor('j',m,'happy',sit=False,turn=21,nod=22,arm_pose={1:a},kneel=T(m[0,3],0,m[2,3]),arms=(49,0))
        camera((-.32,1.46,1.06),4.12-.99*u,23,15,0,.93)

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
    skyline(I,True,clear=True)
    wreck(I,0)
    t=phase(f,624,665)
    pos=T(-.16,.025,-1.66+2.27*t)
    toy(pos,36*phase(f,640,662))
    q=pos@T(-.09,1.49,-.565)@S(.527)
    actor('j',q,'smile' if f<656 else 'wow',sit=False,turn=7-15*t,nod=-14-7*t,arms=(82,60+96*phase(f,639,654)),out=(6,19))
    camera((-.08,1.264+.47*t,pos[2,3]),3.61-.84*t,-11,-5,0,.79)
    return render()

def rocket(f,u):
    skyline(I,True)
    wreck(I,0)
    # The return angle looks over the tank along the street to the towering face.
    boss=T(.16,8.84,-6.51)@S(2.92)
    actor('a',boss,'laugh',sit=False,turn=4*sin(f*.3),nod=17,arms=(85,121+17*sin(f*.32)),out=(21,10))
    pos=T(0,.045,3.52)@Y(180)
    toy(pos,46,.7*sin(pi*u))
    actor('j',pos@T(0,1.56,-.65)@S(.52),'happy',sit=False,arms=(101,106))
    def path(t):return (.198+.41*sin(pi*t),2.12+10.15*t,2.75-6.69*t)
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
    h=actor('a',m,'panic',sit=False,nod=17-21*t+21*r,roll=9*t-12*r,turn=4-9*r,arms=(85+65*t,121+37*t),out=(17,10))
    # A paper party rocket becomes a red clown nose on contact.
    ball(h@T(0,-.044,.731),.181+.241*t,.181+.241*t,.209+.231*t,'f22e36')
    ball(h@T(-.059,.011,.879+.073*t),.067,.073,.06,'ffcab0')
    for i in range(41):
        a=i*6.93
        v=(f-693)/30
        x=sin(a)*v*(3+i%6)
        y=cos(a)*v*5-3*v*v
        z=3.61+sin(i*6.6)*v
        box(T(x,13.31+y,z-7.3)@Z(i+124*f)@Y(45*i),.083,.286,.076,['fe3745','ffc41f','35bde5','ddffcc'][i%4])
    camera((.16,13.5,-4.5),4.61+2.55*u,0,-6,0,.66)
    return render()



@lru_cache(None)
def poster():
    im=Image.fromarray(payoff(702,.27)).resize((492,701))
    page=Image.new('RGB',(540,1040),'#fff9ed')
    page.paste(im,(24,143))
    p=ImageDraw.Draw(page)
    p.rounded_rectangle((20,36,129,109),19,'#ed2626')
    p.polygon([(62,52),(62,96),(99,74)],'white')
    p.text((152,72),'Jax',font=font(59),anchor='lm',fill='#14142b')
    p.text((270,777),'ZERO BUDGET',font=font(56),anchor='mm',fill='#ffdb56',stroke_width=5,stroke_fill='#27172d')
    p.text((25,913),'♥  482K',font=font(51,False),fill='#d82639',anchor='lm')
    p.text((515,913),'2.3M views',font=font(38),fill='#191a34',anchor='rm')
    texture('poster05',page)

def crowd(f,u):
    for j,(who,x) in enumerate([('n',-3.46),('k',3.46),('c',0)]):
        lag=5*j
        s=phase(f,733+lag,745+lag)
        w=s*sin((f+lag)*.51)
        m=T(x,3.09+.073*w,(-1.78 if x else .36))@Y(-x*9)
        a=67+5*sin(f*.14+j)
        facing=-5*x if f>758 else 0
        actor(who,m,'laugh' if s>.42 else 'wow',sit=False,turn=facing,nod=18-27*s+8*w,arms=(a,23+91*s+19*w),out=(5,18))
        q=arm(m,-1,a)@T(0,-1.05,0)@X(a)@Y(180)
        phone(q,mode='off',w=.825)
    camera((0,4.09,-.07),5.24+5.11*u,0,1,0,1.16)

def feed(f,u):
    m=T(0,3.031,.88)
    a=64+4*sin(f*.14)
    q=arm(m,1,a,39)
    actor('k',m,'laugh',arm_pose={1:q},sit=False,arms=(57,0),nod=4+6*sin(.45*f))
    p=q@T(0,-1.08,0)@X(a)@Y(39)@T(.02,.036,.17)
    phone(p,mode='off',w=1.21)
    flat(p@T(0,0,.059),1.129,2.165,'poster05')
    camera(p[:3,3],2.29-.54*u,-7,0,0,.67)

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
    if 693<=f<731:return payoff(f,u)
    if 782<=f<828:poster()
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
