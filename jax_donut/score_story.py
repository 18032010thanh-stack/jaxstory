"""Scene blocking and camera beats. u = normalized time, v = dialogue cut."""
from score_action import *

def counter(color='7c4736',h=2.4,z=2.33,w=10):
    box(T(0,h/2,z),w,h,1.4,'ffedd2','wood',2)
    for x in range(-4,5):
        box(T(x,h*.48,z+.704),.93,h*.87,.026,'ffe5c2','wood',2)
    place('wicker_basket_01',T(-w*.41,h+.1,z),width=1.48)
    block(0,h,z,w+.1,.18,1.59,'fff6d9')
    for x in range(-4,5):
        ball(T(x,1.56+.024*x*x,z+.74),.16,.16,.16,'ffdb9b')
def meal(i,b):
    for x in [-3.4,0,3.4]:
        place('painted_wooden_chair_01',T(x,0,-.54)@Y(180)@S(1.25,1,1),height=3.43)
    place('painted_wooden_table',T(0,0,2.32)@S(1.84,1,1.07),height=2.52)
    box(T(0,2.534,2.41),11.57,.022,1.48,'ca4a36' if i in (6,7,8) else '238489','linen',-8)
    for z in (1.81,3.01):block(0,2.551,z,11.56,.01,.043,'ffe6a0')
    flowers(-5.17,2.53,1.69,1.03)
    place('pot_enamel_01',T(4.95,2.54,3.04),width=1.45)
    for j,x in enumerate([-3.35,0,3.35]):
        kit('bowl',T(x,2.57,1.55)@S(2.46))
        kit('chopstick',T(x+.92,2.57,1.73)@S(3.3))
        kit('chopstick',T(x+1.08,2.57,1.73)@Y(3)@S(3.3))
    cyl(T(0,2.61,2.96),3.6,.138,1.72,'fdfef0')
    if i in (6,7,8):
        for x in (-3.,3.):kit('orange',T(x,2.56,3.21)@S(3.14))
    elif i==45 or i==46 or i==47:
        kit('fish',T(0,2.68,2.95)@Y(90)@S(4.4,2,4.7))
        for j in (-1,1):kit('pepper',T(j*1.21,2.68,3.18)@Y(65)@S(2.55))
    elif b:
        for x in (-.8,0,.8):cyl(T(x,2.78,3.01)@X(90),.26,.68,.26,'c65b49')
    else:
        kit('pot',T(0,2.71,2.9)@S(2.51))
        for x in (-3,3):
            for j in (-1,0,1):kit('orange',T(x+j*.59,2.56,3.2)@S(3.42))
def story(i,t,u,v):
    b=u>=v
    q=ease(u);r=ease((u-v)*5)
    w=(u-v)/(1-v) if b else u/max(.01,v)
    zoom=ease(w);d=1 if i%2 else -1
    def who(n,x=0,z=0,a=0,m='smile',**kw):return star(n,x,z,a,m,t,u,**kw)
    def cam(x=0,y=3.77,width=6.4,yaw=0,elev=5,z=0,pan=0,lens=.68):
        camera((x+pan*(zoom-.5),y+.13*sin(w*pi),z),width*(1.07-.14*zoom),yaw+d*(zoom-.5)*12,elev+2*sin(w*pi),d*.81*sin(w*pi),lens=lens)
    def pair(x=0,y=3.73,width=8.6):cam(x,y,width,-d*6,5,0,.44)
    def faceat(x,z=0,y=4.26,yaw=0,width=3.82):cam(x,y,width,yaw,2,z,.23)
    def card(name,mark=0):
        block(0,4.51,4.26,7,8,.1,'915636',False)
        box(T(0,4.51,4.33),6,8,.03,'f5d3af','wood',2,False)
        pos=T(0,4.51,4.51)@Y(5-9*zoom)@Z(5-7*zoom)
        sheet(pos,name,mark)
        cam(0,4.51,2.22,0,2,4.51,0,.47)
    if i in (1,12,15,18,28,29,48,49):
        lane()
        if i==48:
            who('jax',-1.86,0,35,'smile wow panic',look=29,gesture=r)
            who('remy',1.7+q,1-11*q,168,'happy',walk=1,held='10 VĂN bro')
            if b:faceat(-1.86,0,4.4,32)
            else:cam(.3,3.2,8.93,8,9,-2)
        elif i==28:
            who('tu',-2.05,0,47,'happy laugh',look=21,gesture=.85)
            who('jax',2.12,0,-35,'wow sad',look=-22+42*r)
            if b:faceat(2,0,4.32,-24)
            else:pair()
        elif i==18:
            for s,n in [(-1,'tu'),(1,'sau')]:
                who(n,s*(3.7+1.35*q),-2-6*q,-s*(40+116*ease(u*3)),'happy panic',walk=1)
            who('jax',0,0,11,'smile cool wink',held='pen',raiseby=ease(u*4))
            if b:faceat(0)
            else:cam(0,3.66,9.5,0,3,-1)
        elif i==49:
            who('jax',0,3*q,7,'panic wow',gesture=1,chat=True,walk=.9)
            faceat(0,3*q,4.14,9,5.45 if not b else 3.51)
        else:
            z=3*u-1.5
            who('jax',0,z,(-22+40*q),'cool smile wink' if i!=29 else 'wow sad',walk=.79,look=11-20*q,
                held={1:'10 VĂN',12:'pen',15:'pen',29:'essay'}[i],side=-d,raiseby=.33+.68*ease(u*3),down=(14 if i==29 else 0))
            if b and i==1:cam(.48,3.79,4.54,-11,6,z+.36)
            elif b:faceat(0,z,4.02,8,4.98)
            else:cam(0,3.77,7.65,-9,-4,z,.57)
    elif i in (2,3):
        outlet('pho')
        block(0,2.43,2.42,6.3,.21,2.79,'216add')
        for s in (-1,1):block(2.7*s,1.16,2.5,.26,2.43,.33,'2f4b97')
        kit('bowl',T(1.13,2.54,2.75)@S(3.25))
        cyl(T(1.13,3.14,2.75),1.51,.055,1.51,'eda94e')
        for j in range(6):ball(T(1.1+.54*sin(j*2),3.21,2.73+.45*cos(j*2)),.18,.09,.19,'4d9932')
        who('ben',1.74,0,-26,'happy cool wow' if i==2 else 'wow sad panic',held='3 TOÁN',side=-1,raiseby=.12+.92*ease((u-.49)/.18) if i==2 else .96-.53*q,look=-13,down=10)
        who('shop',-2.33,0,40,'smile wow' if i==2 else 'cool happy',gesture=.72*r,chat=i==3 and b,look=19)
        if b and i==2:faceat(1.02,1,3.96,-12,4.72)
        elif i==3 and u>.77:faceat(1.74,0,4.39,-9,3.18)
        elif i==3:cam(-1.23,3.73,6.7,19,12)
        else:cam(0,4.21,9.17,1,3)
    elif i==4:
        campus(True)
        who('rosa',0,1,8,'cool wink',held='10 VĂN',side=-1,walk=.4)
        for s,n in [(-1,'theo'),(1,'ben')]:who(n,s*3.68,-.92,8*s,'cool',walk=.59)
        cam(0,3.36,11.35 if b else 4.67,0,-6)
    elif i in (5,20,22,23):
        home('living')
        if i==5:
            who('dad',0,0,14,'cool laugh',held='book',side=-1,gesture=.55)
            cam(-.43,3.87,5.07 if b else 7.36,15,1)
        elif i==20:
            for s,n in [(-1,'dad'),(1,'mom')]:
                who(n,s*2.13,1+q,s*-27,'smile sad',held='ink',side=-s,look=-14*s,raiseby=.75+.25*ease(2*u))
            if b:cam(0,3.63,4.75,1,12,3.24)
            else:pair(0,3.58,9.6)
        else:
            who('jax',-1.59,-1.91,20,'smile wow',seat=True,base=.43,look=32,down=7,gesture=.35)
            a=ease((u-.29)*1.88) if i==23 else 0
            who('remy',1.35+2.6*a,.76+3*a,-51+143*a,'smile wink',held='notebook',look=-16+19*a,walk=a,chat=b and i==22)
            if i==22 and b:faceat(1.33,.76,3.31,-32,3.65)
            else:cam(.1+2.05*a,3,8.36,14,9,-.2)
    elif i in (6,7,8):
        home('rest');meal(i,False)
        who('dad',0,0,0,'laugh cool' if i==6 else 'wow panic sad',seat=True,held='book' if i==6 else 'bill',raiseby=.97 if i==6 else .98-.04*r,look=(21 if i==8 else -11),chat=i!=7 and b)
        who('jax',-3.63,0,39,'happy wow',seat=True,look=12)
        who('shop' if i==8 else 'mom',3.71,0,-39,'smile wow',seat=i!=8,look=-10)
        if i==7 and not b:card('bill')
        elif i==8:cam(1.68,3.95,7.04,20,5)
        elif b:faceat(.15,.34,3.71,6,4.31)
        else:cam(0,3.58,11.83,-6,10,1.31)
    elif i in (9,10):
        kitchen()
        who('dad',-2.18,0,23,'sad wow',held='soap',gesture=.69,side=-1,look=20*r)
        who('boss',2.11,0,-31,'shut sad',held='soap',side=-1,gesture=.61,look=-22)
        for j in range(11):cyl(T(.04,2.58+j*.168,3),1.42,.145,1.42,'eef1ff')
        if i==9:cam(-2,3.82,5.08,-6,6)
        elif b:pair(0,3.84,9.15)
        else:faceat(2.15,0,4.4,9)
    elif i in (11,16,17):
        outlet('bread' if i==16 else 'veg')
        if i==11:
            who('jax',1.97,0,-31,'sad wow',held='0,25 HÓA',side=-1,look=-10)
            who('sau',-2.08,0,32,'cool happy',held='pepper',look=15,raiseby=r)
            if b:pair()
            else:cam(1.41,4,4.98,-16)
        elif i==16:
            who('tu',0,2*q-1,-25+39*q,'cool yum laugh',walk=1-r,held='bread' if b else '',raiseby=1.14,gesture=.61)
            if b:prop(T(-1.16,3.92,2*q+.91)@Z(8),'bread')
            cam(0,3.46,5.32 if b else 7.65,3,3,2*q-1)
        else:
            who('sau',0,0,-24+39*q,'sad cool wink',held='phone',side=-1,look=-10,raiseby=.46+.68*r,gesture=r)
            cam(-.14,4.02,4.76 if b else 6.88,-15+28*q,4)
    elif i in (13,44):
        home('study')
        h,p=who('jax',0,0,-7,'smile cool' if i==13 else 'sad smile happy',seat=True,held='pen',raiseby=.84+.09*sin(13*t),down=26-22*r)
        sheet(T(.22,2.62,1.79)@X(-90)@Z(6),'10 VĂN dad' if i==13 else '6 HÓA')
        if i==13 and b and u<.64:card('10 VĂN dad')
        else:cam(0,3.41,4.67 if b else 6.65,20-33*q,16)
    elif i==14:
        home('hair')
        who('dad',-2.11,0,37,'smile wow panic',look=13)
        who('tu',2.04,0,-30,'happy laugh',held='10 VĂN dad',side=-1,look=-19)
        if b and w>.4:faceat(-2.1,0,4.48,31)
        else:pair()
    elif i in (19,24,25,26,27,30,36,50,51,52):
        home('living') if i==26 else campus(False) if i==36 else outlet('tea')
        if i==19:
            who('jax',-1.97,0,22,'smile yum wink',held='tea',look=21*r,raiseby=1.05)
            who('ben',2.04,0,-32,'wow happy',held='tea',side=-1,raiseby=r,look=-13)
            if b:pair(0,3.89,8.63)
            else:cam(-1.56,4,5.61,9,0)
        elif i in (24,27,51):
            counter()
            tea(T(-1.41,3.07,2.42))
            who('shop',1.94,0,-28,'smile happy laugh',held='phone' if i==51 else 'essay',side=-1,raiseby=.36+.66*ease(3*u),look=-9,chat=i==27 and b)
            if i==51:
                who('tu',-2.9,.1,42,'cool laugh',look=19,down=14)
                who('sau',-.64,-2,14,'happy smile',gesture=.52)
                sheet(T(-1.45,2.55,2.42)@X(-90),'10 VĂN bro')
                cam(0,4.36,10.35 if not b else 7.38,-16+34*q,13,1)
            else:
                who('jax',-2.24,0,29,'smile wow' if i==24 else 'sad panic',held='10 VĂN' if i==24 else 'tea',raiseby=1-.74*r,look=21)
                if b and i==24:cam(.76,3.88,5.34,-19,5,1)
                elif i==27:faceat(1.87,0,4.37,-26,4.06)
                else:cam(0,4.32,9.65,3,2)
        elif i==50:
            who('remy',0,1+q,121-115*ease(u*2.35),'happy wink',held='10 VĂN bro',side=-1,raiseby=.45+.56*r,chat=b,gesture=r)
            cam(-.19,3.14,4.18 if b else 6.52,-12,3,1+q)
        elif i==52:
            who('jax',1.99,0,-29,'wow sad panic',look=-22+44*ease((u-.68)*5))
            who('ben',-2,0,32,'smile laugh',held='10 VĂN bro',look=22,down=16*(1-r),chat=b)
            if u>.72:
                faceat(2,0,4.45,1,3.09)
                if u>.82:duck(T(2.83,3.04+pop((u-.82)/.12)*.79,1.02)@Z(-15)@S(.65))
            elif b:pair(0,3.8,8.9)
            else:faceat(-1.57,.38,4.15,19,4.79)
        elif i==26:
            h,p=who('jax',0,0,19,'happy shut panic',gesture=.91,chat=not u>.6)
            soap(h@T(0,.8,.09))
            cam(0,4.38,4.67,16-28*q,2)
        else:
            who('jax',0,0,-13+24*q,'smile wow panic' if i==25 else 'wow sad shut',held='tea' if i in (25,36) else 'essay',side=-1,raiseby=1.22-.43*q,look=-8,down=8+14*q)
            if i==25 and b or i==30:card('6 VĂN essay',1)
            else:cam(-.31,4.04,4.65 if b else 5.41,12-19*q,7)
    elif i in (21,35,45,46,47):
        home('dine')
        meal(i,b)
        if i in (21,35):
            who('jax',0,0,0,'happy sad',seat=True,down=19,gesture=.3)
            who('dad',3.45,0,-28,'happy shut',seat=True,down=10)
            who('mom',-3.45,0,25,'smile sad',seat=True,look=13)
            if not b:cam(0,3.04,11.81,0,17,1.71)
            else:cam(.22,3.04,5.82,-16,22,1.41)
        else:
            who('jax',0,0,34 if i==47 else 12,'happy smile',seat=True,look=22 if i!=45 else -8,gesture=.45,chat=i==47 and b,pat=i==47)
            who('mom',-3.55,0,29,'smile happy',seat=True,look=19)
            if i==45:
                who('dad',3.53,0,-28,'smile happy',seat=True,gesture=.68)
                if b:cam(0,2.98,5.25,6,28,2.61)
                else:cam(0,3.56,11.31,5,11,1)
            else:
                who('remy',3.21 if i==46 else 2.51,(-2+2*q) if i==46 else .53,-21,'wink laugh',held='10 VĂN bro',side=-1,base=.33 if i==46 else 0,raiseby=1.14,walk=1-q if i==46 else 0,chat=b and i==46,look=-21)
                if i==46 and b:cam(2.87,3.81,4.91,4,4)
                else:cam(1.35,3.74,7.04,14,9)
    elif i in (31,34,36,37,38,39,40,41,42,43):
        campus(False)
        if i==31:
            who('jax',-2,1,118+51*q,'wow',walk=.87,look=15,down=-23)
            cam(-.53,5.9+4*q,12.9,-8,-12,-3)
        elif i==34:
            who('dad',-2.05,0,29,'shut sad',held='book',side=-1,down=16)
            who('mom',2.06,0,-26,'sad smile',held='pen',look=-11)
            pair(0,3.43,8.8)
        else:
            who('jax',-2.13,0,38,'sad smile' if i>=42 else 'wow sad',held='essay' if i==37 else '',raiseby=1-.47*r,look=18,chat=b and i in (37,41),down=13 if i==41 else 2)
            who('mom',2.04,0,-37,'wow smile' if i<41 else 'smile happy',look=-18,held='2 TOÁN' if i==43 else 'pen',side=-1,raiseby=r if i==43 else .58,chat=i in (38,42),gesture=.42)
            if i==39:
                lift=ease((u-.19)/.26)
                card('6 VĂN essay',1-lift)
                if u<.57:
                    corner=T(1.66-.61*ease(u*7)+lift*1.12,4.78+.16*lift,4.73)@Z(-8)
                    box(corner,.99,.47,.33,'ffd1ac')
                    box(corner@T(.67,0,0),.53,.51,.37,'0abc73')
            elif i==40:card('review')
            elif i==38 or i==42 and b:faceat(2,0,4.26,-33,4.07)
            elif i==41 or (i==37 and b):faceat(-2,0,4.19,6,4)
            elif i==43 and b:cam(1.34,3.97,4.31,-18,3,1)
            else:pair(0,3.76,8.86)
    elif i in (32,33):
        home('class')
        if i==32:
            for x in [-2.29,2.67]:chair(x,-.69);desk(x,2.26)
            who('mom',-2.29,0,11,'cool smile',seat=True,held='pen',down=23,raiseby=.74+.08*sin(14*t))
            sheet(T(-1.57,2.62,2.19)@X(-90),'6 VĂN essay')
            who('boss',2.66,0,-8,'shut',seat=True,down=23+7*sin(t*4),tilt=7)
            if b:faceat(2.5,0,3.77,-7,4.73)
            else:cam(-1.44,3.67,6.1,17,14)
        else:
            who('dad',1.97,0,-30-117*q,'sad panic',look=-14+32*q,down=16,fold=True)
            who('rosa',-2.14,0,37,'cool',gesture=.84,look=16)
            cam(.23,3.89,8.45,17-19*q,4)
    else:raise ValueError(i)
