"""He's My Dad. Continuous physical cues in a shared Family Day hall, +Z toward audience."""
from functools import lru_cache
from math import exp
from PIL import ImageOps
import engine
from engine import render, camera
from art import phone as studio_phone, headshots
from library.actions import raise_phone
from library.jax20.AI1.common.stagecraft import (
    T,Y,X,Z,S,pt,person,t,u,mix,track,arm,reach,link,box,cyl,ball,flat,texture,texs,
    hall,phone,label,TEAL,INK,GOLD,MILK,RED,Image,ImageDraw,font,np,sin,cos,pi,dslr)
from library.jax20.AI1.S01.scene import cleaning_cart,tie
from episodes.ep08v2_clock import CUTS,LOAD,CLICK,REVEAL,END,screens

DAD='father_new'
def pulse(f,a,b,c,d):
    return t(f,a,b)-t(f,c,d)

def place(x,z=0,yaw=0,step=0):
    return T(x,3.04+.121*abs(step),z)@Y(yaw)

def reaction(m,point,limit=29):
    local=(np.linalg.inv(m)@[*point,1])[:3]
    return float(np.clip(np.degrees(np.arctan2(local[0],local[2])),-limit,limit))

def room(f,entrance=False):
    hall(f,back=-8,wide=44)
    for i in (-1,1):
        box(T(i*7.3,4,-4.42),5.8,8,.42,'286572')
        box(T(i*4.36,4,-4.06),.32,8,.55,'f9bd55')
        for h in (1.3,3.6,5.9):
            box(T(i*6.13,h,-4.13),2.87,2.04,.17,'468a8d')
            box(T(i*6.13,h,-4.01),2.54,1.74,.1,'34737b')
        for k in range(4):
            x=i*(4.72+k*.49)
            y=7.3+.12*sin(f*.061+k)
            ball(T(x,y+.41*(k%2),-3),.68,.85,.68,[GOLD,MILK,RED,TEAL][k])
            link([x,y-.29,-3],[i*5.3,5.85,-3],.015,'ffdda2')
    box(T(0,7.42,-4.19),9.3,1.75,.5,INK)
    label(T(0,7.48,-3.91),'FAMILY PHOTO DAY',8.8,1.15,INK,MILK)
    if entrance:label(T(0,6.28,-3.8),'SPECIAL GUEST  /  ACE',7,.84,GOLD,INK)
    box(T(0,.015,.9),8.74,.026,12,'b12f4d')
    for i in (-1,1):
        box(T(i*4.17,.035,.9),.074,.01,12,'ffbf61')
        for z in (.36,.65):
            box(T(i*1.84,.04,z),1.43,.012,.081,'f7dbc0')
    for i in range(-6,7):
        x=i*.58
        box(T(x,5.92+.051*x*x,-6)@Z(45+i*2),.28,.28,.08,GOLD)

def lens(f,at,width,yaw=0,elev=3,roll=0):
    # A small real dolly during held poses. Avoid changing the horizon on shot changes.
    camera(at,width*(1+.009*cos(.063*f)),yaw,elev,roll,.65)

def mop(m):
    cyl(m@T(0,2.25,0),.115,4.22,.115,'cd9155')
    cyl(m@T(0,4.36,0),.16,.41,.16,TEAL)
    box(m@T(0,.29,0),1.25,.25,.47,TEAL)
    for i in range(-6,7):
        ball(m@T(i*.108,.13,.01)@Z(-i*4),.19,.34,.71,MILK)

def print_card(m,w=1.64,kind='then'):
    key='family_'+kind
    if key not in texs:texture(key,pictures()[kind])
    box(m,w+.035,w*.89+.035,.045,MILK)
    flat(m@T(0,0,.025),w,w*.89,key)

def floor_y(m):
    return m[1,3]-.5*abs(m[1,0])-abs(m[1,1])-.5*abs(m[1,2])

def impact(f):
    # The outside foot tries to catch the load. The other leg swings clear first.
    r=u(f,2,22)
    recoil=sin(pi*r)
    fall=t(f,0,22)
    settle=.135*abs(sin(.37*(f-22)))*exp(-.115*max(0,f-22)) if f>=22 else 0
    rise=t(f,74,95)
    x=-1.62-1.43*fall+.2*rise
    y=3.04-1.5*r*r+.135*recoil+settle+1.5*rise
    j=T(x,y,.45*fall)@Y(13*fall)@Z(22*recoil-3*sin(pi*rise))@X(-21*recoil-4*fall+24*sin(pi*rise))
    b=T(3.43-.57*t(f,0,6)+.88*t(f,9,32),3.04+.05*sin(.38*f),-.04-1.04*t(f,10,36))@Y(-12-15*t(f,3,18))
    hit=pt(j,2,.58,0)
    sleeve=reach(b,0,mix(hit,pt(arm(b,0,24),0,-1,0),t(f,3,18)))
    return j,b,sleeve

def slip(f,j):
    # Fit the two rigid R6 leg boxes against the carpet independently.
    legs=[]
    for side in (-1,1):
        swing=t(f,4 if side>0 else 10,23)*(1-t(f,75,93))
        q=j@T(.5*side,-1,0)@X(-87*swing+side*16*sin(pi*u(f,1,18)))@T(0,-1,0)
        # Hinge at the hip until the lower corner clears the floor.
        for ang in range(1,95):
            if floor_y(q)>=.031:break
            q=q@T(0,1,0)@X(-1)@T(0,-1,0)
        legs.append(q)
    return legs

def skidding(f):
    k=u(f,4,26)
    slide=t(f,21,48)
    height=max(.087,2.42+1.45*k-3.82*k*k)+.063*sin(pi*slide)
    return T(-3.03+1.5*k+1.37*slide,height,1.49+.99*k+.6*slide)@X(-7-83*k)@Z(-13+45*slide-34*k)

def opening(f):
    j,b,sleeve=impact(f)
    p=sin(pi*u(f,1,24))
    up=t(f,46,67)
    getup=sin(pi*u(f,74,95))
    look=mix(pt(b,0,1.6,0),pt(skidding(f),0,0,0),t(f,34,52))
    kick=sin(pi*u(f,21,31))
    brace=arm(j,0,59-82*t(f,3,21)+65*t(f,31,61),10+34*p)
    if f<4:brace=reach(j,0,pt(skidding(f),0,-.19,-.26))
    if 16<=f<37:
        brace=reach(j,0,[-4.73,.1,.72])
    right=arm(j,1,16+94*p+48*up-18*kick+22*getup,11+12*p)
    start=len(engine.queue)
    person('j',j,'shut' if f<5 or 21<=f<26 else 'panic' if f<21 else 'sad' if f<55 else 'wow',
           look,turn=16+12*p-10*up,roll=9*p,nod=-7*p+3*t(f,25,45)+11*up,arm_pose={0:brace,1:right})
    for idx,leg in zip((1,3),slip(f,j)):
        pos=start+idx
        va,_,c,tx,k,cast=engine.queue[pos]
        engine.queue[pos]=(va,leg.T.tobytes(),c,tx,k,cast)
    signal=t(f,53,67)
    person('b',b,'cool' if f<10 else 'laugh',turn=-26+64*signal,nod=15+7*sin(.35*f),
           arms=(0,26+87*signal),arm_pose={0:sleeve})
    print_card(skidding(f))
    if f<52:
        shake=3.2*sin(f*.93)*exp(-f*.15)
        lens(f,(.07-2.82*t(f,3,34),3.07-.94*t(f,1,26),.6+.54*t(f,10,27)),9.67-3.09*t(f,8,37),5+29*t(f,4,25),5+6*t(f,9,26),shake)
    else:
        k=t(f,52,90)
        cleaning_cart(T(-7,0,-2.25))
        dad=place(-5.75+.85*k,-2.94+2.09*k,24,sin(.32*f))
        person(DAD,dad,'wow',pt(j,0,1,0),step=sin(.32*f),arms=(50-30*k,32+51*k))
        lens(f,(-3.2,2.6,.51),10.3-1.45*k,-6,14)

def pin(f):
    # Palm and shoe converge on opposite edges of the print in one camera.
    q=skidding(48)
    lower=t(f,97,111)
    shoe=T(1.98-.94*lower,3.05+.35*sin(pi*lower),2.97)@Y(-18)
    j=T(-3.01,3.05-1.51*t(f,96,109),2.27)@Y(25)@X(24*t(f,96,111))
    hand=mix([-1.65,1.67,3.48],[-.69,.15,3.32],t(f,96,114)-.42*pulse(f,115,122,123,131))
    person('j',j,'sad',pt(q,0,0,0),{1:hand},kneel=T(-3,.05,2.36))
    person('a',shoe,'cool',hand,leg=-24*sin(pi*lower))
    print_card(q)
    lens(f,(.03,.55,3.05),3.17-.44*t(f,96,127),-4,45)

def prank(f):
    if f<166:
        dad=place(-4,-2,18)
        cleaning_cart(T(-2.3,0,-.77))
        mop(T(-1.64,.1,-.61))
        person(DAD,dad,'sad',[0,3,0],arms=(15,45))
        rise=t(f,132,147)
        a=T(.65,2.23+.81*rise,.2)@X(19*(1-rise))
        center=track(f,(132,[-.49,.78,1.3]),(147,[-.62,3.08,1.61]),(165,[-.69,2.91,1.63]))
        person('a',a,'wow' if f<151 else 'cool',mix(center,pt(dad,0,1.3,0),t(f,146,158)),{0:center+[-.38,-.22,-.15]})
        print_card(T(*center)@X(-12),2.17)
        k=t(f,149,165)
        lens(f,(-.28-1.13*k,3.34,1.12),4.36+3.67*k,1,7)
        return
    if 206<=f<218:
        for i,code in enumerate(('b','a')):
            m=place(3.69*i-1.845,0,19-38*i,sin(.48*f+i)*.72)
            person(code,m,'laugh',[0,3,2],arms=(64,72),nod=8*sin(.45*f+i))
        shot=Image.new('RGB',(500,900),'#152433')
        shot.paste(pictures()['mock'].resize((500,445)),(0,212))
        text_at(ImageDraw.Draw(shot),250,112,'CAMERA',48,'white')
        phone(T(0,3.17,1.98)@Z(4*sin(.27*f)),'taunt',shot,1.64)
        lens(f,(0,3.63,1.19),5.39,1,5)
        return
    swing=t(f,166,184)
    swat=t(f,218,232)
    take=t(f,224,239)
    j=place(-1.99,0,12)
    a=place(2.21,.1,-15)
    stick=T(1.04-1.39*swing+1.38*swat,.04,1.35)@Z(-21+21*swing-59*swat)
    card=track(f,(166,[1.96,3.12,1.71]),(182,[1.58,3.1,1.69]),(218,[1.58,3.1,1.69]),(226,[.93,3,1.61]),(239,[-1.79,3,1.03]))
    grip=pt(stick,0,3.08,0)
    hand=mix(pt(j,1.5,-.9,.42),grip,t(f,213,220))
    hand=mix(hand,card+[.62,-.15,0],t(f,222,227))
    person('j',j,'wow' if f<181 else 'sad' if f<226 else 'shut',mix(grip,card,t(f,222,235)),turn=18-22*take,nod=9+4*take,
           hands={1:hand},arms=(16+50*take,20),tear=.82*t(f,182,223))
    person('a',a,'laugh' if f<227 else 'wow',pt(j,0,1.45,0),
           {0:mix(grip,pt(a,-1.5,-.8,0),swat),1:mix(card+[.59,.04,-.18],pt(a,1.47,-.81,.44),take)},roll=6*sin(.41*f))
    mop(stick)
    print_card(T(*card)@Z(-7+11*take),1.66)
    if f<206:
        # Ziggy steps in from camera right with the back of his phone facing us.
        k=t(f,183,198)
        m=T(6.3-2.87*k,2.62,4.28)@Y(-122)
        if f>=184:
            device=m@T(1.17,.29,1.82)@Y(100)
            person('b',m,'cool',hands={1:pt(device,.52,-.3,.1)},arms=(15,81))
            view=Image.new('RGB',(500,900),'#152433')
            view.paste(pictures()['mock'].resize((500,445)),(0,212))
            ImageDraw.Draw(view).ellipse((195,710,305,820),fill='#ff3456',outline='white',width=10)
            phone(device,'bully_lens',view,1.08)
    lens(f,(0,3.23,1.01),7.65-.6*t(f,166,203),-8,6)

def stats(f):
    who,num,start=('b',100000,240) if f<261 else ('a',50000,261) if f<282 else ('j',99,282)
    k=t(f,start,start+11)
    p=raise_phone(who,place(0),f/30,num,.71+.29*k,'sad' if who=='j' else 'laugh',mode='stats')
    lens(f,(0,3.86-.49*k,1.01+.52*k),3.02-1.16*k,0,7)

def badge(d):
    return pt(d,.538,.197,1.0)

def leave(f):
    cover=t(f,308,323)
    go=t(f,324,370)
    run=t(f,343,368)
    d=place(-1.57-4.4*go,-1,-8-56*go,sin(.32*f)*go)
    cart=T(-4.74-4.4*go,0,-.03)
    cleaning_cart(cart)
    point=mix(pt(d,1.5,-.85,.4),badge(d),cover)
    person(DAD,d,'sad',mix([2,4,.1],point,cover),{1:point,0:pt(cart,1.02,2.34,0)},step=go*sin(.32*f))
    j=place(2.03-3.92*run,.37,-15-40*run,sin(.44*f)*run)
    person('j',j,'sad' if f<341 else 'panic',mix([2,1,2],pt(d,0,1.49,0),t(f,335,347)),turn=-5-17*t(f,335,347),nod=9-14*t(f,335,347),step=run*sin(.44*f),tear=.64*(1-run))
    lens(f,(-1.45+.99*t(f,320,343)-3.95*run,3.52,0),4.58+5.72*t(f,318,343),-3,4)

def guest(f):
    if f<408:
        k=t(f,360,389)
        for i,code in enumerate(('c','n')):
            m=place(-1.85+3.7*i,-5.75+3.3*k,0,sin(.32*f+i)*(1-k))
            person(code,m,'smile' if f<381+5*i else 'wow',turn=-34*t(f,378+4*i,399+3*i),
                   arms=(57,57) if not i else (18,24),step=sin(.32*f+i)*(1-k))
            if i==0:dslr(m@T(-.48,-.36+.96*(1-k),1.32)@S(.66),f==361)
        if f>383:
            for i,code in enumerate((DAD,'j')):
                x=3.95+4.95*i-(f-383)*.57
                if i==0:cleaning_cart(T(x-2.98,0,1.33))
                person(code,place(x,1.17,-77,sin(.44*f)),'sad' if not i else 'panic',step=sin(.44*f))
        lens(f,(0,3.94,-3.24),9.64-.75*k,3,3)
        return
    late=f>=1080
    if late:
        # Now they want to get into the family portrait, not another selfie.
        enter=t(f,1080,1094)
        lower=t(f,1094,1106)
        m=place(0,-1.02)
        person('c',m,'smile' if f<1095 else 'sad',turn=22*sin((f-1094)*.49)*lower,
               arms=(33,24+62*lower),out=(15,35*lower))
        dslr(m@T(-1.19,-.41,1.16)@S(.55),False)
        for side,code in ((-1,'a'),(1,'b')):
            k=place(side*(5.6-2.48*enter+1.13*lower),1.13,-side*25,sin(.38*f))
            person(code,k,'panic' if f<1087 else 'happy' if f<1104 else 'sad',
                   turn=-side*23*lower,nod=17*(1-enter),arms=(57-36*enter,72+39*enter-65*lower),
                   leg=24*sin(.38*f)*(1-enter))
            studio_phone(k@T(-1.45,-.4-.73*enter,1.22),mode='off',w=.84)
        lens(f,(0,3.26,0),10.9-1.28*enter,6,6)
        return
    q=f-408
    passing=t(q,32,64)
    enter=t(q,0,18)
    decline=t(q,18,25)
    center=place(0,-2.77+5.1*passing,0,sin(q*.41)*passing)
    person('c',center,'smile' if q<17 else 'sad' if q<41 else 'smile',
           turn=24*sin((q-18)*.44)*pulse(q,17,21,32,38)-22*passing,nod=10*(1-decline),
           arms=(65-33*decline,65-33*decline),step=sin(q*.35)*passing)
    dslr(center@T(-.51,.07-.58*decline,1.41)@X(24*decline)@S(.63),False)
    if not late:person('n',place(2.78-2.48*passing,-5.43+3.5*passing,-22),'wow',turn=14*sin(.11*f))
    for side,who in [(-1,'a'),(1,'b')]:
        x=side*(6.41-3.53*enter+1.48*passing)
        m=place(x,.93-1.44*enter,-side*(49+52*enter-108*passing),sin(.43*f)*enter)
        person(who,m,'laugh' if q<38 else 'wow',turn=-side*31*passing,nod=-6+10*passing,
               arms=(75,83),leg=sin(.38*f)*32*(1-enter))
        studio_phone(m@T(-side*.67,.76,1.73)@Y(180),mode='off')
    lens(f,(0,3.89,.23),9.67-2.36*passing,0,12)

def family_pose(f):
    # Both actors share the same hand path at the refusal and badge.
    walk=t(f,472,490)
    back=t(f,548,579)
    cross=t(f,557,582)
    stop=t(f,579,605)
    dadx=-1.79-1.22*back
    dadx+=1.46*stop+.16*pulse(f,640,650,660,668)
    d=place(dadx,-.13,-38+48*walk-41*back+41*stop,back*(1-stop)*sin(.32*f))
    x=5.34-3.42*walk-1.22*back-7.71*cross+8.71*t(f,586,608)
    z=.09+3.22*sin(pi*u(f,554,610))
    stride=sin(.44*f)*(1-walk+pulse(f,560,568,606,621))
    j=place(x,z,-12-52*pulse(f,557,565,573,581)+86*pulse(f,577,584,591,605),stride)
    return j,d,stride

def reconcile(f):
    j,d,stride=family_pose(f)
    eyes=pt(j,0,1.47,0)
    deyes=pt(d,0,1.62,0)
    badge_pos=badge(d)
    linked=(pt(j,-1.5,-.63,.76)+pt(d,1.5,-.65,.76))/2
    card=pt(j,-.48,-.94+1.02*t(f,491,513),1.39)
    show=pulse(f,493,515,543,565)
    clasp=pulse(f,475,489,498,513)
    hide=t(f,511,533)
    approach=t(f,608,617)
    clear=t(f,617,637)
    pat=pulse(f,640,651,656,672)
    dhand=mix(pt(d,1.5,-.79,.54),linked,clasp)
    dhand=mix(dhand,badge_pos,hide)
    dhand=mix(dhand,linked,clear)
    dhand=mix(dhand,pt(j,-.82,2.24,-.19),pat)
    jf=mix(pt(j,-1.49,-.76,.45),linked,clasp)
    jf=mix(jf,card+[-.78,0,0],show)
    jf=mix(jf,pt(j,-2.92,.35,.22),pulse(f,569,582,591,602))
    jf=mix(jf,dhand+[.32,.03,.28],approach*(1-t(f,640,650)))
    lookback=pulse(f,514,525,528,537)
    refuse=pulse(f,532,539,552,559)
    nod=17*sin(pi*u(f,652,665))
    see=t(f,626,643)
    dadlook=mix(eyes,card,show)
    dadlook=mix(dadlook,badge_pos,hide*(1-see)*(1-pulse(f,567,579,599,614)))
    dadlook=mix(dadlook,[-7,4,-1],lookback)
    dadlook=mix(dadlook,[-8,2.5,2],pulse(f,554,565,571,587))
    if f<609:
        cart=T(-4.81-1.21*t(f,548,580),0,.58)
        cleaning_cart(cart)
        free={0:pt(cart,1,2.3,0)}
    else: free={}
    dadface='sad' if f<578 else 'wow' if f<594 else 'sad' if f<638 else 'smile' if f<653 else 'happy'
    person(DAD,d,dadface,dadlook,{1:dhand,**free},roll=3*sin(.12*f),
           turn=reaction(d,dadlook,29)+23*sin(.54*(f-532))*refuse,
           nod=nod+18*hide*(1-see)-11*pulse(f,569,581,593,604))
    jlook=mix(deyes,badge_pos,pulse(f,535,544,555,560)+pulse(f,600,608,627,635))
    jface='wow' if f<489 else 'smile' if f<532 else 'sad' if f<573 else 'wow' if f<605 else 'smile' if f<653 else 'happy'
    person('j',j,jface,jlook,{0:jf},turn=reaction(j,jlook,20),nod=5+12*pulse(f,531,543,550,562)+9*pulse(f,607,619,628,639)-9*pat,step=stride,arms=(15,20+66*show+65*pulse(f,565,582,591,606)),
           out=(8,68*pulse(f,564,580,590,605)),roll=4*sin(.1*f)-8*pat)
    if f<560:print_card(T(*card)@X(-11)@Z(32*(1-show)),1.77)
    if f<522:lens(f,(.28,3.15,.2),10.62-3.35*t(f,472,508),-3,7)
    elif f<568:lens(f,(-.24-1.02*t(f,551,568),3.67,.36),6.41+.47*t(f,544,564),3,4)
    elif f<606:lens(f,(-4+3*t(f,589,606),2.75,1),11.23,-4,18)
    else:lens(f,(.0,3.87,.54),6.07-.79*pulse(f,607,622,631,648),-3,4)

def father_son(f,final=False):
    if final:
        draw=t(f,1114,1131)
        pat=t(f,1141,1156)
        lean=.45*(1-pat)
        hand=t(f,1120,1133)-t(f,1134,1148)
    else:
        draw=t(f,722,739)
        pat=t(f,744,761)
        lean=draw*(1-pat)
        hand=0
    d=T(-1.86+.32*draw+.25*pat,3.04,-.16)@Y(14-10*pat)@T(0,-1,0)@X(18*lean)@Z(-10*lean)@T(0,1,0)
    j=T(1.89-.27*draw-.24*pat+(.0 if not final else 1.04*(1-draw)),3.04+.12*sin(pi*draw),.39)@Y(-27+19*pat)
    eyes=pt(j,0,1.48,0)
    knot=pt(d,0,.71,.655)
    k=t(f,720,742)
    tie_top=knot if final else mix(pt(j,-.94,.41,1.74),knot,k)
    tie(T(*(tie_top+[0,0,.075]))@Y(9)@Z(5*lean),1 if final else .6+.4*t(f,704,725))
    target=mix(pt(d,1.5,-.89,.49),badge(d),hand)
    if not final:target=mix(target,tie_top+[.05,-.41,-.05],pulse(f,708,718,720,734))
    target=mix(target,pt(j,-.98,.64,-.52),pat)
    dlook=mix(tie_top,eyes,t(f,715,726)) if not final else mix(eyes,badge(d),hand)
    dlook=mix(dlook,[0,4,9],pat)
    face='wow' if not final and f<718 else 'smile' if pat<.58 else 'happy'
    person(DAD,d,face,dlook,{1:target},turn=reaction(d,dlook,24),nod=6*lean+3*sin(.16*f)-5*pat,arms=(14,36))
    if final:
        left=mix(pt(j,-1.49,-.7,.52),target+[.29,0,.23],pulse(f,1125,1134,1146,1152))
    else:
        left=mix(tie_top+[.49,-.06,-.03],pt(j,-1.41,-.77,.03),pat)
    person('j',j,'cool' if final and f<1122 else 'happy' if pat>.54 else 'smile',
           mix(tie_top if not final else badge(d),[0,4,9],pat),{0:left},
           turn=-9*(1-pat)+5*sin(f*.2),nod=8*(1-pat)+3*sin(.2*f),roll=6*pat,arms=(30,14+15*pat))
    return j,d

def memory(f):
    k=t(f,668,685)
    c=place(-1.82,0,20)
    j=place(1.82,0,-23)
    pos=mix([.98,2.84,1.46],[-.03,3.37,1.88],k)
    person('c',c,'wow' if f<689 else 'smile',pos,{1:pos+[-.94,0,0]},nod=23*k)
    person('j',j,'smile',pt(c,0,1.48,0),{0:pos+[.96,0,0]},turn=-11)
    dslr(c@T(-.43,-.31,1)@S(.63),False)
    print_card(T(*pos)@X(-5),2.22)
    lens(f,(0,3.7,1.45),6.17-3.43*t(f,680,701),0,7)

def group(f):
    father_son(f,True)
    for i,code in [(-1,'c'),(1,'n')]:
        m=place(i*(4.64+.89*(1-t(f,1144,1167))),-.65,-i*18)
        person(code,m,'smile' if f<1166 else 'happy',[0,4.5,10],arms=(22,30+71*t(f,1152,1174)),roll=-i*7)

def text_at(d,x,y,title,size,color='#1a2638',anchor='mm'):
    d.text((x,y),title,font=font(size),anchor=anchor,fill=color)

def family_mom(m):
    person('m',m,'happy',roll=-4,arms=(29,68))

@lru_cache(None)
def pictures():
    # Render the actual cast for the small childhood keepsake and in-world posts.
    photos={}
    for kind in ('then','now','group','mock','garage','bakery'):
        room(0)
        if kind=='group':
            group(1179)
            camera((0,3.42,0),13.59,0,4)
        elif kind=='then':
            d=T(-1.11,2.01,-.08)@Y(17)@X(12)
            j=T(1.7,2.14,.52)@Y(-14)@S(.71)
            knot=pt(j,0,.53,.62)
            person(DAD,d,'smile',pt(j,0,1,0),{1:knot+[-.48,.05,-.07]},turn=19,nod=7,kneel=T(-1.1,.04,0))
            person('j',j,'happy',pt(d,0,1,0),turn=-15,nod=-6,arms=(10,28))
            tie(T(*knot)@S(.82),1)
            camera((.18,2.32,0),6.33,0,4)
        elif kind=='now':
            father_son(742)
            camera((.03,3.5,.5),6.44,0,5)
        elif kind=='mock':
            person('j',place(-1.4),'sad',nod=15)
            mop(T(1.27,.05,.44))
            camera((0,3,.1),6.48,0,4)
        else:
            dad=kind=='garage'
            if dad:person('lead_m',place(-1.4,0,6),'happy',roll=-4,arms=(29,68))
            else:family_mom(place(-1.4,0,6))
            person('k' if dad else 'lead_f',T(1.64,2.45,.33)@S(.79),'smile',roll=7)
            label(T(-1.39,2.98,.59),'GARAGE' if dad else 'DELIVERY',1.44,.37,TEAL)
            camera((0,3.39,0),7,0,3)
        shot=Image.fromarray(render())
        w,h=shot.size
        a=round(.343*w)
        img=Image.new('RGB',(600,534),'#fff7e7')
        img.paste(shot.crop((0,h//2-a,w,h//2+a)).resize((580,398),Image.Resampling.LANCZOS),(10,10))
        ink=ImageDraw.Draw(img)
        title={'then':'DAD + ME','now':'DAD + ME','mock':'DAD + ME ?','garage':'MY DAD','bakery':'MY MOM','group':'MY DAD. MY HERO.'}[kind]
        text_at(ink,300,464,title,45 if kind!='group' else 46)
        if kind=='group':
            ink.polygon([(300,524),(279,508),(287,499),(300,505),(313,499),(321,508)],'#d23149')
        photos[kind]=img
    return photos

def paired(f):
    k=t(f,762,784)
    for index,kind in enumerate(('then','now')):
        side=index*2-1
        q=T(.06*side,4.86-index*(3.62+.91*(1-k)),.04*index)@Z(side*(3.5+1.2*sin(f*.09)))
        print_card(q,3.93,kind)
        label(q@T(-1.21,1.46,.041),kind.upper(),1.28,.44,INK)
    lens(f,(0,3.09,0),5.11-.23*k)

# Screens use one 500 x 900 design space. All tap tests project the mesh
# corner used to render the press, including the share button on the right.
TAPS={820:('j',(82,637,418,733)),851:('n',(51,621,346,701)),
      905:('c',(51,621,346,701)),920:('c',(351,621,485,701))}
def tap_pose(f):
    when=min(TAPS,key=lambda k:abs(k-f))
    who,rect=TAPS[when]
    x0,y0,x1,y1=rect
    p=T(0,3.41,1.64)@Y(3*sin(f*.077))@X(-3)
    amount=pulse(f,when-7,when,when+1,when+7)
    loc=p@T(((x1-33)/500-.5)*1.62,(.5-(y0+y1)/1800)*1.62*1.8,.053)
    root=loc@T(1.58+.86*(1-amount),.49+.19*(1-amount),.49+.4*(1-amount))@Y(-90)
    a=root@X(-90)@T(0,-.58,0)
    return p,who,rect,root@T(-1.5,-.58,0),a

def phone_tap(f):
    p,who,rect,m,a=tap_pose(f)
    x,y,gap=pt(np.linalg.inv(p)@a,-.49,-1,-.49)
    return dict(bounds=[v/(500 if i%2==0 else 900) for i,v in enumerate(rect)],
                tip=list(map(float,[.5+x/1.62,.5-y/(1.62*1.8),(gap-.053)/1.62])))

def feed(f):
    pics=pictures()
    im=Image.new('RGB',(500,900),'#fffaf1')
    d=ImageDraw.Draw(im)
    red='#da2844'
    black='#16243a'
    d.rectangle((0,0,500,105),black)
    text_at(d,32,51,'JAX',43,'white','lm')
    text_at(d,472,55,'FAMILY DAY',23,'#ffca66','rm')
    if f>=LOAD:
        n,pct=screens(f)
        im.paste(headshots['Jax'].resize((122,122)),(189,132))
        text_at(d,250,292,'Jax',42)
        if pct is not None:
            d.ellipse((115,333,385,603),outline='#ebdfd2',width=18)
            d.arc((115,333,385,603),-90,-90+3.6*pct,fill=red,width=18)
            text_at(d,250,471,str(pct)+'%',66)
        else:
            text_at(d,250,406,f'{n:,}',68)
            text_at(d,250,490,'Subscribers',34)
            d.line([(48+11*i,732-4*i-.095*i*i+10*sin(i*.88)) for i in range(min(37,2+f-REVEAL))],fill='#078279',width=9)
        return im
    if f>=954:
        for i,(kind,words) in enumerate((('garage','MY DAD TOO!'),('bakery','PROUD OF YOUR DAD!'))):
            y=125+i*375+round(245*(1-t(f,952+11*i,962+11*i)))
            im.paste(pics[kind].resize((346,308)),(77,y))
            text_at(d,250,y+333,words,28,red)
        return im
    who='Jax' if f<835 else 'Theo' if f<887 else 'Ace'
    text_at(d,250,156,"HE'S MY DAD",41)
    d.polygon([(437,170),(418,150),(426,141),(437,147),(449,141),(457,150)],red)
    for i,kind in enumerate(('then','now')):
        im.paste(pics[kind].resize((244,217)),(4+i*248,192))
        text_at(d,125+250*i,434,kind.upper(),28,red)
    n=99+int(f>=851)+int(f>=905)
    text_at(d,250,524,f'{n} subscribers',44)
    if f<835:
        d.rounded_rectangle(TAPS[820][1],40,red if f<820 else '#087567')
        text_at(d,250,685,'POST' if f<820 else 'POSTED',38,'white')
    else:
        clicked=f>=(851 if f<887 else 905)
        d.rounded_rectangle(TAPS[851][1],39,black if not clicked else '#07796b')
        text_at(d,198,660,'Subscribed' if clicked else 'Subscribe',32,'white')
        d.rounded_rectangle(TAPS[920][1],35,'#e8dace')
        text_at(d,418,660,'Sent' if f>=920 else 'Share',24)
    im.paste(headshots[who].resize((81,81)),(33,767))
    text_at(d,132,805,who+'  /  You',28,black,'lm')
    return im

def device(f):
    if f<930:
        p,who,rect,m,a=tap_pose(f)
        person(who,m,'smile',arm_pose={1:a})
    else:p=T(0,3.41,1.64)@Y(2*sin(f*.077))@X(-3)
    phone(p,'ep08v2',feed(f))
    lens(f,(0,3.41,1.69),1.99-.097*sin(f*.084),0,3)

def frame(f):
    pictures()
    room(f,360<=f<472)
    if f<96:opening(f)
    elif f<132:pin(f)
    elif f<240:prank(f)
    elif f<305:stats(f)
    elif f<360:leave(f)
    elif f<472:guest(f)
    elif f<668:reconcile(f)
    elif f<703:memory(f)
    elif f<762:
        father_son(f)
        lens(f,(0,3.81,.61),6.13-.76*pulse(f,708,731,746,760),-2,4)
    elif f<807:paired(f)
    elif 864<=f<887:
        d=place(-1.71,0,11)
        j=place(1.84,.25,-12)
        person(DAD,d,'wow' if f<874 else 'happy',turn=17,nod=15-12*t(f,872,883),arms=(14,54))
        tie(d@T(0,.72,.63),1)
        person('j',j,'happy',turn=-19,nod=-4+8*sin(.31*f),hands={0:[.42,2.66,1.92]})
        studio_phone(T(.06,2.94,1.98)@Z(4*sin(.18*f)),100,'Jax','live_result',1.31)
        lens(f,(0,3.76,1.16),5.42,1,5)
    elif 835<=f<843 or 887<=f<897:
        code='n' if f<843 else 'c'
        m=place(0)
        person(code,m,'smile',arms=(73,66),nod=12-8*sin(.23*f))
        studio_phone(m@T(0,.13,1.63)@Y(180),mode='off')
        lens(f,(0,3.86,.8),4.38,0,4)
    elif 930<=f<954:
        for i,code in [(-1,'a'),(1,'b')]:
            person(code,place(1.91*i),'panic',turn=-i*52*t(f,932,946),arms=(54,32),nod=6*sin(.41*f))
        lens(f,(0,4.14,0),6.68)
    elif f<1080:device(f)
    elif f<1114:guest(f)
    elif f<1155:
        father_son(f,True)
        lens(f,(.42,3.78,.3),7.15,0,5)
    elif f<1180:
        group(f)
        lens(f,(0,3.37,0),13.41,0,5)
    else:
        q=T(0,3.46,0)@Z(-4+4*t(f,1180,1199))
        print_card(q,5,'group')
        lens(f,(0,3.43,0),5.78-.35*t(f,1180,1199))
    return render()
