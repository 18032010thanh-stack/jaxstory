"""Three short acting studies in JAX world units. All timing is in frames."""
from score_action import *

def V(x,y,z):return np.array((x,y,z),dtype='f')
def at(m):return m[:3,3]
def step(f,a,b):return ease((f-a)/(b-a))
def mix(a,b,p):return a+(b-a)*p
def basis(v):
    y=unit(v)
    ref=V(0,0,1) if abs(y[2])<.95 else V(1,0,0)
    x=unit(np.cross(y,ref))
    m=I.copy()
    m[:3,:3]=np.column_stack([x,y,np.cross(x,y)])
    return m
def rod(a,b,r,color):
    cyl(T(*((a+b)*.5))@basis(b-a),r,float(np.linalg.norm(a-b)),r,color)
def shot(f,begin,end,first,last,roll=0,lens=.68):
    p=step(f,begin,end)
    x,y,z,w,az,el=[mix(a,b,p) for a,b in zip(first,last)]
    camera((x,y,z),w,az,el,roll,lens=lens)

def pivot(m,s):return at(m@T(s*1.5,.58,0))
def arm(m,s,ang,swivel=0):
    return m@T(s*1.5,.58,0)@Y(swivel)@X(-ang)@T(0,-.58,0)
def aim(m,s,point):
    v=m[:3,:3].T@(point-pivot(m,s))
    return arm(m,s,math.degrees(math.acos(np.clip(-unit(v)[1],-1,1))),math.degrees(math.atan2(v[0],v[2])))
def palm(q):return at(q@T(0,-.78,0))
def perform(name,m,f,face,turn,nod,arms,roll=0,sit=False,blinks=()):
    if any(j<=f<j+3 for j in blinks):face='shut'
    for side,q in enumerate(arms):
        assert abs(np.linalg.norm(palm(q)-pivot(m,2*side-1))-1.36)<.0001
    opts=dict(turn=turn,nod=nod,roll=roll,sit=sit,arm_pose=dict(enumerate(arms)))
    return (stage.actor if name in guest_cast else play)(name,m,face,**opts)

def transfer(left,right,progress,first='right',score='3 TOÁN',stain=0):
    # Both corners are constrained to the two hands during the handover.
    l=palm(left)+V(.39,.03,.35)
    r=palm(right)+V(-.39,.03,.35)
    u=progress if first=='right' else 1-progress
    if .16<progress<.84:
        # The two palms must fit against the sides of one sheet during transfer.
        assert np.linalg.norm(palm(left)-palm(right))<2
    c=mix(r+V(-.48,.36,0),l+V(.48,.36,0),u)
    m=T(*c)@Y(-13+26*u)@Z(-6+12*u)
    sheet(m@S(.77),score,stain)
    return c

def vendor(m,h):
    box(m@T(0,-.21,.529),1.91,1.6,.09,'d6382c')
    for s in [-1,1]:box(m@T(s*.59,.72,.53),.19,.56,.08,'d6382c')
    label(m@T(0,-.04,.58),1.49,.58,'CÔ BA','d6382c','fff3cb')
guest_cast['pho']=('fff0ce','542b3e','rosa',vendor)

def topping(index,p):
    a=T(*p)
    if index==0:
        for j in range(3):
            q=a@T(0,.064*j,0)@Y(24*j)
            ball(q,.84,.105,.47,'9e452b')
            ball(q@T(.01,.021,0),.72,.087,.395,'d77e53')
    elif index==1:
        for s in (-1,1):ball(a@T(.14*s,.069,.04*s),.36,.33,.36,'b16a43')
    elif index==2:
        ball(a,.74,.19,.64,'fffce2');ball(a@T(0,.112,0),.39,.2,.37,'ffae00')
    else:
        for j in range(6):
            box(a@Y(j*39)@T(.13,.045*j,0),.35,.09,.13,'47b324' if j%2 else '226625')

def chop(f,m,dest,pinch):
    # Two-link shoulder / chopstick triangle, real 1.36 arm and fixed length sticks.
    a=pivot(m,1)
    axis=unit(dest-a)
    dist=np.linalg.norm(dest-a)
    L=2.52
    assert abs(1.36-L)<dist<1.36+L,(f,dist)
    dist1=(dist**2+1.36**2-L**2)/(2*dist)
    normal=unit(V(0,1,.19)-axis*np.dot(V(0,1,.19),axis))
    grip=a+axis*dist1+normal*sqrt(max(0,1.36**2-dist1**2))
    hand=aim(m,1,grip)
    assert np.linalg.norm(palm(hand)-grip)<.001
    n=unit(dest-grip)
    side=unit(np.cross(n,V(0,1,0)))
    for s in (-1,1):
        tip=dest+side*s*(.24-.148*pinch)
        tail=grip-n*.75+side*.096*s
        rod(tip,tail,.071,'8e4624')
        rod(tail,tail+.31*n,.083,'cb2126')
        rod(tail+.31*n,tail+.374*n,.087,'ffcc48')
    return hand

def pho(f,plate=False):
    outlet('pho')
    # Outdoor plastic tables, red stools and a porcelain bowl.
    for x in (-.22,6.85,-7.04):
        block(x,2.21,2.61,5.94,.23,2.93,'1668e8')
        block(x,2.04,2.61,5.78,.22,2.71,'174cba')
        for s in [-1,1]:
            for z in [1.54,3.67]:block(x+2.69*s,1,z,.24,2.06,.28,'1958d1')
    for x in (2.18,6.85,-7):
        block(x,1.32,0,2.19,.23,1.88,'ea3932')
        for s in (-1,1):
            for z in [-.75,.75]:block(x+s*.89,.66,z,.21,1.31,.21,'ce2825')
    for x,c in [(-2.86,'e53a32'),(-2.38,'fcc338')]:
        cyl(T(x,2.84,3.47),.4,1.02,.4,c)
        cyl(T(x,3.46,3.47),.16,.26,.16,'fff5dd')
    bowl=V(.79,2.33,2.59)
    kit('bowl',T(*bowl)@S(4.48))
    cyl(T(.79,3.14,2.59),2.07,.053,2.07,'df8b39')
    for j in range(24):
        k=j*2.4
        box(T(.79+(.75+.08*sin(j))*cos(k),3.185,2.59+.72*sin(k))@Y(j*20),.143,.038,.083,'3a9f37' if j%3 else 'e6e777')
    for j in range(9):
        cyl(T(.75+.11*sin(j),3.174,2.7+.087*cos(j)),.52+.064*j,.017,.33+j*.062,'efaa56')
    cyl(T(-1.67,2.38,2.52),1.97,.11,1.8,'fff8de')
    pile=[V(.43,3.24,2.38),V(1.19,3.26,2.4),V(.93,3.23,3.02)]
    plated=[V(-1.99,2.48,2.26),V(-1.29,2.52,2.43),V(-1.87,2.49,2.92)]
    if plate:
        for k,pt in enumerate(pile):topping(k,pt)
        return
    # Ben hands over a paper and follows the food with his gaze.
    offer=step(f,72,96)
    take=step(f,95,105)
    pause=step(f,116,133)
    slump=step(f,202,224)
    turn=step(f,66,88)-step(f,137,154)
    ben=T(2.22,2.49-.075*slump,0)@Y(-15-12*turn)@X(2+5*slump)
    enter=1-step(f,0,42)
    cook=T(-2.37-3.8*enter,3.018+.11*abs(sin(f*.35))*enter,.22-1.7*enter)@Y(23+7*turn-12*pause+34*enter)
    pay=arm(ben,-1,28+69*offer-74*step(f,107,125),16+13*turn)
    accept=arm(cook,1,18+63*step(f,77,96)+29*take, -17)
    face='smile' if f<19 else 'happy' if f<74 else 'cool' if f<115 else 'wow' if f<184 else 'panic' if f<216 else 'sad'
    glance=step(f,122,144)
    track=sum(step(f,j+1,j+8)-step(f,j+10,j+16) for j in [146,164,182])
    head=perform('ben',ben,f,face,-12-16*turn-15*track+17*slump,
        12-19*turn+glance*9-12*track+7*slump,(pay,arm(ben,1,24+85*(step(f,6,18)-step(f,53,73)), -12)),
        roll=-3+7*slump,sit=True,blinks=(51,132,210))
    free=arm(cook,-1,15+64*pause,21)
    # Cut on action to the server holding the receipt in the opposite hand.
    if 78<=f<134:transfer(accept,pay,take)
    elif f>=134:
        sheet(T(*(palm(free)+V(0,.36,.56)))@Z(-12)@S(.7),'3 TOÁN')
    targets=pile+[V(-.8,3.46,2.1)]
    drops=plated+[V(.68,3.28,2.52)]
    tip=V(.3,3.99,2.25)
    pinch=0
    for j,start in enumerate([146,164,182,200]):
        lift=step(f,start,start+9)
        catch=step(f,start-7,start)
        if f>=start-7:
            tip=mix(tip,targets[j],catch)
            tip=mix(tip,drops[j],lift)+V(0,.76*sin(pi*lift),0)
            pinch=step(f,start-3,start)*(1-step(f,start+9,start+12))
        if j<3 or f>=start-7:topping(j,mix(targets[j],drops[j],lift)+V(0,.76*sin(pi*lift),0))
    if f>=134:
        tip+=V(-.3,.83,0)*step(f,210,216)
        accept=chop(f,cook,tip,pinch)
    if f<42:
        stage.actor('pho',cook,'smile',sit=False,leg=31*sin(f*.34),arm_pose={0:free,1:accept})
    else:perform('pho',cook,f,'smile' if f<101 else 'wow' if f<117 else 'cool' if f<146 else 'laugh' if f%9<4 else 'smile',
            19-13*pause,6+17*take-8*step(f,201,224),(free,accept),-6*pause,blinks=(120,211))
    if f<44:shot(f,0,44,(-1.28,3.91,1,11.2,19,1),(.44,3.66,1,7.1,6,8))
    elif f<78:shot(f,44,77,(.74,3.16,2.54,3.53,16,51),(.73,3.18,2.57,2.72,-9,66),-3)
    elif f<106:shot(f,78,105,(.51,3.54,.51,5.82,14,6),(.06,3.55,.99,3.13,-3,8))
    elif f<134:shot(f,106,133,(-1.21,4.19,.96,4.39,12,2),(-1.19,4.24,.98,4.17,7,1))
    elif f<176:shot(f,134,175,(-.28,3.29,2.44,4.98,-5,62),(-.39,3.1,2.5,4.66,7,71))
    elif f<197:shot(f,176,196,(1.96,3.98,.45,3.27,-24,10),(2.05,4.05,.43,2.47,-12,2))
    elif f<219:shot(f,197,219,(.76,3.18,2.54,3.26,0,58),(.73,3.18,2.54,2.64,12,49))
    else:shot(f,219,257,(1.52,3.72,1.01,4.16,-21,10),(1.97,3.93,.53,2.94,-18,2))

def dish_set(f=222):
    room(False)
    for s in (-1,1):
        box(T(s*7.4,3.37,-4.34),4.16,.18,1.48,'d99f6d','oak',2)
        place('pot_enamel_01',T(s*6.42,3.47,-4.31),width=1.82)
        place('vintage_electric_kettle',T(s*8.36,3.47,-4.31),1.49)
    block(0,5,-5.24,22,10,.18,'adc7e6',False)
    for j in range(10):
        block(0,.1+j*.91,-5.13,22,.028,.02,'f2faff',False)
    for j in range(-7,8):block(j*1.82,4.51,-5.12,.032,9,.029,'eaf6fd',False)
    block(0,6.31,-4.98,10.7,5.13,.3,'f1f3f7')
    for s in (-1,1):
        for j in range(2):
            block(s*2.55,5.13+j*2.37,-4.81,4.87,2.2,.11,('15275a' if j==1 else '23396a') if f>39 else ('75cafe' if f<24 else 'ef9474'))
        for j in range(20 if f>39 else 0):
            ball(T(s*(.33+(j*2.28)%4.52),5.35+(j*1.12)%3,-4.68),.053,.057,.046,'faffff')
        for j in range(6):
            w=.58+1.24*(j*.77%1.)
            block((.57+.794*j)*s,4+w/2,-4.62,.73,w,.19,'101e45')
            for u in range(3):block((.62+.794*j)*s,4.23+u*.43,-4.48,.22,.18,.04,'f3c365')
        sign(T(s*7.74,6.03,-4.15),4.35,.81,'KHU BẾP','116784')
    block(0,1.08,2.33,16,2.16,2.96,'87a8bb')
    block(0,2.22,2.34,16,.17,3.05,'ccdeec')
    for s in (-1,1):
        c=s*3.15
        block(c,2.34,2.1,4.38,.12,2.25,'617c8c')
        block(c,2.44,2.05,4.16,.09,2,'79c0de')
        for z in (.89,3.27):block(c,2.5,z,4.53,.32,.17,'e5edf8')
        for x in (c-2.25,c+2.25):block(x,2.48,2.12,.17,.35,2.45,'e7faff')
        # Bent tap and running water with moving spray.
        x=s*4.95
        for a,b in [((x,2.4,1),(x,3.92,1)),((x,3.92,1),(x-s*.47,3.92,1.61)),((x-s*.47,3.92,1.61),(x-s*.47,3.69,1.61))]:
            rod(V(*a),V(*b),.17,'bcd6eb')
        cyl(T(x-s*.47,3.073,1.61),.091,1.21,.091,'cef9ff')
        for j in range(18):
            ball(T(c+1.73*sin(j*85),2.53,2.07+.77*cos(j*8.6)),.45,.23+.08*sin(j),.43,'f1ffff')
        cyl(T(s*5.97,2.91,2.24),.68,1.17,.68,'48bc82')
        cyl(T(s*5.97,3.61,2.24),.25,.37,.25,'ebf3fc')
        block(s*5.97-.16,3.82,2.24,.63,.13,.15,'fbffff')
    for j in range(3+round(27*step(f,0,61))):
        q=T(.035*sin(j),2.35+j*.193,2.76+.04*cos(j))
        cyl(q,1.49,.134,1.49,'bbc9df')
        cyl(q@T(0,.057,0),1.7,.069,1.7,'fffdf8')

def wash(f):
    dish_set(f)
    for s in (-1,1):
        boss=s==1
        # Eyes lead the turn, then the torso follows. Tools stay joined to the hands.
        j=f-(114 if boss else 73)
        attention=step(j,0,13)
        torso=step(j,8,28)
        resume=step(j,49,68) if boss else step(j,115,139)
        rhythm=f-(min(max(j,0),52 if boss else 118))
        scr=sin(rhythm*.48+s)
        halt=attention*(1-resume)
        m=T(2.92*s,3.02,0)@Y(-s*(4+23*torso-13*resume))@X(8-8*halt+1.6*scr*(1-halt))
        left=arm(m,-1,75+2.9*scr+8*halt,34)
        center=palm(left)+m[:3,:3]@V(.94,-.21,-.015)
        normal=m[:3,:3]@unit(V(.06,.95,.38))
        # Sponge meets the plate face at the projected scrubbing point.
        across=m[:3,:3]@V(1,0,0)
        across=unit(across-normal*np.dot(across,normal))
        along=np.cross(normal,across)
        phase=rhythm*.41+s
        rub=center+(.33+.17*cos(phase))*across+.16*sin(phase)*along
        right=aim(m,1,rub+normal*.2)
        assert np.linalg.norm(palm(right)-(rub+normal*.2))<.43
        plate=T(*center)@basis(normal)
        cyl(plate,1.91,.11,1.91,'fffdf2')
        cyl(plate@T(0,.069,0),1.74,.028,1.74,'1c86b7')
        cyl(plate@T(0,.092,0),1.64,.031,1.64,'edf4f8')
        sponge=T(*(rub+.19*normal))@basis(normal)@Y(13*scr)
        box(sponge,.61,.19,.48,'ffcb26')
        box(sponge@T(0,-.079,0),.61,.067,.49,'24995e')
        for k in range(9):
            h=phase+k*7.73
            ball(T(*(rub+.22*normal+.32*across*sin(h)+.29*along*cos(h))),.169,.165,.172,'f0feff')
        for k in range(8):
            a=((f+k*4)%20)/20
            ball(T(s*4.48+.31*sin(k*3.76)*a,2.5+.21*sin(a*pi),1.61+.5*a*cos(k*4)),.071,.093,.069,'c7f0fc')
        for k in range(4):
            a=(f*.064+k*.23)%1
            xyz=center-.52*normal-.31*across+.18*sin(k)*along
            if xyz[1]>2.54:
                ball(T(*xyz)@T(.12*k,-a*a*(xyz[1]-2.54),0),.076,.11,.081,'b3e2fa')
        mood=('shut' if boss else 'sad') if j<0 else 'wow' if j<19 else ('sad' if boss else 'panic')
        if not boss and 150<f<213:mood='wow' if sin(f*1.88)>.1 else 'smile'
        if boss and f>179:mood='shut' if f<196 else 'sad'
        perform('boss' if boss else 'dad',m,f,mood,-s*(1+41*attention-17*torso-22*resume),
                17-21*halt+3*scr*(1-halt)+6*(boss and f>181), (left,right),-5*s*halt,blinks=(34,74,146,183))
    if f<34:shot(f,0,34,(-3.01,3.24,1.59,3.05,-12,38),(-3.1,3.27,1.53,3.69,10,28))
    elif f<83:shot(f,34,82,(-3.15,3.89,.78,5.19,-9,9),(-2.83,4.24,.42,3.54,9,4))
    elif f<110:shot(f,83,109,(-2.67,4.35,.3,3.85,13,7),(2.96,4.38,.2,3.93,-7,7),-2)
    elif f<140:shot(f,110,139,(2.92,4.37,.45,3.34,-7,6),(2.79,4.16,.5,3.92,-16,8))
    elif f<171:shot(f,140,170,(0,4.09,1.52,10.9,-3,9),(0,4.06,1.38,9.61,3,10))
    elif f<200:shot(f,171,199,(-2.98,4.31,.44,3.76,10,6),(-3.06,4.45,.43,3.04,18,4))
    else:shot(f,200,221,(2.96,4.04,.65,4.07,-16,9),(3.0,4.14,.51,3.66,-8,4))

def milk(center,lip,drink,f):
    m=T(*center)
    cyl(m,.82,1.09,.82,'ffd8a1')
    cyl(m@T(0,.28,0),.854,.59,.854,'f7c28a')
    for j in range(22):
        ball(m@Y(j*137)@T(0,-.465+.112*(j%3),.383),.128,.134,.125,'522839')
    cyl(m@T(0,.593,0),.933,.092,.933,'fff2dc')
    cyl(m@T(0,.652,0),.878,.061,.878,'f55e72')
    cyl(m@T(0,.076,.438)@X(90),.43,.035,.43,'bd214c')
    label(m@T(0,.077,.461),.27,.155,'BOBA','bd214c','fff6e1')
    start=center+V(0,.653,0)
    end=mix(start+V(-.23,.91,0),lip,drink)
    rod(start,end,.119,'f5a7b1')
    for j in range(3):
        r=step(f,137+j*6,162+j*4)
        if r>.001:
            stop=.84-j*.225
            spot=mix(start,end,(stop+.045*sin(.87*f)*(f>=168))*r)
            ball(T(*spot),.151,.148,.151,'662038')
    if 132<=f<=169:assert np.linalg.norm(end-lip)<.001

def boba(f):
    outlet('tea')
    block(0,1.18,2.58,12,2.36,1.68,'965238')
    block(0,2.39,2.57,12,.18,2.1,'fff1cc')
    for k in range(14):block(k*.86-5.62,1.08,3.43,.054,2.16,.057,'d29762')
    for k in range(11):ball(T(k-5,1.21+.039*(k-5)**2,3.52),.21,.21,.21,'fff1ad')
    # The cashier keeps the ten and passes back a different sheet.
    ten=step(f,19,31)
    six=step(f,85,101)
    pivoting=step(f,95,123)
    shocked=step(f,162,170)
    spit=step(f,172,179)
    recover=step(f,182,213)
    sip=step(f,109,132)*(1-step(f,169,182))
    face='smile' if f<62 else 'happy' if f<80 else 'smile' if f<128 else 'yum' if f<149 else 'wow' if f<165 else 'panic' if f<178 else 'shut' if f<192 else 'wow' if f<238 else 'sad'
    jax=T(2.29,3.02,.02)@Y(-20+22*pivoting)@X(1+6*sip-9*shocked+12*spit-5*recover)
    lady=T(-2.42,3.02,0)@Y(17+13*step(f,4,21)-16*step(f,32,62))
    right=arm(lady,1,27+55*step(f,7,21)-41*step(f,33,51)+47*step(f,65,86)-67*step(f,105,124),-19+7*step(f,45,76))
    left=arm(jax,-1,60+31*step(f,1,20)-48*step(f,32,54)+49*step(f,68,84)+7*six-21*spit+18*recover,11+15*pivoting)
    free=arm(lady,-1,18+34*step(f,52,76),9)
    perform('shop',lady,f,'happy' if 35<f<80 else 'smile' if f<175 else 'laugh',18-9*ten+10*six,
            7+16*ten-18*six,(free,right),2,blinks=(42,102,192))
    # From the cashier to the paper and finally straight ahead on the gag.
    turn=-24+22*pivoting-17*step(f,128,158)+26*shocked-26*recover
    nod=7+4*ten+8*pivoting-23*shocked+12*recover
    # The glass starts on the counter. The outside arm swings inward to lift it.
    pickup=step(f,41,65)
    holding=arm(jax,1,67+7*pickup+6*sip-5*spit+4*recover,-5-21*pickup-4*sip)
    head=perform('jax',jax,f,face,turn,nod,(left,holding),-3*sip+7*spit-10*recover,blinks=(46,108,188,254))
    if f<46:
        transfer(right,left,ten,score='10 VĂN')
    else:
        sheet(T(-3.05,2.522,2.38)@X(-90)@Z(16)@S(.72),'10 VĂN')
    if f>=79:
        transfer(right,left,six,first='left',score='6 VĂN essay',stain=1)
    lip=at(head@T(0,-.231,.573))
    grip=palm(holding)
    lifted=grip+jax[:3,:3]@V(-.684,.015,.36)
    center=mix(V(3.07,3.034,1.96),lifted,pickup)
    milk(center,lip,sip,f)
    if 175<=f<198:
        # A few drops and a single runaway pearl, then Jax freezes.
        for j in range(5):
            u=clamp((f-175-j)/19)
            if 0<u<1:
                pos=V(2.36,4.57,.49)+V(-u*(.86+.15*j),(.41+.06*j)*4*u*(1-u)-1.55*u*u,1.8*u)
                ball(T(*pos),.154,.154,.154,'602a2c' if j==0 else 'ffd49d')
    if f<22:shot(f,0,21,(0,4.19,.85,9.69,-6,4),(.38,4.08,1,8.25,5,6))
    elif f<46:shot(f,22,45,(.07,3.94,1.15,3.32,-8,14),(-.39,3.78,1.12,3.06,10,8))
    elif f<79:shot(f,46,78,(2.8,3.7,1.54,4.61,19,13),(2.61,3.81,1.09,3.87,8,5))
    elif f<108:shot(f,79,107,(-1.01,4.04,.79,5.54,15,8),(-.07,3.83,1.23,3.47,4,6))
    elif f<134:shot(f,108,133,(1.43,3.88,.87,4.57,-8,8),(1.9,4.03,.86,3.96,4,8))
    elif f<175:shot(f,134,174,(2.51,4.08,.99,3.41,13,2),(2.44,4.12,.85,2.04,2,1))
    elif f<201:shot(f,175,200,(2.06,4.03,.65,4.17,-12,4),(2.26,4.23,.71,4.48,-5,6),-4)
    elif f<255:
        # Close point-of-view insert. Keep the assignment under the sauce until the later reveal.
        block(0,4.5,4.27,7,8,.1,'86583e',False)
        box(T(0,4.5,4.36),6,8,.04,'ffedcd','wood',2,False)
        sheet(T(0,4.51,4.57)@Z(-5+4*step(f,201,254)),'6 VĂN essay',1)
        shot(f,201,254,(0,4.51,4.56,2.18,7,4),(.029,4.29,4.56,1.81,-6,1),lens=.47)
    else:shot(f,255,302,(2.12,4.23,.56,3.91,-17,9),(2.23,4.44,.45,2.64,-5,1))

TAKES=[pho,wash,boba]
