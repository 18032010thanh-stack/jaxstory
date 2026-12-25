from ..common.stagecraft import *

def slider(f):
    if f<120:return 0
    if f<300:return t(f,141,189)-t(f,212,265)
    if f<450:return t(f,304,355)
    if f<780:return 1
    return 1-t(f,865,911)

def loop(f):
    return .5-.5*cos(pi*(f-450)/49) if 450<=f<780 else slider(f)

def film(m,q,edit):
    # Hinge at the cheek. The last tooth closes at the zip stop.
    box(m,6.5,3.46,.21,INK)
    box(m@T(0,0,.122),6.19,3.18,.061,'337383','',1,False)
    for i in range(5):
        box(m@T(-2.34+i*.38,.72+i*.12,.181)@Z(45),.45,.45,.04,GOLD)
    box(m@T(-1.25,.47,.224),2.03,1.12,.07,'52be91')
    hinge=m@T(-1.64,.137,.29)
    for s in (-1,1):
        jaw=hinge@Z(s*(1-q)*17)
        box(jaw@T(1.91,s*.365,0),3.98,.509,.12,'a4dd70')
        for j in range(7):
            box(jaw@T(.63+.46*j+(s+1)*.09,s*.106,.031)@Z(45),.233,.233,.11,MILK)
    ball(m@T(-.99,.836,.324),.39,.46,.07,MILK)
    ball(m@T(-.92,.819,.379),.22,.28,.05,INK)
    if edit:
        for j in range(33):
            box(m@T(-2.7+.166*j,-1.27,.36),.11,.09+.26*abs(sin(j*2.1)),.05,RED if j in (11,24) else GOLD)
        label(m@T(1.81,1.24,.37),'0.60x   -7 st',2.1,.45)

def pack(m,q):
    box(m@T(0,.596,0),2.05,1.16,.78,'196890')
    box(m@T(0,.418,.448),1.73,.62,.18,'3095ac')
    for x in [-.28,.28]:box(m@T(x,1.3,0),.088,.31,.107,INK)
    box(m@T(0,1.44,0),.61,.093,.1,INK)
    for j in range(24):
        r=j/23
        for s in (-1,1):
            off=.045+.191*max(0,r-q)
            box(m@T(-.84+r*1.68,.981+s*off,.413),.061,.092,.062,MILK)
    z=m@T(-.84+1.68*q,.981,.493)
    box(z,.19,.203,.13,GOLD)
    box(z@T(0,-.154,.07),.113,.29,.066,'ff7235')
    return pt(z,0,-.144,.111)

def booth(f):
    box(T(0,-.11,0),90,.22,82,'4a4258')
    box(T(0,6,-5),80,40,.2,'21243a')
    for i in range(-10,11):
        box(T(i*.92,4,-4.67),.85,7.7,.27,'332942' if i%2 else '392f4a')
    for s in (-1,1):
        box(T(s*7,5.9,-4.4),5,.117,.123,'b873ff','',1)
        box(T(s*7,3.53,-4.36),3.74,2.1,.22,'932647')
    bench(-.7,1.67,6.78,1.79)
    bench(6.1,1.01,4.59,1.79)
    for x in (-2.14,6.14):
        cyl(T(x,1.58,-.05),1.82,.23,1.53,'525565')
        cyl(T(x,.73,-.05),.19,1.48,.19,INK)
        cyl(T(x,.07,-.05),1.6,.14,1.35,INK)
    for i in range(8):
        for j in range(3):
            box(T(-3.13+i*.168,2.54,1.16+.118*j),.145,.081,.09,'47536c')
    prop('cutting-board',T(-2.75,2.5,1.99)@Y(90)@S(2.23,2,1.24))
    for i,start in enumerate((378,411)):
        m=T(-3.21+i*.89,2.62+.416*(1-sin(pi*u(f,start-9,start+9))) if 370<=f<432 else 2.62,1.99)
        box(m@T(0,.073,0),.68,.146,.64,MILK)
        box(m@T(0,.26,0),.595,.235,.62,'852f46')
    led=490<=f<573 or 814<=f<861
    for x in (-4.56,.75):
        sp=T(x,4.23,-2.04)
        box(sp,1.18,2.06,.91,INK)
        box(sp@T(0,-2.63,0),.26,3.22,.36,INK)
        for y,r in [(-.25,.87),(.54,.391)]:
            cyl(sp@T(0,y,.49)@X(90),r,.14,r,'434155')
            cyl(sp@T(0,y,.57)@X(90),r*.55,.065,r*.55,INK)
        for j in range(4):
            box(sp@T(-.31+.206*j,-.861,.478),.154,.085,.052,'5bff96' if led and j<3+sin(.49*f) else '4a6161','',1)
    return led

def studio(f, *, clean=True):
    led=booth(f)
    q=slider(f)
    film(T(-1.94,5.62,-4.17),loop(f),422<=f<561)
    zippt=pack(T(1.356,2.5,1.24),q)
    down=t(f,804,814)-t(f,821,837)
    if clean:
        # The cue remains visible even if the wrist covers the upper surface.
        box(T(0,10,-5),32,4,.2,'21243a')
        box(T(0,8.01,-4.8),30,.11,.27,'724b9d')
        box(T(-.64,2.618,1.415),1.13,.236,.89,INK)
        label(T(-.64,2.658,1.881),'PLAY',1.04,.27,TEAL if not led else '226c4a')
        box(T(-.64,2.4,1.9),1.68,.48,.11,INK)
        label(T(-.64,2.4,1.971),'PLAY' if not led else 'ON AIR',1.16,.4,INK if not led else '00865d')
        pad=T(-.64,2.888-.065*down,1.415)
    else:
        pad=T(-.64,2.62-.065*down,1.415)@X(-28)
    box(pad,.97,.182,.74,TEAL if not led else '4bdd80')
    label(pad@T(0,.11,0)@X(-90),'PLAY',.89,.526,TEAL)
    play=pt(pad,0,.144,0)
    pivot=np.array([3.99,2.5,1.38])
    mic=track(f,(0,[-.93,3.88,.95]),(12,[-.93,3.88,.95]),(80,[4.74,3.84,1.18]))
    joint=mix(pivot,mic,.37)+[0,1.41,0]
    link(pivot,joint,.059,INK)
    link(joint,mic,.055,INK)
    ball(T(*mic),.42,.75,.43,'25293e')
    if f<112:
        j=strike(f,T(-2.14,2.61,0),'a',2.2)
        j=j@T(0,.39*t(f,3,29),0)
    else:
        pos=track(f,(112,[-4.34,3,0]),(164,[-.65,3,.02]),(251,[.77,3,.02]),(353,[.77,3,.02]),
                  (378,[-1.84,3,.01]),(427,[-1.84,3,.01]),(486,[-2.14,2.64,0]),(851,[-2.14,2.64,0]),(883,[.42,3,.07]))
        j=T(*pos)
    hands={}
    if 141<=f<271 or 304<=f<=355 or f>=869:
        j=T(zippt[0]-1.5,3,.19)
        hands[1]=zippt
    if 370<=f<432:
        j=T(-2.75,3,.24)
        for i,start in enumerate((378,411)):
            hands[i]=[-3.21+i*.89+(-.29 if i==0 else .29),2.62+.416*(1-sin(pi*u(f,start-9,start+9)))+.377,1.75]
    if 271<=f<304:
        j=T(-.98,3,.19)@Y(-137*sin(pi*u(f,270,304)))
    if 440<=f<490:
        # Physical edit fader and the two step markers.
        for i in range(2):
            base=T(-.9+.32*i,2.55,1.65)
            box(base,.25,.1,1,INK)
            slider_m=base@T(0,.084,-.24+.26*t(f,443+10*i,470+10*i))
            box(slider_m,.22,.09,.14,GOLD if not i else RED)
            if i==0:hands[1]=pt(slider_m,0,.05,0)
    if 490<=f<558 or 787<=f<855:
        hands[1]=play+[0,.56*(1-down) if f>780 else .01,0]
    person('j',j,'panic' if f<83 else 'wow' if 188<f<259 else 'smile',
           [-1,5.8,-4] if 265<f<303 else zippt if f<414 or f>861 else play,hands,
           sit=f<5 or 486<=f<852)
    if 277<=f<433:
        im=Image.new('RGB',(500,900),'#1e2741')
        p=ImageDraw.Draw(im)
        p.ellipse((159,371,341,553),'#ec4546')
        p.text((250,178),'REC',font=font(94),anchor='mm',fill='white')
        phone(T(-.29,3.31,2.4),'rec',im,.79)
        box(T(-.29,2.535,2.38),.98,.07,.32,INK)
    if f<122:
        b=T(mic[0]+1.61,3,mic[2]+1.67)@Y(180)
        person('b',b,'laugh' if f>67 else 'smile',mic,{1:mic},arms=(107,49))
        label(arm(b,0,107)@T(0,-1,.12)@X(107)@Y(180),'DUB / ENTRY',1.8,.65)
    elif f<600:person('k',T(6.1,2.6,0)@Y(-57*t(f,494,517)),'wow' if f>=497 else 'smile',sit=True)
    elif f>=780:
        b=T(5.87-2.3*t(f,780,813)+1.84*t(f,814,848),3,.32)@Y(-12)
        person('b',b,'panic' if 815<=f<865 else 'wow',zippt,{0:mix(zippt+[.19,0,-.43],pt(b,-1.49,.21,1.38),t(f,814,828))} if 810<=f<=836 else None,roll=11*t(f,814,821))
    return {'play':play,'zip':zippt,'led':[.75,3.37,-1.56],'jaw':[-.37,5.76,-3.83]}

def compose(frame,camera_id='auto', *, clean=True):
    f=frame
    view(__file__,f,camera_id)
    if f<32:camera((.03,3.4,0),9.5,-51,38,0,.72)
    elif f<122:camera((.15,3.5,.3),14,-17,16,0,.62)
    elif 600<=f<669:camera((-1.76,4.3,-2.4),8.9,0,6,0,.69)
    if 600<=f<780:
        booth(f)
        film(T(-1.94,5.62,-4.17),loop(f),False)
        if f<669:
            label(T(-1.8,3.42,-2.5),'WHAT MADE THAT ROAR?',6.4,.96)
            person('j',T(-5.13,3,-2.18)@Y(26),'happy',arms=(22,101))
            person('k',T(1.39,3,4.1)@Y(191),'wow')
        else:
            im=Image.new('RGB',(480,404),'#196890')
            p=ImageDraw.Draw(im)
            for i in range(18):p.rectangle((27+i*24,162-43*abs(sin(.19*f+i)),43+i*24,234+43*abs(sin(.19*f+i))),'white')
            p.rounded_rectangle((24+round(t(f,675,744)*395),151,77+round(t(f,675,744)*395),286),13,'#ffc85e')
            p.text((240,63),'ZIP = ROAR',font=font(58),anchor='mm',fill='white')
            viewer(f,749,'k','FOLEY','NEXT  /  GUESS THE RAIN',im)
    else:return studio(f,clean=clean)
