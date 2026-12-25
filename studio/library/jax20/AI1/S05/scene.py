"""Two different data paths for the listing and the confidential comparison."""
from ..common.stagecraft import *

def bear_picture(family=False,second=False):
    im=Image.new('RGB',(480,404),'#78c8cb' if family else '#234063')
    p=ImageDraw.Draw(im)
    if family:
        for x,y,c in [(89,139,'#9053b0'),(393,181,'#e96c6a')]:
            p.rounded_rectangle((x-85,y+64,x+83,390),21,c)
            p.rounded_rectangle((x-64,y-68,x+64,y+68),31,'#ffd1ac')
            p.pieslice((x-73,y-92,x+70,y+34),180,360,'#562636')
            for s in [-1,1]:p.ellipse((x+s*23-7,y-6,x+s*23+7,y+13),'#362430')
            p.arc((x-16,y+9,x+16,y+38),0,180,'#362430',5)
        p.polygon([(298,19),(344,55),(305,97),(262,53)],'#ffdf55')
    else:
        p.text((240,43),'DESK 07',font=font(52),anchor='mm',fill='white')
    p.ellipse((131,220,348,403),'#aa622f')
    for x in [158,322]:p.ellipse((x-44,79,x+44,161),'#b57438')
    p.ellipse((134,111,346,269),'#df994d')
    for x in (196,284):p.ellipse((x-12,161,x+12,188),'#271824')
    p.ellipse((189,191,291,250),'#fff0ca')
    p.ellipse((222,196,258,218),'#35222d')
    p.rounded_rectangle((123,89,186,136),8,'#ee4652')
    for i in range(3):p.line((133+i*17,86,135+i*17,109),'white',5)
    if second:p.rectangle((146,111,184,142),'#43dce3')
    p.rounded_rectangle((175,273,303,367),20,'#13837d')
    return im

def listing():
    return bear_picture()

def proof(m):
    key='ai1_private_kite'
    if key not in texs:texture(key,bear_picture(True))
    box(m,1.22,1.061,.039,MILK)
    flat(m@T(0,0,.022),1.13,.951,key)

def teddy(m,opened=0):
    for s in (-1,1):
        ball(m@T(.478*s,1.88,0),.51,.521,.31,'a26539')
        ball(m@T(.478*s,1.88,.123),.32,.31,.096,'ffcba1')
        ball(m@T(.538*s,.761,0)@Z(s*22),.41,.872,.432,'bb7945')
        ball(m@T(.357*s,.248,.19),.52,.496,.576,'ce8b4d')
    ball(m@T(0,.751,0),1.1,1.22,.872,'bd7846')
    ball(m@T(0,1.486,.05),1.36,1.02,.88,'d59353')
    for s in (-1,1):ball(m@T(.236*s,1.575,.466),.124,.15,.085,INK)
    ball(m@T(0,1.37,.484),.56,.322,.156,'ffe2ba')
    ball(m@T(0,1.414,.579),.174,.123,.081,'392531')
    ear=m@T(-.52,1.939,.178)@Z(13)
    box(ear,.349,.267,.043,RED)
    for i in [-1,0,1]:box(ear@T(i*.093,.107,.034),.026,.127,.028,MILK)
    box(m@T(0,.735,.422),.693,.48,.073,TEAL)
    box(m@T(0,.96,.471)@X(-126*opened)@T(0,-.076,0),.686,.152,.031,'1c5455')
    return pt(m,0,.951,.49)

def counter(f):
    hall(f)
    for x in (-9,8):
        cyl(T(x,4.5,-3),.93,9,.93,'3a5a60')
    for i in range(10):
        x=-9+i*2
        box(T(x,7.36,-3.7),.27,.45,6,'ac6e45')
        ball(T(x,6.86-.27*cos(i),-2.2),.18,.213,.18,'ffe195')
    bench(0,1.63,12.8,2.14,2.53)
    box(T(0,1.22,2.61),12.65,2.41,.14,TEAL)
    for x in np.arange(-6,6,.52):box(T(x,1.16,2.7),.089,2.32,.052,'277271')
    label(T(-3.23,1.39,2.76),'INFORMATION',4.7,.82)
    label(T(-3.4,3.14,1.98),'07',1.17,1.18,TEAL)
    box(T(3.64,2.91,1.39),.105,.76,.11,INK)
    if f<870:label(T(3.64,3.32,1.39),'LOST',2.38,1.07,RED)
    label(T(.06,6.21,-2.91),'LOST + FOUND',6.1,1.07)
    # In-tray behind the service line, closed on the visitor side.
    c=T(-4.88,0,-.41)
    box(c@T(0,1.12,0),2.32,2.24,1.82,'885842')
    for s in (-1,1):
        box(c@T(1.09*s,2.68,0),.135,.89,1.82,'d19b5a')
        box(c@T(0,2.68,.84*s),2.22,.89,.133,'c88b51')
    label(c@T(0,2.72,.927),'STAFF',1.47,.48)
    return pt(c,0,2.24,0)

def desk(f):
    tray=counter(f)
    bearpos=track(f,(0,[-2.85,2.65,2.86]),(42,[-2.85,2.65,2.86]),(78,[-4.82,2.53,3.64]),
                  (105,[-4.82,2.53,3.64]),(124,[-4.88,4.12,1.59]),(145,tray),(177,tray),
                  (211,[-3.88,3.15,.28]),(239,[-2.04,2.53,1.25]),(324,[-2.04,2.53,1.25]),
                  (370,[-1.89,2.53,2.03]),(585,[-1.89,2.53,2.03]),(635,[-2.02,2.53,1.39]),
                  (750,[-2.02,2.53,1.39]),(791,[1.56,2.53,2.33]),(817,[2.29,1.47,3.27]))
    teddyroot=T(*bearpos)@Z(19*sin(pi*u(f,44,107)))@Y(164*t(f,770,817))
    pocket=teddy(teddyroot,t(f,227,251)-t(f,290,320)+t(f,634,658)-t(f,745,764))
    if f<150:
        j=strike(f,T(-1.31,3,4.53)@Y(-36),'b',1.06)
        a=T(-5.33-1.31*t(f,42,78),3,3.87+.83*t(f,42,78))@Y(156)
        person('a',a,'laugh' if f>58 else 'smile',pocket,{0:bearpos+[-.22,1,.02]} if 33<=f<=108 else None,arms=(63,42))
    else:
        j=T(*track(f,(150,[-2.05,3,3.81]),(253,[-.52,3,3.87]),(372,[-1.46,3,5.12]),(473,[-6,3,5.41])))@Y(179)
    staff=T(*track(f,(0,[-.18,3,-.41]),(172,[-3.42,3,-1.51]),(233,[-.44,3,.05]),(351,[.22,3,.01]),(602,[0,3,.02])))
    label(staff@T(.48,.34,.551),'STAFF',.85,.39,TEAL)
    label(j@T(.44,.14,.557),'VOL',.811,.5,RED)
    jhands={}
    if f<44:jhands[0]=bearpos+[.44+.24*t(f,4,21),1,-.43+.345*t(f,0,21)]
    if 246<=f<457:
        cam=j@T(.44,.512,1.46)@Y(180)
        if f<335:
            mask=Image.new('RGB',(480,404),'#213145')
            p=ImageDraw.Draw(mask)
            p.rounded_rectangle((54,54,426,350),30,outline='#ffc243',width=9)
            p.text((240,202),'HOLD',font=font(80),anchor='mm',fill='white')
            phone(cam,'privacy_hold',mask,.67)
        else:
            phone(cam,'listing',listing(),.67)
        jhands[1]=pt(cam,-.354,-.079,0)
    person('j',j,'panic' if f<66 else 'sad' if f<317 else 'smile',pocket,jhands)
    hands={}
    if 167<f<227:hands[0]=bearpos+[-.24,.83,-.07]
    if 226<f<255 or 633<f<671:hands[0]=pocket-[0,0,.175]
    if 246<=f<322:
        private=track(f,(246,pocket),(261,pocket+[.03,.51,0]),(303,pocket+[.03,.51,0]),(321,pocket))
        proof(T(*private)@S(.52))
        hands[0]=private+[0,0,.115]
    if 337<f<376:hands[0]=bearpos+[-.03,.88,-.34]
    left=track(f,(635,pocket),(680,[-.68,3.38,1.64]),(746,[-.68,3.38,1.64]),(765,[-.58,2.2,.03]))
    right=track(f,(630,[1.83,2.95,2.58]),(688,[.68,3.38,1.64]),(746,[.68,3.38,1.64]),(765,[.83,2.18,.01]))
    if 630<=f<817:
        girl=T(-.51+2.72*t(f,648,677),2.49,3.35)@Y(185)@S(.83)
        person('fan5',girl,'happy' if f>=751 else 'wow',pocket,
               {1:pocket+[.03,0,.24],0:right+[-.33,0,-.10]} if f<649 else {1:right+[.41,0,.12]} if f<670 else {1:bearpos+[.2,.74,.08]} if f>=780 else None,arms=(23,87))
        person('m',T(5.19,3,4.03)@Y(-125),'smile',pocket)
        if f<765:
            if f>=658:
                proof(T(*left)@X(-31)@S(.52+.48*t(f,658,680)))
                hands[0]=left+[-.519,.12,-.11]
            proof(T(*right)@X(-31))
            if f>=670:hands[1]=right+[.519,.12,-.11]
        else:hands[1]=bearpos+[0,.8,-.48]
    person('fan6',staff,'happy' if f>744 else 'smile' if f>=328 else 'wow',
           left if 642<=f<750 else pocket,hands,nod=14*sin(pi*u(f,321,345)) if 320<f<349 else 19)
    return {'private_A':left,'private_B':right,'pocket':pocket,'patch':pt(teddyroot,-.52,1.94,.2)}

def compose(frame,camera_id='auto'):
    f=frame
    view(__file__,f,camera_id)
    if 238<=f<331:camera((-1.72,3.67,1.85),4.55,-38,32,0,.65)
    if 331<=f<476:camera((-2.51,3.63,1.72),4.75,-45,19,0,.68)
    if 390<=f<476:camera((-2.51,3.63,1.72),4.38,19,13,0,.72)
    if 476<=f<630:
        hall(f)
        if f<530:viewer(f,510,'fan6','DESK 07','SHARE TO FAIR',listing(),button='SHARE')
        elif f<591:viewer(f,620,'m','DESK 07','PATCHED EAR',listing(),other='fan5',show_action=False)
        else:
            bench(-4,0,4,2)
            proof(T(-3.34,3.09,.26))
            person('fan5',T(-2.41*t(f,591,629),2.25,1.44)@Y(-126)@S(.75),'wow',[-3,3,0],step=sin(.4*f))
    elif 817<=f<870:
        hall(f)
        viewer(f,846,'m','DESK 07','HELP OTHER FAMILIES',listing())
    elif f>=870:
        counter(f)
        j=T(2.08,3,-.08)
        flatkey='ai1_return_photo'
        if flatkey not in texs:texture(flatkey,bear_picture(True,True))
        box(T(.42,3.81,1.09),.142,2.56,.13,INK)
        box(T(.42,4.04,1.24),2.34,1.99,.1,MILK)
        flat(T(.42,4.04,1.3),2.22,1.87,flatkey)
        board=T(3.64,3.32,1.39)@Y(180*t(f,954,1007))
        label(board,'LOST',2.38,1.07,RED)
        label(board@Y(180)@T(0,0,.075),'HOME',2.38,1.07,TEAL)
        person('j',j,'happy',[.42,4.04,1.3] if f<942 else pt(board,0,0,0),
               {1:pt(board,0,-.49,0)} if f>=939 else None)
    else:return desk(f)
