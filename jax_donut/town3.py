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
        star(n,x,d+z,-x*4,'smile happy',t+.33*j,f/111,walk=.97,held='10 VĂN' if j in (0,3) else '',side=-1,raiseby=1.34,look=-x*3)
    if f<73:
        a=step(f,19,36)
        star('jax',.97,z,-8-13*a,'smile wow cool wink',t,f/73,walk=.94*(1-a),held='10 VĂN',side=-1,raiseby=.23+1.06*a,look=-14+33*step(f,54,69),gesture=.44*a)
        if f<27:
            e=step(f,0,7)
            camera((-.49,3.36,z-.24),10.56-1.03*e-1.91*f/27,-8+10*e,2,-27*(1-e),lens=.87)
        else:shot(f,27,72,(.27,3.99,z+.83,5.51,-33,-12),(.34,4.32,z+.87,4.17,-16,-11),2,.8)
    else:
        # The exchange rate belongs to a real roadside fruit stall.
        counter('8e432b',2.01,2.1,9.7)
        for j in range(9):kit('orange',T(-3.5+.85*j,2.11,2.25)@S(3.7))
        star('sau',.04,.16,-10,'smile happy',t,.4,gesture=1.22)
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
    h,p=star('rosa',0,z,8-15*fan,'smile cool wink',t,t/5,gesture=1.07,walk=.85,look=-13+18*fan)
    for j in range(5):
        sheet(p[-1]@T(1.1,-.31,.72+j*.024)@Z((2-j)*20*fan)@T(0,.81,0)@S(.79),'10 VĂN')
    for s,n in [(-1,'theo'),(1,'ben')]:
        _,ps=star(n,s*(3.55+.47*step(f,433,458)),z-.5+.79*step(f,421,457),16*s,'cool',t+.18*s,.37,walk=1,gesture=.28,look=s*24*step(f,451,477))
        backpack(ps[-s]@T(0,-.62,.23)@S(.87))
    if f<381:shot(f,348,380,(0,3.72,z,5.21,-22,-12),(0,4.12,z,4.06,2,-9))
    elif f<433:shot(f,381,432,(0,4.18,z+.88,5.07,8,1),(-.36,4.26,z+.8,4.36,-7,1))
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
    term=T(.18,3.38,2.43)@X(-9)@Y(-13+15*step(f,843,854))
    box(term,1.52,2.11,.41,'333c50')
    box(term@T(0,0,.208),1.42,2.01,.061,'c8cfdc')
    label(term@T(0,.39,.251),1.27,1.03,'1.800.000 đ|CÒN 4,5 ĐIỂM' if led else 'QUẸT|HỌC BẠ','e42328' if led else 'c6f7ce','fff5dc' if led else '183535',106 if led else 155)
    for k in range(12):box(term@T((k%3-1)*.39,-.28-k//3*.18,.26),.31,.126,.061,('3e576f' if k<9 else ['dd453b','fac61f','00a57b'][k-9]))
    if f<817:shot(f,792,816,(.63,3.5,2.26,3.18,18,13),(.21,3.36,2.47,2.14,-4,7))
    elif f<855:shot(f,817,854,(-.22,3.82,1.37,4.77,-24,13),(-.25,3.68,1.55,3.93,-4,11))
    elif f<948:
        if f<870:camera((.02,3.6,1.39),6.6-.14*(f-855),6,3,4*sin((f-855)*.78),lens=.67)
        else:shot(f,870,947,(.09,3.72,1.57,3.82,-3,2),(.08,3.84,1.47,3.05,9,3))
    else:shot(f,948,998,(.81,4.11,.28,4.84,-23,5),(1.76,4.22,.1,6.86,-7,4))

def wash3(f):
    j=round((f-1090)*221/190)
    takes.wash(j)
    if f<1143:shot(f,1090,1142,(-1.94,3.8,1.24,7.61,-9,6),(-1.85,4.14,1.19,6.09,2,7))
    elif f<1188:shot(f,1143,1187,(3.04,4.03,.6,4.69,8,7),(2.87,4.29,.47,3.63,-5,4))
    elif f<1222:shot(f,1188,1221,(0,4.32,1.67,11.8,2,4),(0,4.11,1.44,10.5,-2,1))
    else:shot(f,1222,1280,(.51,4.13,.76,9.34,32,9),(1.69,4.23,.75,7.4,37,5))

def scene(f):
    if f<111:intro(f)
    elif f<348:takes.pho(round((f-111)*257/236))
    elif f<516:escort(f)
    elif f<678:
        v2.story(5,(f-516)/30,(f-516)/162,.6)
        if 621<=f<653:
            star('jax',-3.75,-1.96,21,'wow panic',(f-621)/30,(f-621)/32,seat=True,look=26)
            camera((-3.58,3.94,-1.73),4.25,26,6,lens=.66)
        elif f>=653:camera((0,4.17,.2),3.7,-13,-10,lens=.72)
    elif f<1090:dinner(f)
    elif f<1281:wash3(f)
    else:rest(f)
