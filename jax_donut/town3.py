"""Street dressing and stage directions, used only for the Vietnamese V3."""
from feature_stage import *
import feature_stage as v2
import takes,score_sets
from bisect import bisect_right

def facade(m,j):
    idx=j%7
    wall=['f59579','59c2b4','ffe186','7c95c9','da8899','fbc496','90c7c0'][idx]
    trim=['a02f43','185660','1766a4','673a63','b63552','d14825','036d5d'][idx]
    frame=['fff3cd','fff8ed','f6efe1'][idx%3]
    height=[18,15,21,16,20,18,14][idx]
    def b(x,y,z,w,h,d,c):box(m@T(x,y,z),w,h,d,c,'',0,False)
    b(0,height*.5,-3.11,11.88,height,6.1,wall)
    b(0,height,.12,11.95,.45,.86,frame)
    b(0,height-.44,.23,11.92,.28,.94,trim)
    for level in range(3 if height>16 else 2):
        y=2.76+level*5.54
        for k in [-1,1]:
            x=k*(2.68 if idx%2 else 2.21)
            b(x,y,0,4.05,4.56,.3,frame)
            b(x,y,.18,3.74,4.24,.16,['275578','206477','344769'][idx%3])
            b(x,y,.28,.13,4.27,.12,frame)
            b(x,y+1.16,.28,3.71,.11,.12,frame)
            if level>0 and idx%3==1:b(k*5,y,.22,.78,4.5,.3,trim)
        if level:
            width=10.94-1.5*(idx%3)
            b(0,y-2.28,.86,width,.37,1.92,frame)
            for k in range(-6,7):b(width*k/12.3,y-1.39,1.69,.1,1.59,.13,'172944')
            b(0,y-.59,1.69,width,.15,.19,'172944')
            if idx%2==level-1:
                b(1.6,y-1.56,1.96,2.15,.64,.59,'ae4531')
                for k in range(4):draw('leaves',m@T(.86+k*.53,y-1.06,1.91)@S(.95,.86,.89),'4e9838')
    b(0,5.64,.43,10.85,1.49,.49,trim)
    label(m@T(0,5.64,.7),9.62,1.33,['TIỆM HOA','GẠO NGON','NHÀ SÁCH','MÌ GÕ','TẠP HÓA','BÁNH MÌ','CÀ PHÊ'][idx],trim,'fff4ce')
    for k in range(-5,6):
        box(m@T(k*.99,4.68,1.23)@X(13),1,.19,2.24,frame if k%2 else trim)
        b(k*.99,4.27,2.31,.995,.47,.13,frame if k%2 else trim)
    if idx%2==0:
        b(4.82,7.72,1.25,.18,.18,2.52,'19384a')
        for signside in [-1,1]:
            label(m@T(4.82,6.67,1.57)@Y(90*signside),1.84,1.89,['24H','01','A+','02','68','03','☕'][idx],trim,'fff0a9')
    if height>=18:
        for x in [-1.87,1.87]:b(x,height+1.22,-1,.17,2.73,.18,'244566')
        b(0,height+2.51,-1,4.3,.15,.19,'244566')
    else:b(0,height-1.7,.14,10.05,.97,.24,trim)

def street():
    sky()
    box(T(0,-.1,-9),105,.2,124,'627388','',-2,False)
    for k in range(12):block(0,.004,13-k*5.5,.22,.009,2.51,'fdf7df',False)
    for s in [-1,1]:
        box(T(s*10.2,.01,-12),6,.36,76,'d7855e','',-1,False)
        block(s*7.29,.14,-12,.29,.32,76,'fff1c9',False)
        for j in range(5):facade(T(s*12.55,0,7-12*j)@Y(-90*s),j*2+3*s)
        for j in range(3):
            tree(s*8.57,-.4-17*j+1.1*s,1.1+.15*sin(2*j+s))
            block(s*8.21,6.5,2-18*j,.2,13,.22,'23354c',False)
        for k in range(3):block(s*8.21,11.4+.42*k,-8,.08,.08,72,'19283b',False)
    for z in (-5,-19,-32):
        for k in (0,.51):box(T(0,11.78+k,z)@Z(5),24,.069,.093,'17212d','',0,False)
    for x in range(-12,13,4):tree(x,-48,1.18+sin(x)*.26)
    for x in (-12,0,12):facade(T(x,0,-53),x//12+2)
v2.lane=street

def intro(f):
    street()
    t=f/30; z=-1.8+t*2.7
    for j,(n,x,d) in enumerate([('tu',-3.58,-1.1),('sau',4.9,-4),('theo',-6.24,-4),('ben',1.24,-6.4),('mom',-2.3,-8.6)]):
        if f>=73:continue
        star(n,x,d+z,-x*4,'smile happy',t+.33*j,f/111,walk=.97,held='10 VĂN' if j in (0,3) else '',side=-1,raiseby=1.34,look=-x*3)
    if f<73:
        a=step(f,19,36)
        if f<27:
            star('jax',.97,z,-8,'smile wow',t,f/73,walk=.95,held='10 VĂN',side=-1,raiseby=.23+1.06*a)
        else:
            m=T(1.18,3.04,z)@Y(-15)
            a=arm(m,-1,109+9*sin(t*5),-16)
            perform('jax',m,f,'wow' if f<50 else 'smile',-19+24*step(f,52,66),-3,(a,arm(m,1,18+18*sin(t*3))),-4)
            sheet(T(*(palm(a)+V(.12,.43,.687)))@Y(-15)@Z(6*sin(t*6))@S(.94),'10 VĂN')
        if f<27:
            e=step(f,0,7)
            camera((-.49,3.36,z-.24),10.56-1.03*e-1.91*f/27,-8+10*e,2,-27*(1-e),lens=.87)
        else:shot(f,27,72,(.03,3.98,z+.83,5.52,-24,-12),(.15,4.35,z+.87,4.39,-14,-11),2,.8)
    else:
        # The exchange rate belongs to a real roadside fruit stall.
        counter('8e432b',2.01,2.1,9.7)
        for j in range(9):kit('orange',T(-3.5+.85*j,2.11,2.25)@S(3.7))
        star('sau',.04,.16,-10,'smile happy',t,.4,gesture=1.46)
        for s in [-1,1]:block(1.81*s,1.39,3.1,.19,2.85,.18,'673626')
        box(T(0,2.31,3.14),4.92,1.97,.13,'ffb935')
        label(T(0,2.31,3.22),4.76,1.83,'1 ĐIỂM =|10.000 đ','ffd267','b12532',161)
        shot(f,73,110,(0,2.96,2.72,6.97,8,2),(0,2.83,2.62,5.69,-4,-3))

def escort(f):
    t=(f-348)/30
    if f>=491:
        street();star('sau',0,0,6,'smile wow panic',t,(f-491)/25,look=-24,gesture=.7)
        shot(f,491,515,(0,4,0,4.61,-18,-5),(0,4.39,.22,2.71,10,0))
        return
    street();z=-6+2.85*t
    fan=step(f,381,407)
    h,p=star('rosa',0,z,8-15*fan,'smile cool wink',t,t/5,gesture=1.14,walk=.85,look=-13+18*fan)
    for j in range(5):
        sheet(p[-1]@T(.91,-.56,.72+j*.024)@Z((2-j)*20*fan)@T(0,.81,0)@S(.79),'10 VĂN')
    for s,n in [(-1,'theo'),(1,'ben')]:
        _,ps=star(n,s*(3.55+.47*step(f,433,458)),z-.5+.79*step(f,421,457),16*s,'cool',t+.18*s,.37,walk=1,gesture=.28,look=s*24*step(f,451,477))
        backpack(ps[-s]@T(0,-.62,.23)@S(.87))
    if f<381:shot(f,348,380,(0,3.72,z,5.21,-22,-12),(0,4.12,z,4.06,2,-9))
    elif f<433:shot(f,381,432,(0,3.49,z+.88,5.07,8,1),(-.36,3.54,z+.8,4.36,-7,1))
    else:shot(f,433,490,(0,3.15,z,12.83,-4,-5),(0,3.13,z,11.74,5,-4),lens=.81)

def dinner(f):
    t=(f-678)/30
    home('rest');meal(6,False)
    if f<792:serving()
    else:
        for s in (-1,1):
            for j in range(6):cyl(T(3.74*s,2.64+j*.133,2.27),1.52,.096,1.44,'fff7df')
    if f<792:
        for j,(x,n) in enumerate([(-3.57,'jax'),(0,'dad'),(3.57,'mom')]):
            star(n,x,0,-x*8,'smile laugh happy',t+j/4,t/4,seat=True,look=-x*5,gesture=1.23*step(f,693+20*j,710+20*j))
        if f<713:shot(f,678,712,(0,3.78,1.58,12.62,-17,12),(0,3.39,1,11.64,-3,5))
        elif f<748:shot(f,713,747,(0,3.87,.2,6.7,15,-7),(0,4.03,.39,4.48,-4,-9))
        else:shot(f,748,791,(-3.15,3.83,.58,5.94,24,5),(3,3.86,.46,6.19,-20,6))
        return
    if 999<=f<1039:
        block(2.11,3.24,-3.4,4.63,6.49,.58,'932527')
        block(2.11,3.14,-3.07,4.23,6.09,.24,'9bbcca')
        label(T(2.11,7.05,-3.05),3.1,1.1,'BẾP','a22c2e','ffd453')
        for j in range(14):cyl(T(2.3,1.51+.17*j,-2.3),2.1,.14,2.21,'fafafa')
        m=T(-1.75,3.02,-.27)@Y(21)
        perform('shop',m,f,'cool',-28,5,(arm(m,-1,12),arm(m,1,23+72*step(f,1000,1011),65)),3)
        shot(f,999,1038,(-.8,4.25,0,4.8,10,0),(.67,3.82,-1,7.69,-5,-3))
        return
    if f>=1039:
        for i,(n,x) in enumerate([('mom',-2.2),('jax',2.2)]):
            hide=step(f,1042+i*7,1056+i*7)
            star(n,x,0,0,'wow panic shut',t,(f-1039)/51,seat=True,down=23*hide,gesture=hide)
            m=T(x,2.5+1.45*hide,1.74)@X(13*(1-hide))
            for s in [-1,1]:
                panel=m@Y(-18*s)@T(.9*s,0,0)
                box(panel,1.8,2.26,.154,'8e1c2a')
                label(panel@T(0,.19,.086),1.65,.67,'THỰC ĐƠN','8e1c2a','ffda75')
        shot(f,1039,1089,(0,3.72,.73,8.81,7,4),(0,3.54,1.1,7.51,-8,1))
        return
    m=T(0,2.5,0)@Y(5+23*step(f,934,964))
    swipe=step(f,817,836)
    a=arm(m,-1,62+30*swipe-58*step(f,851,881),28)
    perform('dad',m,f,'smile' if f<867 else 'wow' if f<916 else 'sad' if f<948 else 'panic',
            -7+31*step(f,928,947),9+13*step(f,890,926)-18*step(f,939,957),(a,arm(m,1,32+47*step(f,955,974))),4,True)
    pos=palm(a)+V(.12,.12,.43)
    prop(T(*pos)@Z(-8-28*swipe),'book')
    star('shop',3.66,-.75,-39,'smile cool shut',t,(f-792)/207,look=-22,gesture=.52)
    # Payment terminal and paper pass in the same plane, with the father's reaction behind.
    led=f>=855
    term=T(.26+.88*step(f,900,925),3.12,2.43)@X(-9)@Y(-13+15*step(f,843,854))@S(.81)
    box(term,1.52,2.11,.41,'333c50')
    box(term@T(0,0,.208),1.42,2.01,.061,'c8cfdc')
    label(term@T(0,.39,.251),1.27,1.03,'1.800.000 đ|CÒN 4,5 ĐIỂM' if led else 'QUẸT|HỌC BẠ','e42328' if led else 'c6f7ce','fff5dc' if led else '183535',106 if led else 155)
    for k in range(12):box(term@T((k%3-1)*.39,-.28-k//3*.18,.26),.31,.126,.061,('3e576f' if k<9 else ['dd453b','fac61f','00a57b'][k-9]))
    if f<817:shot(f,792,816,(.63,3.5,2.26,3.18,18,13),(.21,3.36,2.47,2.14,-4,7))
    elif f<855:shot(f,817,854,(-.22,3.82,1.37,4.77,18,13),(-.25,3.68,1.55,3.93,11,11))
    elif f<948:
        if f<870:camera((.02,3.6,1.39),6.6-.14*(f-855),6,3,4*sin((f-855)*.78),lens=.67)
        else:shot(f,870,947,(.09,3.72,1.57,3.82,-3,2),(.0,3.94,1.47,3.35,12,13))
    else:shot(f,948,998,(.81,4.11,.28,4.84,-23,5),(1.76,4.22,.1,6.86,-7,4))

def wash3(f):
    j=round((f-1090)*221/190)
    takes.wash(j)
    if f<1143:shot(f,1090,1142,(-2.28,3.8,1.24,6.36,-9,6),(-1.85,4.14,1.19,6.09,2,7))
    elif f<1188:shot(f,1143,1187,(3.04,4.03,.6,4.69,8,7),(2.87,4.29,.47,3.63,-5,4))
    elif f<1222:shot(f,1188,1221,(0,4.32,1.67,11.8,2,4),(0,4.11,1.44,10.5,-2,1))
    else:shot(f,1222,1280,(.11,4.13,.76,9.34,17,12),(.1,4.23,.75,8.72,21,9))

def scene(f):
    if f<111:intro(f)
    elif f<348:takes.pho(round((f-111)*257/236))
    elif f<516:escort(f)
    elif f<678:
        v2.story(5,(f-516)/30,(f-516)/162,.6)
        if 621<=f<653:
            star('jax',-3.55,-.51,21,'wow panic',(f-621)/30,(f-621)/32,seat=True,look=26)
            camera((-3.52,3.94,-.34),4.25,26,6,lens=.66)
        elif f>=653:camera((-.15,4.24,.24),4.24,24-8*step(f,653,677),-3,lens=.69)
    elif f<1090:dinner(f)
    elif f<1281:wash3(f)
    else:rest(f)

import locks3 as timeline

def salon(f,t,u):
    home('hair')
    for s in [-1,1]:
        chair(2.29*s,-.77)
        block(2.29*s,1.7,-1.26,2.95,2.71,.39,'9b2548')
        block(2.29*s,1.29,.03,2.98,.28,2.32,'a42b4d')
        block(4.23*s,2.58,-3.85,4.57,.31,1.1,'9b453b')
        for j in range(4):cyl(T(4.2*s+j*.42,3.1,-3.69),.33,.77,.32,['219dab','f383a4','ffdb85','ffffff'][j])
    q=step(u,.28,.71)
    star('dad',-2.24,0,6+22*q,'smile wow panic',t,u,seat=True,look=39*step(u,.13,.39),down=13*q,gesture=.41*q)
    box(T(-2.23,2.56,.73)@Y(11+24*q)@X(14),2.13,1.97,.082,'e4f2f5')
    star('tu',2.1,0,-15-19*q,'smile laugh',t,u,held='10 VĂN dad',side=-1,look=-13,seat=True,tilt=6*sin(t*12)*q)
    _,hand=star('boss',-1.1,-2.17,-20,'cool happy',t,u,gesture=1.1,look=29*q)
    for side in [-1,1]:box(hand[-1]@T(.05,.31,.36)@Z(side*(13+10*sin(t*19))),.1,.89,.13,'a3c0c7')
    if u<.33:shot(f,1666,1710,(.91,3.81,1,4.29,-8,8),(.9,3.74,1,3.51,6,3))
    elif u<.72:shot(f,1710,1763,(.15,3.41,0,10.22,-18,4),(0,3.64,.41,9.5,6,9))
    else:shot(f,1763,1800,(-2.29,4.14,0,3.82,26,1),(-2.29,4.14,0,3.19,44,0),-3)

def loaf(f):
    # Punchline: a jacket button escapes after the second sandwich.
    outlet('bread')
    t=(f-1914)/30; u=(f-1914)/132
    m=T(0,3.02,0)@X(-6*step(f,1994,2008))
    rise=step(f,1983,1998)
    a=arm(m,-1,78+37*rise,39*rise)
    b=arm(m,1,35+76*step(f,1973,1992),-24)
    perform('tu',m,f,'yum' if f<2001 else 'wow' if f<2010 else 'panic',16-27*rise,9-39*step(f,2001,2014),(a,b),-4)
    for hand in [a,b]:prop(T(*(palm(hand)+V(0,.23,.42)))@S(.82),'bread')
    p=step(f,1999,2023)
    y=2.72+p*6.34-1.8*step(f,2033,2046)
    n=T(.17+.35*p,y,.56+p*1.6)@X(90+p*337)@Z(30*p)
    cyl(n,.29+.59*p,.14,.29+.59*p,'ff4c64')
    for j in [-1,1]:cyl(n@T(j*(.068+.082*p),.081,0),.056+.1*p,.03,.056+.1*p,'843a28')
    for j in range(9):
        h=j*2*pi/9
        if 0<p<1:ball(T(.17+1.52*cos(h)*p,y+1.32*sin(h)*p,1+1.66*p),.15,.12,.12,'ffda47' if j%2 else 'fffbdb')
    if f<1998:shot(f,1973,1998,(.44,3.94,.52,4.72,22,1),(0,3.11,.6,3.4,-4,-8))
    else:camera((0,3.12+3.52*p,1),4.37+1.85*p,-7,-7-19*p,5*p,lens=.85)

def hide(f,t,u):
    street()
    q=step(u,.08,.37)
    star('jax',-1.87,-1.28+3.12*u,17,'smile cool wink',t,u,walk=.81,held='pen',raiseby=.31+.79*q,look=13+17*q)
    for j,(n,x,z) in enumerate([('sau',1.86,-1.85),('tu',-4.85,-3.88)]):
        s=1-2*j
        dart=step(u,.21+.13*j,.63+.12*j)
        # Two people duck behind opposite kiosks, with a delayed second reaction.
        star(n,x+s*(4.96-abs(x)+.39)*dart,z-1.93*dart,s*(143*step(dart,0,.42)-26),'smile wow panic',t,u,walk=sin(pi*dart)*1.13,look=-s*18,gesture=.63)
        block(s*5.81,2.79,z-.21,3.99,5.6,.53,'945332')
        for k in range(6):block(s*(4.11+k*.67),2.83,z+.12,.61,5.32,.15,'c37642' if k%2 else 'd49647')
        label(T(5.84*s,4.72,z+.24),3.71,.95,'ĐÓNG CỬA' if dart>.77 else 'MỞ CỬA','b21d33' if dart>.77 else '12765a','fff5d5')
    if f<2273:shot(f,2179,2272,(-.15,3.29,0,12,-16,5),(.31,3.45,0,10.57,7,-2))
    else:camera((-1.84,4.19,1.48),4.67,17,-3,lens=.73)

def cups(f,t,u):
    outlet('tea')
    toss=step(f,2414,2433)
    take=step(f,2432,2452)
    m=T(-2.28,3.02,0)@Y(8+16*toss)
    n=T(2.25,3.02,-3.31*(1-step(f,2376,2421)))@Y(-31)
    a=arm(m,-1,86+14*sin(t*4),5)
    b=arm(m,1,93-13*toss,-8)
    c=arm(n,-1,18+63*step(f,2398,2436)+22*take,9)
    perform('jax',m,f,'smile' if f<2416 else 'wink',32*toss,3,(a,b))
    if f>=2376:
        play('ben',n,'wow' if f<2411 else 'happy',leg=27*sin(t*11)*(1-step(f,2405,2421)),turn=-21,arm_pose={0:c,1:arm(n,1,13)},sit=False)
    tea(T(*(palm(a)+V(.02,.19,.48))))
    tea(T(*mix(palm(b)+V(.31,.19,.38),palm(c)+V(-.31,.18,.4),toss)))
    if f<2413:shot(f,2350,2412,(-2.1,3.6,.1,6.39,19,9),(-2.26,3.91,.27,5.71,-5,2))
    elif f<2448:shot(f,2413,2447,(.1,3.7,1,4.27,-15,19),(0,3.74,1,3.63,8,14))
    else:shot(f,2448,2502,(0,3.59,0,9.76,-3,5),(0,3.39,.5,9.59,11,-1))

def bedroom(f):
    home('living')
    m=T(-.1,2.59,-1.87)@Z(83)@X(6)
    play('jax',m,'shut',sit=False,arm_pose={0:arm(m,-1,52,52),1:arm(m,1,49,-42)})
    duck(T(-.96,2.88,-.81)@Z(-15)@S(1.25))
    for j in [-1,1]:ball(T(1.77,2.29,-1.61+j*.29),1.66,.76,1.51,'9ce0df')
    shot(f,3051,3111,(-.08,2.86,-1.17,6.21,13,26),(-1.32,2.81,-1.05,3.25,-14,14),-5)

def rest(f):
    j,u=timeline.segment(f); i=j+1
    t=(f-timeline.START[j])/30
    def old(v=.51):v2.story(i,t,u,v)
    if i==11:old(.56)
    elif i==12:old()
    elif i==13:
        old(.21)
        if 1511<=f<1555:
            camera((.28,2.65,1.71),1.82,-9,72,-4,lens=.65)
        if f>=1585:
            star('mom',-5.88,-1,36,'wow sad panic',t,u,gesture=.9,look=26)
            shot(f,1585,1665,(-.72,3.56,0,11.1,5,5),(-5.64,4.12,-1,4.59,11,1))
    elif i==14:salon(f,t,u)
    elif i==15:old(.5)
    elif i==16:
        if f<1973:
            outlet('bread')
            z=-2.43+4.76*step(f,1914,1972)
            star('tu',0,z,14-29*step(f,1914,1972),'cool shut',t,u,walk=1.18,gesture=.28)
            shot(f,1914,1972,(.11,3.21,z,7.72,19,-4),(0,3.75,z,5.99,-6,-7))
        else:loaf(f)
    elif i==17:old(.46)
    elif i==18:
        if f<2304:hide(f,t,u)
        else:v2.story(13,t,.39+.14*(f-2304)/46,.23)
    elif i==19:
        if f<2480:cups(f,t,u)
        else:
            street()
            for n,x in [('tu',-2.42),('sau',2.42)]:star(n,x,0,-9*x,'smile laugh',t,u,gesture=.87,tilt=6*sin(t*12+x))
            shot(f,2480,2555,(.16,3.39,0,9.62,12,4),(0,4.03,0,8.66,-8,-6))
    elif i==20:old(.59)
    elif i==21:
        old(.55)
        camera((0,3.26,1.32),11.49,8,19,lens=.71)
    elif i in [22,23]:
        old(.52)

    elif i in [24,25]:
        if f<2947:takes.boba(round((f-2857)*111/90))
        elif f<2985:takes.boba(round(201+(f-2947)*53/38))
        elif f<3051:
            takes.boba(round(122+(f-2985)*78/66))
            if 3000<=f<3027:shot(f,3000,3026,(2.35,4.12,.79,2.69,13,1),(2.44,4.21,.82,1.78,5,1))
        else:bedroom(f)
    elif i==26:old(.61)
    elif i==27:
        if f<3242:old(.33)
        else:
            street()
            for k,n in enumerate(['tu','sau','theo','ben']):
                star(n,-5.8+3.84*k,-1.27+sin(k),35-22*k,'happy laugh',t,u,gesture=.84,tilt=8*sin(t*10+k))
            shot(f,3242,3275,(-5.68,4.13,-1,4.52,-11,-5),(5.73,4.12,-1,4.57,12,1))
    elif i==28:old(.72)
    elif i==29:
        old(.44)
        camera((-.57,4.01,.48),5.28,8+11*u,8,lens=.66)
    elif i==30:old()
    else:finish(f,i,t,u,old)

def doorway():
    room(True)
    ground('f7d49d')
    for s in [-1,1]:
        block(6.68*s,4.73,-2.43,7.51,9.49,.52,'e1ae71')
        block(3*s,3.85,-2.06,.38,7.71,.54,'69321a')
        block(6.7*s,1.65,-2.05,7.14,3.25,.21,'994932')
    block(0,8.48,-2.49,6.25,1.91,.63,'dcc9a1')
    block(0,7.62,-2.04,6.4,.4,.47,'653626')
    block(0,.11,-2.11,6.3,.19,.76,'673825')
    door=T(-2.86,3.86,-1.91)@Y(-82)@T(2.68,0,0)
    box(door,5.42,7.32,.21,'a65735','wood',2)
    ball(door@T(2.06,0,.24),.33,.33,.33,'f7b635')
    kit('pottedPlant',T(4.22,.03,-.7)@S(10))
    block(0,4.51,-5.31,5.52,3.82,.14,'6ea9cc')
    for x in (-2.55,0,2.55):block(x,4.57,-5.14,.18,4,.21,'ffffe2')

def runway(f):
    doorway()
    if f<5052:
        u=step(f,4884,4947)
        _,p=star('remy',-.49+1.22*u,-3.67+6.71*u,-2-16*u,'happy laugh wow',(f-4884)/30,u,walk=1.3*(1-step(f,4931,4948)),held='10 VĂN bro',side=-1,raiseby=1.1+.55*u,gesture=1.24*u)
        duck(p[1]@T(0,.23,.46)@Y(-23))
        shot(f,4884,4948,(0,2.68,-.83,6.97,7,0),(.15,3.58,2.52,4.52,-5,-13))
    else:
        u=clamp((f-5052)/28)
        x=1.13*u
        z=-3.28+11.53*u
        if f<5079:
            _,hands=star('remy',x,z,20,'happy laugh',(f-5052)/30,u,walk=1.39,held='10 VĂN bro',raiseby=1.46,gesture=.49)
        # Dropped toy settles on the threshold, rocks back upright and watches him go.
        if f<=5063:m=hands[-1]@T(0,.16,.44)
        else:
            v=clamp((f-5063)/13)
            h=.42+1.98*(1-v*v)+.47*abs(sin((f-5076)*.31))*max(0,1-(f-5076)/18)*(f>5076)
            m=T(-.86+.97*v,h,1.59+1.15*v)
        duck(m@Y(47*step(f,5078,5091))@Z(-76*(step(f,5064,5076)-pop((f-5077)/19)))@S(1.04))
        if f<5078:camera((0,2.63,.72),7.23,-9,-3,lens=.84)
        else:shot(f,5078,5105,(.12,1.91,2.66,5.3,-3,4),(.13,1.04,2.66,2.88,9,3))

def class3():
    home('class')
    for x in (-3.43,3.43):
        desk(x,-1.25)
        star('tu' if x<0 else 'sau',x,-3.31,11,'smile',.75,.23,seat=True,down=14,held='pen')
    desk(0,2.48)
v2.hallway=class3

def finish(f,i,t,u,old):
    if i==31:
        if f<3592:
            sky(True);ground('60658a')
            for s in (-1,1):
                for k in range(4):facade(T(s*10.5,0,-k*12)@Y(-s*90),2*k+s)
            star('jax',0,-2.51+6*u,17,'sad panic',t,u,walk=1.29,held='essay',side=-1,gesture=.87,raiseby=.62)
            camera((0,3.21,-1.69+6*u),6.63,13,-4,lens=.82)
        else:
            v2.story(i,t,(f-3592)/47,.54)
            # Follow his gaze from the gate up to the one lit classroom.
            shot(f,3592,3638,(-1.1,4.9,0,8.62,1,2),(-.79,8.63,-3,13.5,-4,-9))
    elif i==32:old(.45)
    elif i==33:
        home('class')
        block(4.72,4.64,-1.12,.4,9.25,8.3,'ebdfae')
        label(T(2.77,4.53,-4.45),4.47,2.18,'NỘI QUY|GIỮ TRẬT TỰ','fff4c9','204c73',103)
        p=step(f,3721,3749)
        star('dad',2.2,-2.37,155-81*p,'sad panic',t,u,look=-43*p,fold=True)
        star('rosa',-2.48,-1.34,48,'cool',t,u,gesture=.91,look=22)
        shot(f,3711,3750,(1.83,3.49,-1.6,6.84,-17,13),(2.19,4.25,-2.11,4.73,-4,3))
    elif i==34:
        if f<3830:
            box(T(0,3.77,2.2),9,9,.22,'cd9b65','wood',2)
            for s in [-1,1]:
                page=T(.98*s,3.94,2.5)@Y(-s*7)
                box(page,1.95,2.71,.06,'ffedbe')
                label(page@T(0,1.04,.04),1.77,.33,'HỌC BẠ','ffedbe','214760')
                for k in range(4):
                    label(page@T(-.51,.54-k*.48,.04),.64,.32,['TOÁN','VĂN','HÓA','SINH'][k],'ffedbe','173389')
                    if s<0 or k<3 or f>=3803:
                        label(page@T(.32,.54-k*.48,.06)@Z(8-k*5),.98,.31,'ĐÃ XÀI','b92735','fff3d8')
            shot(f,3751,3829,(0,4.11,2.52,4.82,-5,7),(.88,3.52,2.61,2.49,1,1))
        elif f<3893:old(.28)
        else:
            home('class')
            n='mom' if f<3927 else 'dad'
            star(n,0,0,8,'happy' if n=='mom' else 'sad',t,u,held='10 VĂN' if n=='mom' else '2 TOÁN',side=-1,raiseby=1.02)
            camera((-.61,4.1,.65),4.95,12,3,lens=.61)
    elif i==35:old(.5)
    elif i==36:
        campus(False)
        star('jax',0,0,-11,'wow sad shut',t,u,held='tea',side=-1,raiseby=1.17-.83*step(u,.49,.82),down=9+16*step(u,.27,.68),look=-18)
        shot(f,4003,4071,(-.39,3.84,.6,6.01,-11,-2),(-.47,4.19,.5,3.75,14,0))
    elif i in [37,38,39]:old(.51)
    elif i==40:
        if f<4403:old(.49)
        else:
            home('class')
            star('rosa',0,0,-12,'cool wow',t,u,held='6 VĂN essay',side=-1,gesture=.68)
            shot(f,4403,4450,(-.59,3.89,.44,5.91,8,7),(-.47,4.33,.51,4.31,-7,4))
    elif i==41:old(.29)
    elif i==42:
        if f<4574:old(.35)
        else:
            class3()
            h,_=star('jax',-.61,0,22,'cry smile',t,(f-4574)/25,look=12,down=6,tilt=2)
            for s in (-1,1):
                for k in range(3):ball(h@Y(s*22)@T(0,-.08-k*.097-.09*sin(t*7)**2,.593),.108,.162,.085,'6cc5fe')
            shot(f,4574,4598,(-.61,4.46,.28,3.48,21,3),(-.61,4.45,.27,2.45,28,1))
    elif i==43:old(.52)
    elif i==44:
        if f<4748:
            home('study')
            writer('jax',0,0,t,u)
            sheet(T(.23,2.62,1.7)@X(-90)@Z(7),'6 HÓA')
            tea(T(-2.12-.95*step(f,4669,4701),3.17,1.18))
            shot(f,4666,4747,(0,3.69,.61,6.61,12,16),(.12,2.79,1.7,2.73,-8,57))
        else:
            home('study')
            head,_=star('jax',0,0,9,'cool shut happy',t,u,seat=True,held='pen',look=-13,down=14,gesture=.46)
            box(head@T(0,.39,.65),1.64,.39,.16,'bc1e32')
            label(head@T(0,.39,.74),1.58,.32,'QUYẾT TÂM','bc1e32','fffeec')
            for k,title in enumerate(['BÀI TẬP HÓA','HÓA CƠ BẢN','HÓA LỚP 9']):
                b=T(-1.68,2.77+k*.389,2.58)@Y(k*5)
                box(b,2.46,.38,1.56,['125475','e45c28','299b67'][k])
                label(b@T(0,0,.79),2.28,.28,title,'fff6dd','14304c')
            shot(f,4748,4803,(-.23,3.84,1.31,5.74,-9,6),(-.94,3.55,1.41,5.86,5,4))
    elif i==45:old(.36)
    elif i==46:
        if f<4947:runway(f)
        else:old(.49)
    elif i==47:
        old(.52)
        if u<.57:camera((1.83,3.84,.83),4.67,-4,5,lens=.67)
    elif i==48:runway(f)
    elif i==49:
        if f<5124:
            home('dine');meal(45,False)
            star('jax',0,0,0,'happy wow panic',t,u,seat=True,gesture=.76,look=24)
            shot(f,5106,5123,(0,3.98,.69,4.49,-6,4),(0,4.01,.38,2.87,4,0))
        else:
            doorway()
            star('jax',0,-2+5*u,9,'wow panic',t,u,walk=1.06,gesture=1.39)
            camera((0,3.58,1.61),6.71,-11,-7,lens=.72)
    elif i==50:
        if f<5169:v2.story(i,t,(f-5145)/24,.53)
        elif f<5199:
            doorway()
            star('jax',0,.22,1,'wow panic',t,u,look=16,gesture=1.33)
            shot(f,5169,5198,(0,4.57,.13,2.61,8,-4),(0,3.84,.24,5.77,-5,-10),-6)
        else:
            street()
            star('jax',0,3*u,-9,'sad panic',t,u,walk=1.39,gesture=.71,tilt=7*sin(t*13))
            camera((0,3.26,3*u),5.87,-7,-9,lens=.87)
    elif i==51:old(.54)
    else:
        outlet('tea');counter()
        for x,n in [(-4.66,'sau'),(-.04,'tu'),(4.37,'theo')]:
            star(n,x,0,-x*9,'happy laugh',t+x,u,gesture=.88,tilt=8*sin(t*11+x))
        star('ben',-2.51,3.82,17,'smile laugh',t,u,held='10 VĂN bro',look=27,down=18*(1-step(u,.13,.37)),tilt=5*sin(11*t))
        star('jax',1.17,5.1,-53+57*step(u,.27,.79),'wow panic cry',t,u,look=-18+34*step(u,.18,.6),gesture=1.18*step(u,.55,.88))
        duck(T(1.05,3.82,1.56)@Z(15*sin(9*t)))
        if f<5316:camera((-2.17,4.15,4.33),4.97,19,7,lens=.65)
        else:shot(f,5316,5369,(-.65,3.93,4.55,7.12,-13,1),(.21,3.43,3.56,11.16,8,11))
