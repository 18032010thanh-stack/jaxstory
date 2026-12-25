from ..common.stagecraft import *

def portrait(now=False):
    im=Image.new('RGB',(480,404),'#b3dfed' if now else '#f8d59d')
    p=ImageDraw.Draw(im)
    for x in range(0,481,96):p.rectangle((x,0,x+9,350),'#fff2d3')
    def head(x,y,r,dad):
        p.rounded_rectangle((x-r,y-r,x+r,y+r),r*.45,'#ffd1ac')
        if dad:
            p.polygon([(x-r,y),(x-r-3,y-r),(x+r-35,y-r-28),(x+r,y-r+12),(x+r,y-8),(x+r-20,y-51),(x-r+15,y-35)],'#492722')
            for s in (-1,1):p.line((x+s*(r-5),y-29,x+s*(r-7),y+2),'#a19894',11)
        else:
            p.polygon([(x-r,y-3),(x-r-5,y-r-14),(x-4,y-r),(x+r,y-r-19),(x+r+6,y),(x+17,y-31),(x,y-12),(x-17,y-32)],'#ffcc50')
        for s in (-1,1):p.ellipse((x+22*s-5,y,x+22*s+5,y+14),'#302032')
        p.arc((x-17,y+8,x+17,y+31),5,175,'#302032',5)
    p.rectangle((185,192,420,370),'#374e81')
    head(301,123 if now else 111,88,True)
    p.rectangle((336,235,392,270),'#e5ffff')
    p.rectangle((338,235,392,244),'#14aba2')
    if now:p.polygon([(274,205),(309,205),(316,301),(291,321),(270,301)],'#cc334b')
    y=219 if now else 163
    p.rectangle((52,y+42,202,y+158),'#1684ff')
    head(129,y,64 if now else 55,False)
    if now:
        p.line((187,301,259,230),'#1684ff',42)
        p.ellipse((250,207,291,248),'#ffd1ac')
    else:p.line((230,232,213,301,60,282),'#455d87',43)
    p.rectangle((0,343,480,404),'#252e51')
    p.text((240,374),'DAD + ME',font=font(44),anchor='mm',fill='white')
    return im

def photo(m,now=False,w=1.4):
    key='ai1_dad_'+str(now)
    if key not in texs:texture(key,portrait(now))
    box(m,w+.12,w*.84+.14,.05,MILK)
    flat(m@T(0,0,.029),w,w*.84,key)

def floor_sign(m):
    for side in (-1,1):
        box(m@T(0,.8,-.58+side*.29)@X(-side*19),1.11,1.7,.085,GOLD)
    label(m@T(0,.87,-.2)@X(-19),'WET',1,.46,GOLD,INK)

def cleaning_cart(c):
    for x in (-.84,.84):
        for z in (-.45,.45):cyl(c@T(x,.21,z)@X(90),.42,.16,.42,INK)
        box(c@T(x,1.39,0),.13,2.02,.96,TEAL)
    for y in (.47,1.62):box(c@T(0,y,0),2.06,.14,1.16,'317f94')
    cyl(c@T(.19,2.14,0),1.17,.91,.97,GOLD)

def foyer(f):
    hall(f)
    for x in [-10,-4,9.69,13]:
        cyl(T(x,4,-4),1.13,8,1.13,'f4eddc')
        cyl(T(x,.14,-4),1.18,.28,1.18,'665e59')
    box(T(-5,.022,2),6,.04,7,'aa394a')
    for x in (-6.4,-3.6):
        for z in (1.8,2.15):box(T(x,.049,z),1.7,.01,.095,MILK)
    label(T(-5,6.51,-3.3),'FAMILY DAY',6,1.1,TEAL)
    wet=1-t(f,270,361)
    if wet>0:
        for i in range(4):ball(T(3+i*.26,.016,-2.2+i*.23),1.04*wet,.024,1.23*wet,'87c4d0')
    floor_sign(T(5.6,0,0))
    q=t(f,237,311)
    c=T(5.25+2.63*q,0,-2.02-2.38*t(f,287,311))
    cleaning_cart(c)
    return c

def tie(m,unfold):
    box(m,.281,.233,.14,'bc2749')
    length=.49+.64*unfold
    base=m@T(0,-.1-length/2,0)
    box(base,.22,length,.082,'d3344b')
    for h in np.arange(.13,length-.03,.26):
        box(m@T(0,-.1-h,.048)@Z(22),.22,.047,.012,'ffc365')
    box(m@T(0,-.1-length,.002)@Z(45),.157,.157,.08,'d3344b')

def family(f,cart):
    bend=t(f,480,560)
    dad=T(*track(f,(0,[3,3,-3.45]),(225,[3,3,-3.45]),(287,[5.12,3,-3.28]),(311,[5.64,3,-4.87]),(364,[5.64,3,-4.87]),(448,[1.65,3,0])))@Y(-13)@X(10*bend)
    dadHands={}
    knot=pt(dad,0,.72,.64)
    if f<370:
        handle=track(f,(0,[3.9,3.6,-1.92]),(216,[4.27,3.51,-1.78]),(287,[6.68,3.38,-1.26]),(311,[6.82,3.38,-3.62]),(341,[6.82,3.38,-3.62]),(369,[7.24,3.38,-4.32]))
        foot=track(f,(0,[3.6,0,-1.95]),(230,[3.6,0,-1.95]),(287,[6.67,0,-1.18]),(310,[7.41,0,-3.2]),(369,[7.24,1.7,-4.32]))
        foot[0]+=.66*sin(f*.115)*(1-t(f,210,249))
        link(foot,handle+.18*(handle-foot),.055,'735342')
        box(T(*foot)@T(0,.091,0),1.16,.18,.37,'bbd9d4')
        dadHands[1]=handle
        if 232<=f<316:
            dadHands[1]=pt(cart,-.85,2.34,0)
            # The mop leans in a clip on the moving cart during this move.
            link(pt(cart,-.8,1.84,0),mix(foot,handle,.54),.043,TEAL)
    else:
        box(cart@T(-.66,1.79,0),.71,.19,.38,'b7d4d6')
        cyl(cart@T(-.66,3.19,0),.099,2.76,.099,'735342')
    if f>=378:
        pocket=pt(dad,-.51,.32,.57)
        offer=pt(dad,-1.07,.23,1.06)
        g=track(f,(378,pocket),(415,offer),(458,mix(offer,pocket,.6)),(494,offer),(537,knot+[0,-.29,.27]),(574,knot))
        tie(T(*g)@Y(-13)@X(10*bend),t(f,498,561))
        if f<506:dadHands[0]=g+[-.03,-.17,.06]
        if f>=490 and f<700:
            tip=g+[-.12,-.16,.07]
            jhands={1:mix(tip,[-.17,2.33,1.37],t(f,654,694))}
        else:jhands={}
        if 409<=f<506:
            cuff=reach(dad,0,dadHands[0])
            ball(cuff@T(0,-.36,.501),.51,.23,.03,'243258')
    else:jhands={}
    tiptoe=.118*t(f,517,569)*(1-t(f,652,698))
    if f<90:
        j=strike(f,T(-3.6,3.05,2),'b')
    else:
        x,y,z=track(f,(90,[-5.25,3.05,2]),(166,[-5.25,3.05,2]),(207,[-5.25,1.52,2.13]),(257,[-5.25,3.05,2]),(355,[-5.25,3.05,2]),(487,[-2.52,3,1.29]),(531,[-1.95,3,1.68]),(574,[-1.57,3,.79]))
        j=T(x,y,z)@Y(24*t(f,359,490))@T(0,-3,.5)@X(12*tiptoe/.118)@T(0,3,-.5)
    if f<165:
        mimi=T(-.14,3,-1.44)@Y(58)@X(21*t(f,92,150))
        person('a',mimi,'laugh',dad[:3,3],{0:pt(mimi,-.14,1.36,.8)} if f>=74 else None,arms=(35,105),out=(0,13))
    if f<332:
        card=track(f,(0,[-5.11,2.94,3.15]),(93,[-6.56,.095,3.21]),(192,[-6.56,.095,3.21]),(250,[-6.17,3.15,3.49]),(331,[-6.32,2.68,3.45]))
        q=T(*card)@X(-87+83*t(f,195,247))
        photo(q)
        box(q@T(-.76,0,0)@Y(-164*(1-t(f,113,161)))@T(-.75,0,0),1.5,1.32,.036,TEAL)
        if f<19:jhands[0]=card+[0,0,-.04]
        if f>184:jhands[0]=card+[-.46,0,-.04]
    person('j',j,'panic' if f<58 else 'sad' if f<360 else 'smile',
           card if 102<=f<263 else [-1,4.6,6.3] if f>=620 else knot,jhands,step=sin(f*.29) if 360<f<485 else 0,
           kneel=T(-5.25,0,2) if 188<=f<229 else None)
    person('father_new',dad,'sad' if f<487 else 'smile' if f<630 else 'happy',
           [-1,4.6,6.3] if f>=630 else pt(j,0,1.5,0) if f<396 or f>481 else pt(dad,-1,-.3,.5),dadHands,
           nod=10*sin(pi*u(f,632,653)) if f>=632 else 14*(1-t(f,610,632)),roll=-3)
    if f>=255:shutter=camera_stand(-1,6.3,4.03,170,658<=f<661)
    if f>=255:person('d',T(-.36,3,7.51)@Y(173),'smile',knot,{1:shutter} if f>=642 else None,arms=(50,33))
    return {'jax_eye':pt(j,0,1.5,.61),'knot':knot,'badge':pt(dad,.54,.2,.56),'eyes':pt(dad,0,1.6,.68)}

def compose(frame,camera_id='auto'):
    f=frame
    view(__file__,f,camera_id)
    if f<92:camera((-1.64,3.1,1.6),10.7,1,10,0,.57)
    elif f<151:camera((-1.1,3.04,-.45),13,8,14,0,.58)
    elif 642<=f<703:camera((0,3.65,1.92),9.35,44,18,0,.55)
    if 703<=f<930:
        hall(f)
        im=Image.new('RGB',(480,404),'#ffd490')
        for i in range(2):im.paste(portrait(i).resize((236,216)),(i*241,89))
        if f<864:viewer(f,828,'k','FAMILY DAY','REMAKE YOUR PHOTO',im,button='FOLLOW')
        else:person('k',T(-8*t(f,864,929),3,0)@Y(-79),'happy',step=sin(f*.39))
    elif 930<=f<1000:
        bench(0,0,5,2)
        photo(T(0,4.1,0),False,3.66)
        box(T(0,3.31,-.18),.25,1.62,.28,INK)
    else:
        return family(635 if f>=1000 else f,foyer(f))
