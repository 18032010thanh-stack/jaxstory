"""The other 46 scenes: acting, props, and story-driven cuts. Camera is in world space."""
from takes import *
from score_story import meal, counter

def backpack(m):
    box(m,1.42,1.49,.69,'333463')
    box(m@T(0,.61,.06),1.42,.3,.69,'554793')
    box(m@T(0,-.22,.41),1.32,.76,.21,'756ece')
    box(m@T(0,.06,.524),1.14,.046,.036,'ffbe3c')
    for s in (-1,1):box(m@T(s*.26,.89,0),.12,.44,.11,'282447')
    box(m@T(0,1.07,0),.61,.09,.12,'282447')
    label(m@T(0,-.29,.54),.58,.3,'10','fff5dc','cb3245')

def serving():
    for s in (-1,1):
        c=T(s*3.25,2.65,3.02)
        cyl(c,2.58,.14,1.49,'e9f4ff')
        if s<0:
            for a in (-1,0,1):
                q=c@T(a*.65,.16,0)
                for j in range(6):
                    ball(q@X(j*32)@T(0,.02,.39),.41,.29,.32,'ff873a' if j%2 else 'ffb865')
                ball(q@T(.09,.08,.44),.08,.08,.08,'321917')
        else:
            for k in range(6):
                q=c@T(.68*(k%3-1),.25,.61*(k//3-.5))@Y(k*13)
                box(q,.58,.39,.52,'9e3e1f')
                box(q@T(0,.106,0),.61,.11,.53,'ffd587')
    cyl(T(0,3.41,2.91),1.44,.06,1.44,'e89c31')
    for k in range(12):ball(T(.57*sin(k*3.1),3.51,2.92+.5*cos(k*2.3)),.25,.15,.21,'69a139' if k%2 else 'ff6544')

def noodles():
    for x in (-3.35,0,3.35):
        cyl(T(x,3.026,1.55),1.14,.054,1.14,'d68325')
        for j in range(16):
            ball(T(x+.44*sin(9*j),3.061+.012*j,1.54+.34*cos(j*8)),.31,.081,.15,'ffde6d')

def report(name,q,cover=False,flip=0,extra=False):
    box(T(0,4.5,4.18),9,9,.1,'ffdbac','wood',2)
    m=T(0,4.51,4.81)@Y(180*flip)@Z(-4+8*q)
    sheet(m,name)
    if flip>0:flat(m@Y(180)@T(0,0,.026),1.54,1.91,paper('review'))
    if cover:
        shift=step(q,.1,.45) if extra else 0
        blob=m@T(.014+shift*1.53,.197+.25*shift,.059+.24*shift)
        if shift<1:
            ball(blob,1.27,.205,.032,'a73514')
            ball(blob@T(.31,-.05,.001),.27,.15,.04,'c63b18')
        if extra and shift<1:
            pinch=1-step(q,0,.1)
            hand=blob@T(.72+.9*pinch,.05,.07)@Z(-9)
            box(hand,.57,.34,.21,'ffd1ac')
            box(hand@T(.97,0,0),1.46,.37,.27,'08a96d')
    for s in (-1,1):
        box(T(s*1.06,4.08,4.84)@Z(s*18),.69,.48,.21,'ffd1ac')

def writer(name,x,z,t,p,lift=0):
    # Nib stays on the desk while the hand traverses the page.
    m=T(x,2.46,z)@Y(-7)@X(5-5*lift)
    tip=V(x+.06+.62*(.5-.5*cos(t*6)),2.655+.23*lift,z+1.54+.09*sin(t*25)+.22*p)
    hand=aim(m,1,tip+V(.27,.46,-.19))
    p0=palm(hand)
    rod(tip,p0+unit(p0-tip)*.63,.081,'1643a5')
    rod(tip,tip+.11*unit(p0-tip),.086,'ffca6e')
    perform(name,m,t*30,'smile' if lift>.6 else 'cool',11-24*lift,20+3*sin(6*t)-23*lift,(arm(m,-1,72,14),hand),-3+6*lift,True,(15,49))

def classroom():
    home('class')
    for x in (-2.5,2.5):
        desk(x,1.97);chair(x,-.71)
        sheet(T(x+.23,2.62,1.69)@X(-90)@Z(7),'6 VĂN essay' if x<0 else '2 TOÁN')
    for s,n in [(-1,'tu'),(1,'sau')]:
        star(n,6.32*s,-.31,-9*s,'shut' if s==1 else 'smile',.5,.5,seat=True,down=17,held='pen',raiseby=.78)

def hallway():
    # Clear sightlines in the quiet parent / child dialogue.
    ground('777e9c')
    block(0,5,-6.08,38,13,.34,'505b93',False)
    for j in range(-4,5):
        q=T(4.82*j,4.71,-5.83)
        box(q,4.42,5.35,.11,'ffcd78','',1,False)
        box(q@T(0,0,.18),.13,5.31,.16,'705442')
        box(q@T(0,.73,.18),4.42,.13,.16,'6c4c37')
        box(q@T(2.38,-.41,.23),.5,9.7,.68,'ccb080')
        box(q@T(0,-2.81,.29),4.94,.24,.9,'fff4dd')
    for x in (-6.95,7.28):kit('pottedPlant',T(x,0,-2.1)@S(13.7))

def bathroom():
    ground('a0d3d9')
    block(0,5,-4.1,23,13,.2,'78c6d8')
    for j in range(-8,9):block(j*1.4,5,-3.98,.03,12,.04,'c8e5e9')
    for j in range(9):block(0,j*1.4,-3.98,23,.03,.04,'c8e5e9')
    for s in (-1,1):block(s*1.01,3.47,-3.8,.15,.22,.47,'dedede')
    cyl(T(0,3.47,-3.51)@Z(90),.11,2.5,.11,'dfeced')
    box(T(-.16,2.55,-3.41),1.37,1.91,.14,'ffe6a0','linen',-8)
    for y in (1.78,1.97):block(-.16,y,-3.33,1.36,.06,.025,'e08c4c')
    place('wicker_basket_01',T(-3.37,0,-2.74),width=2.27)
    block(-2.3,5.11,-3.49,4,.21,.87,'f7feff')
    for j,c in enumerate(('db426c','ffb536','3079c0')):
        cyl(T(-3.37+.89*j,5.78,-3.48),.56,1.16,.56,c)
        cyl(T(-3.37+.89*j,6.47,-3.48),.34,.23,.32,'fffce2')
    for i in range(9):cyl(T(2.65+i*.5,4.45,-3.55),.57,8.89,.56,'fff6d2' if i%2 else 'fffdf6')

def story(i,t,u,v):
    b=u>=v
    q=ease(u);r=step(u,v,v+.18);f=t*30
    w=clamp((u-v)/(1-v)) if b else u/v
    def actor(n,x=0,z=0,a=0,m='smile',**kw):
        # Glance ahead of the body, settle into the last held reaction.
        kw.setdefault('look',0)
        if abs(kw['look'])>7 and not kw.get('walk',0):
            target=kw['look']
            shoulder=step(u,.16,.42)
            kw['look']=target*(.5+.5*step(u,.045,.26)-.26*shoulder)
            a+=target*.26*shoulder
        return star(n,x,z,a,m,t,u,**kw)
    def shot0(x,y,z,width,angle=0,height=4,motion=0,push=.04,prog=None,roll=0):
        p=ease(w if prog is None else prog)
        camera((x,y,z),width*(1+push*(1-2*p)),angle+motion*(p-.5),height,roll,lens=.68)
    def close(x,y,z,yaw,width=3.9,el=3):shot0(x,y,z,width,yaw,el,5)
    def pair(x=0,y=3.74,z=.19,width=8.95,a=0):shot0(x,y,z,width,a,6,6,.033,u)
    if i in (1,12,15,18,28,29,48,49):
        lane()
        if i==1:
            z=-2+5.9*u
            actor('jax',0,z,12-24*q,'smile cool wink',walk=.91,held='10 VĂN',side=-1,raiseby=.41+.62*step(u,.18,.48))
            if not b:shot(f,0,49,(0,4.41,-2,10.2,5,14),(-.31,3.91,1.68,6.02,-9,-5))
            else:
                shot0(-.51,3.95,z+.42,4.51,5,5,-10,.048)
                if u<.81:label(T(-.36,2.46,z+1.74),2.92,.57,'1 ĐIỂM = 10.000 Đ','184c51','fff6ce')
                else:label(T(-.36,2.46,z+1.74),2.92,.57,'0 ĐIỂM = NHỊN','a0332f','fff6ce')
        elif i in (12,15):
            z=-2.7+4.8*u
            actor('jax',.3,z,-21+39*q,'smile cool wink',held='pen',side=1 if i==12 else -1,raiseby=.35+.73*step(u,.15,.52),walk=.89,look=15-30*r)
            if i==15:
                actor('tu',-3.35,-3.5+u*2,30,'smile',walk=.51)
                actor('sau',4.24,-4,12,'cool',held='phone')
            if b:close(.32,4.31,z+.36,-6 if i==15 else 21,4.32)
            else:shot0(.25,3.57,z,7.64,21 if i==12 else -16,5,13,.04)
        elif i==18:
            split=step(u,.29,.73)
            for s,n in [(-1,'tu'),(1,'sau')]:
                actor(n,s*(3.18+2.9*split),-2.35-7.2*split,s*(-27+181*step(u,.2,.43)),'happy wow panic',walk=step(u,.21,.38))
            actor('jax',0,.3,9,'smile cool wink',held='pen',raiseby=.03+1.01*step(u,.04,.25))
            if b:close(.04,4.26,.44,6,4.56)
            else:shot0(0,3.52,-1,10.33,4,7,7,-.12)
        elif i==28:
            actor('tu',-2.26,0,42,'happy laugh',look=27,gesture=.85*step(u,.06,.22))
            actor('jax',2.12,0,-33,'smile wow sad',look=-23+53*r)
            if b:close(2.1,4.41,.1,-14,3.44)
            else:pair()
        elif i==29:
            actor('jax',0,0,-13,'cool wow panic',held='essay',side=-1,down=13+8*r,look=-4-13*r)
            if not b:shot0(-.36,4,0,5.73,18,8,-18)
            else:close(-.45,4.24,.46,-13,4.2)
        elif i==48:
            actor('jax',-2,0,79,'smile wow panic',look=11-43*r,gesture=r)
            actor('remy',1.8-.9*q,1.5-12*u,173,'happy',walk=1.18,held='10 VĂN bro')
            if b:close(-1.91,4.48,.13,30,3.12)
            else:shot0(.35,3.17,-2-4*u,8.72,16,11,-9)
        else:
            z=-2+7*u
            actor('jax',0,z,6,'panic wow',gesture=.89,chat=True,walk=1.11,tilt=4*sin(8*t))
            shot0(0,3.51+.78*q,z,7.09-3.47*q,3,-6,10,0,u)
    elif i==4:
        campus(True)
        z=2*u-1
        actor('rosa',0,z,11,'smile cool wink',held='10 VĂN',side=-1,walk=.52)
        for s,n in [(-1,'theo'),(1,'ben')]:
            _,hands=actor(n,3.81*s,z-.97,12*s,'cool',walk=.67,look=17*s*r,gesture=.21)
            backpack(hands[-s]@T(0,-.69,.3)@S(.92))
        if b:shot0(0,3.38,z,11.62,1,-3,-6)
        else:close(-.34,3.86,z+.46,-9,5.43)
    elif i in (5,20,22,23):
        home('living')
        # Seed the duck pillow as an ordinary object before the essay.
        duck(T(-3.31,2.79,-1.74)@Y(26)@S(1.16))
        if i==5:
            actor('dad',0,0,-8+23*q,'cool laugh shut',held='book',side=-1,gesture=step(u,.06,.29)*(1-r),down=10*r)
            if b:close(-.24,4.32,.52,11,4.53)
            else:pair(-.31,3.84,0,7.6,12)
        elif i==20:
            for s,n in [(-1,'dad'),(1,'mom')]:
                actor(n,s*2.18,.15+1.28*q,s*(-6-13*q),'smile wow sad',held='ink',side=-s,look=-s*14,raiseby=.31+.63*step(u,.24,.71),walk=.4*(1-r),down=12*r)
            if u>.62:shot0(0,3.49,2.96,4.27,3,10,7,.06,step(u,.62,1))
            else:pair(0,3.64,.4,9.47)
        else:
            flee=step(u,.26,.96) if i==23 else 0
            x=1.34+4.58*flee
            z=.35+3.91*flee
            actor('jax',-1.35,-1.91,11+18*q,'smile wow',seat=True,base=.43,look=32,down=7,gesture=.34 if i==23 else .12)
            actor('remy',x,z,-52+108*step(flee,0,.6),'smile wink',held='notebook',look=-21+35*flee,walk=step(flee,0,.3),chat=b and i==22)
            if i==22 and b:close(1.45,3.56,.57,-36,3.93)
            elif i==23 and b:shot0(x,2.94,z,5.47,19,3,13)
            else:pair(-.21,3.52,-.4,8.52,8)
    elif i in (6,7,8):
        home('rest');meal(i,False)
        if i==6:serving()
        actor('dad',0,0,0 if i==6 else 21*step(u,.34,.74),'cool laugh' if i==6 else 'smile wow panic' if i==7 else 'sad wow',seat=True,held='book' if i==6 else 'bill',raiseby=.9 if i==6 else 1.03,look=29 if i==8 else -11,chat=i!=7 and b,gesture=.87*r if i==6 else 0,down=17*(1-r) if i==7 else 0)
        actor('jax',-3.71,0,33,'happy wow',seat=True,look=19)
        actor('shop' if i==8 else 'mom',3.71,0,-41,'smile wow' if i!=8 else 'smile cool shut',seat=i!=8,look=-16,down=14 if i==8 else 0)
        if i==7 and not b:
            report('bill',q)
            shot0(0,4.45,4.86,2.06,0,1,5)
        elif i==8:
            if u<.68:shot0(1.65,3.93,.64,7.21,-13,7,16,.05,u)
            else:close(3.66,4.53,0,-32,3.12)
        elif b:close(.12,3.87,.58,7,4.09)
        else:shot0(0,3.51,1.45,11.58,-7,14,11)
    elif i==11:
        outlet('veg');counter(h=2.28)
        actor('jax',2.08,0,-28,'sad wow smile',held='0,25 HÓA',side=-1,look=-12)
        _,h=actor('sau',-2.13,0,21,'cool happy',gesture=.76+.21*r,look=19)
        for j in range(2):kit('pepper',T(-.54+j*.49,2.38,2.1)@Y(18*j)@S(3.88))
        fall=step(u,.74,.91)
        grip=at(h[1]@T(0,.28,.46))
        pos=mix(grip,V(.59,2.38,2.13),fall)+V(0,.61*sin(pi*fall),0)
        kit('pepper',T(*pos)@Y(-41+77*fall)@S(3.89))
        if not b:close(1.33,3.81,.94,-13,5.03)
        elif u<.72:pair()
        else:shot0(.01,2.76,2.17,3.66,7,39,3)
    elif i in (13,44):
        if i==13 and u>.55:
            lane()
            actor('dad',-2.31,0,48,'smile laugh',look=17,chat=True,gesture=.41)
            actor('tu',2.19,.04,-44,'happy laugh',look=-16,gesture=.54)
            ball(T(-3.85,1.12,.94),1.68,1.91,1.64,'363449')
            ball(T(-3.85,2.11,.94),.41,.43,.36,'343348')
            pair(0,3.42,0,10.04,-8)
        else:
            home('study')
            writer('jax',0,0,t,q,step(u,.67,.97))
            sheet(T(.23,2.62,1.7)@X(-90)@Z(7),'10 VĂN dad' if i==13 else '6 HÓA')
            if i==44:tea(T(-2.12,3.17,1.18))
            if (i==13 and b) or (i==44 and .52<u<.82):
                shot0(.31,2.71,1.74,2.7,-8,64,13,.045,u)
            else:shot0(.37,3.51,.68,5.81,18-32*q,16,0,.09,u)
    elif i==14:
        home('hair')
        actor('dad',-2.31,0,18+21*q,'smile wow panic',look=18,down=12*r)
        actor('tu',2.1,0,-29,'smile laugh',held='10 VĂN dad',side=-1,look=-19,tilt=5*sin(t*12)*r)
        actor('boss',.38,-2.73,18,'cool happy',look=11,gesture=.45*r)
        if u<.29:close(1.16,3.94,1.16,-8,4.29)
        elif u>.72:close(-2.29,4.48,0,29,3.07)
        else:pair(0,3.91,0,9.64)
    elif i==16:
        outlet('bread')
        if not b:
            z=-2+5*w
            actor('tu',0,z,-14+27*q,'cool shut',walk=1.21,gesture=.41)
            shot0(0,3.21,z,7.33,19,-4,-18)
        else:
            chair(0,-.77)
            bite=step(w,.04,.35)-step(w,.57,.89)
            m=T(0,2.46,0)@Y(-13)@X(6*bite)
            a=arm(m,-1,78,12);c=arm(m,1,71+33*bite,-16-28*bite)
            h=perform('tu',m,f,'yum' if w>.55 else 'laugh',9,5+8*bite,(a,c),7*bite,True)
            prop(T(*(palm(a)+V(0,.19,.45))),'bread')
            pos=mix(palm(c)+V(0,.32,.41),at(h@T(.36,-.37,.91)),bite)
            prop(T(*pos)@Z(5+24*bite)@S(1,.96-.21*step(w,.41,.54),1),'bread')
            shot0(0,3.81,.61,5.19,-8,6,10)
    elif i==17:
        outlet('veg')
        actor('sau',0,0,-22+38*q,'sad cool wink',held='phone',side=-1,look=-14,raiseby=.54+.55*r,gesture=r,chat=not b)
        if b:
            close(-.42,4.24,.29,-18,4.61)
            if w>.51:label(T(-.48,2.59,1.29)@Y(-17),2.41,.51,'VIDEO THỨ 8','af1b3d','fff2d3')
        else:pair(.14,3.84,0,6.76)
    elif i==19:
        outlet('tea')
        _,j=actor('jax',-2.23,0,15,'smile wink',look=27*r,gesture=.64+.38*r)
        _,k=actor('ben',2.21,0,-17,'wow happy laugh',look=-27,gesture=.24+.82*r)
        for m,s in [(j[1],1),(k[-1],-1)]:
            tea(m@T(-s*.11,.25,.41)@Z(-5*s*r))
        if b:pair(0,3.84,.52,9.18)
        else:close(-1.88,4.03,.51,14,5.53)
    elif i in (21,35,45,46,47):
        if i==45 and not b:
            home('study')
            actor('jax',0,0,8,'wow happy',held='6 HÓA',side=-1,gesture=r)
            close(-.4,3.92,.71,6,4.77)
            return
        home('dine');meal(i,b)
        if i in (21,35):
            if b:noodles()
            else:serving()
            actor('jax',0,0,0,'happy sad',seat=True,down=14+7*r,gesture=.22)
            actor('dad',3.47,0,-24,'happy shut',seat=True,down=13,held='2 TOÁN' if i==35 and b else '',raiseby=1.01)
            actor('mom',-3.46,0,24,'smile sad',seat=True,look=11,held='10 VĂN' if i==35 and not b else '',raiseby=1.05)
            if i==35:
                x=3.02 if b else -2.77
                shot0(x,3.48,1.47,5.76,-19 if b else 16,14,9)
            elif not b:shot0(0,3.14,1.8,11.44,-6,21,10)
            else:shot0(.12,2.99,2.23,5.73,8,31,-13)
        else:
            actor('mom',-3.55,0,29,'smile happy',seat=True,look=19)
            if i==45:
                actor('jax',0,0,8,'smile happy',seat=True,down=17)
                actor('dad',3.54,0,-23,'smile happy',seat=True,gesture=.64)
                shot0(0,3.19,2.16,9.08-4.76*ease(w),7,14+20*ease(w),1)
            else:
                enter=step(u,.01,.59) if i==46 else 1
                x=4.59-1.88*enter
                z=-3.36+3.89*enter
                actor('remy',x,z,-21,'smile laugh',held='10 VĂN bro',side=-1,raiseby=1.13,walk=1-enter,chat=i==46 and b,look=-23)
                pat=step(u,.04,.26)-step(u,.65,.94) if i==47 else 0
                m=T(0,2.49,0)@Y(24+13*pat)
                touch=V(x-.24,4.6+.081*sin(13*t),z)
                goal=mix(V(1.85,3.14,1.31),touch,pat)
                perform('jax',m,f,'laugh' if i==47 and sin(f*1.19)>.04 else 'smile',19+13*enter,4,(arm(m,-1,38),aim(m,1,goal)),4,True,(6,77))
                if i==46 and b:shot0(2.18,3.61,.51,4.82,2,7,-14)
                else:shot0(1.36,3.82,.64,7.64 if i==46 else 6.04,7,9,9,.06,u)
    elif i==26:
        bathroom()
        h,_=actor('jax',0,0,18-34*q,'happy laugh shut panic',gesture=.52,chat=u<.51)
        soap(h@T(0,.81,.04))
        for j in range(6):
            p=(u*1.3+j/6)%1
            ball(T(-1.61+.66*j,.84+5.51*p,.85+.42*cos(6*p)),.23,.23,.23,'d8f7ff')
        shot0(0,4.44,.13,4.2 if b else 5.36,-5,1,16)
    elif i==27:
        outlet('tea');counter()
        actor('jax',2.34,0,-31,'wow sad panic',held='essay',side=-1,down=14)
        actor('shop',-2.33,0,25,'laugh happy wink',chat=b,tilt=5*sin(13*t)*(1-r),look=17,gesture=.55*r)
        tea(T(1.91,3.07,2.45))
        if u>.8:close(2.26,4.38,.5,-9,3.49)
        elif b:close(-2.14,4.29,.37,19,4.24)
        else:pair()
    elif i==30:
        report('6 VĂN essay',q,True)
        shot0(0,4.58,4.83,2.22-.55*q,0,1,4,0,u)
    elif i==31:
        campus(False)
        actor('jax',-1.7,2.6-4.63*q,110+64*step(u,0,.45),'wow',walk=1.05*(1-step(u,.23,.65)),down=-22*q)
        shot(f,0,79,(-1.5,3,2.35,6.13,5,5),(-.18,8.85,-3,12.41,-6,-12))
    elif i==32:
        classroom()
        writer('mom',-2.5,0,t,q)
        # Pitch the torso about the seat, then let the cheek sink to the desktop.
        doze=step(u,.42,.83)
        m=T(2.53,1.52,0)@X(23+18*doze)@T(0,1,0)
        perform('boss',m,f,'shut',24,13+5*doze,(arm(m,-1,98,-1),arm(m,1,104,-9)),15+25*doze,True)
        if not b:shot0(-2.09,3.58,.83,5.28,13,17,-9)
        else:shot0(2.53,3.71-.58*doze,1.94,4.59,-26,16,8)
    elif i==33:
        home('class')
        actor('dad',2.11,0,-35-117*step(u,.3,.78),'panic sad shut',look=18,down=12,fold=True)
        actor('rosa',-2.21,0,31,'cool',look=24,gesture=.93*step(u,.13,.35))
        if b:shot0(1.15,3.94,.04,6.61,21,6,11)
        else:pair()
    elif i==34:
        if not b:
            report('0 TOÁN',q)
            label(T(.02,4.39,4.99),1.39,.44,'HẾT ĐIỂM','b72c45','ffffff')
            shot0(0,4.44,4.84,2.16,6,3,-8)
        else:
            home('class')
            actor('rosa',1.12,-2.24,-20,'smile',held='pen',gesture=.56)
            for j,(n,x,z) in enumerate([('mom',-2,3.55),('dad',2,3.55),('tu',-5.94,6.41),('boss',5.94,6.41),('sau',0,7.13)]):
                desk(x,z-1.9)
                block(x,1.35,z,2.4,.21,1.54,'2778ca')
                actor(n,x,z,180+(j-2)*5,'smile',seat=True,down=13,gesture=.6)
            shot0(0,4.63,2.9,13.4,0,15,4,.055)
    elif i in range(36,44):
        hallway()
        if i==36:
            actor('jax',0,0,-8,'wow sad shut',held='tea',side=-1,look=-14,raiseby=1.06-.32*r,down=14+11*r)
            if b:shot0(-.75,3.66,.93,3.92,4,8,8,.05)
            else:pair(0,3.71,.31,6.24)
        elif i==39:
            report('6 VĂN essay',q,True,extra=True)
            shot0(0,4.53,4.85,2.07,0,2,3,.064,u)
        elif i==40:
            flip=step(u,.02,.24)
            report('6 VĂN essay',.51,flip=flip)
            shot0(0,4.51,4.87,2.12,0,2,2,.065,u)
        else:
            if i==37:
                # Match the prop through the cut from Jax to his mother.
                m=T(-2.33,3.02,0)@Y(19)
                n=T(2.33,3.02,0)@Y(-19)
                left=arm(m,1,54+38*step(u,0,.26)-39*step(u,.47,.72),-6)
                right=arm(n,-1,20+69*step(u,.08,.27),8)
                perform('jax',m,f,'sad' if not b or sin(1.4*f)<.2 else 'wow',31,14-11*r,(arm(m,-1,9),left),-3)
                perform('mom',n,f,'smile' if u<.36 else 'wow',-26,17*step(u,.09,.51),(right,arm(n,1,12)),3)
                transfer(left,right,step(u,.26,.44),'left','6 VĂN essay',1)
            else:
                lean=step(u,.06,.41)-step(u,.54,.81) if i==43 else 0
                h,p=actor('jax',-2.33+.63*lean,0,43+13*lean,'sad wow' if i<=41 else 'sad smile' if i==42 else 'happy panic',
                          look=28,chat=b and i==41,gesture=lean,down=11*(1-r) if i==41 else 1,tilt=-3*lean)
                if i==42 and u>.49:
                    for s in (-1,1):
                        ball(h@Y(21*s)@T(0,-.087,.604),.108,.047,.043,'89d4ff')
                actor('mom',2.18,0,-39,'wow smile' if i==38 else 'smile happy',look=-26,held='2 TOÁN' if i==43 else 'essay' if i==38 else '',
                    side=-1,raiseby=.41+.64*r if i==43 else .83,chat=i in (38,42) and b,gesture=.35 if i==38 else .14,down=4)
            if i==37 and not b:pair(.06,3.87,0,8.78)
            elif i in (37,41):shot0(-2.27,4.43,.1,3.59,35,3,2,.042,u)
            elif i==38:shot0(2.02,4.32,.19,4.5,-33,6,5,.036,u)
            elif i==42:
                if u<.75:shot0(2.18,4.49,.04,3.4,-43,3,4,.055,u)
                else:shot0(-2.27,4.53,0,3.13,43,3,0,0)
            elif i==43:
                if .46<u<.76:shot0(1.35,3.71,1.34,3.25,-14,5,4)
                elif u>=.76:close(-2.18,4.46,0,41,3.07)
                else:pair()
    elif i==50:
        lane()
        turn=step(u,.11,.57)
        actor('remy',0,.54-2.33*q,172-165*turn,'happy wink laugh',held='10 VĂN bro',side=-1,raiseby=.45+.56*r,
              chat=b,gesture=.8*r,look=-31*(1-turn),walk=1-turn)
        shot0(-.21,3.17,.54-2.33*q,6.12-2.34*q,7,-6,-8,.01,u)
    elif i==51:
        outlet('tea');counter()
        for j,n in enumerate(('tu','sau','theo','rosa')):
            actor(n,-2.12-j*1.63,1.03+j*1.93,60+5*j,'cool happy',look=-17,down=12,tilt=sin(t*8+j)*2)
        actor('remy',-3.58,-2.05,39,'happy',gesture=.62)
        _,p=actor('shop',1.61,0,-24,'smile happy',gesture=.99,down=22)
        device=p[-1]@T(0,.26,.26)@X(-59-8*r)
        prop(device,'phone')
        sheet(T(.03,2.55,2.38)@X(-90)@Z(-6),'10 VĂN bro')
        if not b:shot0(-1.07,4.19,2.59,12.1,22,17,19,.09)
        else:shot0(.11,3.18,2.08,4.57,12,40,-16,.053)
    elif i==52:
        outlet('tea')
        glance=step(u,.57,.78)
        actor('jax',2.14,0,-39+24*glance,'wow sad panic',look=-21+31*glance,down=5*glance)
        actor('ben',-2.26,0,21+8*r,'smile laugh',held='10 VĂN bro',look=23,down=17*(1-r),chat=b,tilt=4*sin(13*t)*r)
        if u>.78:
            shot0(2.03,4.36,.31,3.14,-5,1,3,.073)
            duck(T(2.91,3.34+pop((u-.79)/.11)*.94,1.01)@Z(-13)@S(.65))
        elif b:pair(0,3.88,.22,9.05)
        else:close(-1.71,4.18,.51,18,4.65)
    else:raise ValueError(i)
