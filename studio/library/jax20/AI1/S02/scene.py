"""Measured U chain. Arc distance, not the point index, drives propagation."""
from ..common.stagecraft import *
R=1.86
LEG=10.3
Z0=1.42
H=.47
D=.088
TOP=2.46
LENGTH=LEG*2+pi*R
N=119
PITCH=LENGTH/N
CONTACT=degrees(np.arcsin((PITCH-D)/H))
DELAY=4.41
START=19
GAP=N-1

def path(s):
    if s<=LEG:return -R,Z0+s,0
    if s<LEG+pi*R:
        a=(s-LEG)/R
        return -R*cos(a),Z0+LEG+R*sin(a),degrees(a)
    return R,Z0+LENGTH-s,180

def fall(i,f):
    a=f-(START+i*DELAY)
    return CONTACT*u(a,0,DELAY)+(74-CONTACT)*t(a,DELAY,DELAY*3)

def tile(m,c,a=0):
    # Leading lower edge stays on the tabletop.
    q=m@T(0,0,D/2)@X(a)@T(0,H/2,-D/2)
    box(q,.31,H,D,c)
    if c in (RED,GOLD):
        for s in (-1,1):
            for side in (-1,1):ball(q@T(0,.08*s,side*D*.51),.088,.088,.012,MILK)

def workshop(f):
    box(T(0,-.17,5),30,.34,37,'f9dfc7','wood',2)
    for x in [-11,11]:
        box(T(x,4,5),.23,8,32,'f8ecd7')
        for z in range(-5,19,4):
            box(T(x*.981,5.9,z),.14,2.8,3.74,'bce7ff','',1,False)
            box(T(x*.98,2.25,z),.36,3,3.94,'699289')
    for z in [-4]:
        box(T(0,8,z),22,.35,.25,INK)
        box(T(0,7.71,z),6,.14,.47,'fff2ba','',1,False)
    for s in [-1,1]:bench(R*s,6.21,1.72,11.62,TOP)
    bench(0,13.06,5.44,2.08,TOP)
    bench(-6.4,3,3,5)
    if f>=810:box(T(1.13,TOP-.068,.82),1.35,.136,.78,TEAL)
    for i in range(7):
        cyl(T(-7+i*.3,2.75,2),.23,.5,.23,[GOLD,TEAL,RED][i%3])
    if f<810:box(T(0,5,-6),24,10,.16,'f6dfbb')
    for x in (-8,-4,0,4,8):
        box(T(x,6.72,-5.84),3.66,2.42,.21,'a4ddeb','',1,False)
        box(T(x,6.72,-5.67),.085,2.47,.14,INK)
    for i in range(3):
        h=1.27+i*1.31
        box(T(0,h,-5.56),21.7,.135,.73,'cf965b')
        for j in range(13):
            x=-10+j*1.61
            box(T(x,h+.39,-5.55),1.33,.64,.6,[TEAL,'5075a0','d9825b','d0a347'][(i+j)%4])
            box(T(x,h+.44,-5.23),.53,.17,.055,MILK)
    label(T(0,5.25,-5),'TINKER  /  02',6,1.15,TEAL)
    for x in [-2,2]:box(T(x,2.38,-5.1),.14,4.76,.13,INK)
    camera_stand(9.46,3.30,4.85,-103)
    box(T(9.46,3.55,3.44),.11,.09,.35,INK)
    label(T(9.46,3.55,3.58),'JAX / B2',1.42,.51)
    if f<600 or f>=810:person('n',T(-5.3,3,-1.1)@Y(54),'wow' if f>544 else 'smile',(R,TOP,Z0),roll=4*sin(f*.1))
    for s in (-1,1):
        if f>=810 or s==1:
            m=T(R+.53+.53*(s-1),TOP,.83)
            cyl(m@T(0,.046,0),.71,.092,.71,INK)
            ball(m@T(0,.191,0),.595,.32,.6,GOLD)
            cyl(m@T(0,.361,0),.1,.15,.1,INK)
    clock=f if f<810 else 486+(f-810)*.51
    a=t(clock,544,551)*(1-t(clock,553,563))
    p=T(R,TOP,Z0-.147)@X(-32*a)
    box(p@T(0,.257,0),.1,.514,.066,INK)
    box(p@T(.265,.5,-.122),.61,.09,.12,INK)
    ball(p@T(.53,.5,-.122),.14,.14,.14,RED)
    if f>=810:
        box(p@T(-.265,.5,-.122),.61,.09,.12,INK)
        ball(p@T(-.53,.5,-.122),.14,.14,.14,RED)
    return a

def rescue(f):
    later=f>=810
    hit=workshop(f)
    clock=f if not later else 486+(f-810)*.51
    for i in range(N+1):
        if i==GAP:continue
        x,z,a=path(i*PITCH)
        tile(T(x,TOP,z)@Y(a),[TEAL,'287dc2','6b4baa','f49639'][(i//6)%4],fall(i,clock))
    slot=np.array([R,TOP,Z0+PITCH])
    shelf=np.array([1.23,TOP+.13,1.09])
    if later:shelf=np.array([2.71,TOP+.23,2.42])
    box(T(*shelf)@T(0,-.069,0),.74,.138,.61,'f7cca1')
    label(T(*shelf)@T(0,.13,.32),'TRY',.63,.241)
    if not later:
        red=track(f,(0,slot),(28,slot),(61,[2.42,3.39,1.57]),(319,[2.42,3.39,1.57]),(368,[5.82,3.38,.65]))
        hide=t(f,319,368)
        b=T(3.62+.455*t(f,30,64),3,.08)@Y(-90+11*hide)
        grip=red+np.array([.13,.29,0])*(1-hide)
        wrist=reach(b,1,grip)
        # Carry the red tile against the outside of the right fist after the theft.
        mount=wrist@T(0,-.815,.553)@Z(-82)
        center=mix(red+[0,H/2,0],mount[:3,3],hide)
        if f<368:
            red_pose=T(*center)@Y(31*hide)@T(0,-H/2,0)
        else:
            red_pose=mount@T(0,-H/2,0)
        red=pt(red_pose,0,0,0)
        tile(red_pose,RED)
        person('b',b,'laugh' if 58<f<328 else 'wow' if f>540 else 'smile',slot,
               {1:grip},roll=4,turn=21+23*hide,nod=10-5*hide)
        if f<86:
            j=strike(f,T(1.055,3,-.31),'a',.61,behind=True)
            j=T(0,0,1.186*(t(f,6,19)-t(f,19,35)))@j
        else:j=T(.445*(1-t(f,86,177)),3,-.31*(1-t(f,86,160)))
        sample=track(f,(0,shelf),(414,shelf),(455,[1.32,2.99,1.17]),(487,slot+[0,.53,0]),(511,slot))
        hands={}
        # The R6 arm has no separate elbow joint. Its lower front edge
        # at 0.90 from the shoulder drives the tile, not the palm.
        override={}
        if f<38:
            lift=t(f,0,18)-t(f,21,38)
            override={0:arm(j,0,0,79.75*lift),1:arm(j,1,98*lift,24*lift)}
        if 289<=f<402:hands[1]=[2.71,3.21,1.05]
        if 403<=f<534:hands[1]=sample+[0,H+.57*t(f,511,534),0]
        person('j',j,'panic' if f<89 else 'wow' if f<332 else 'happy' if f>550 else 'sad',
               red if f<364 else shelf if f<448 else slot,hands,arm_pose=override,**({'nod':13,'turn':37} if 440<=f<540 else {}))
    else:
        sample=track(f,(810,shelf),(858,shelf),(880,slot+[0,.34,0]),(902,slot))
        person('j',T(1.32,3,3.9)@Y(180),'happy',slot,{0:shelf})
        person('fan5',T(3.32,2.4,2.7)@Y(-90)@S(.80),'happy' if f>925 else 'wow',slot,
               {0:sample+[0,H,0]} if f<909 else None)
    tile(T(*sample)@Y(180),GOLD,fall(GAP,clock))
    return {'red':pt(red_pose,0,H/2,.05) if not later else shelf,'spare':sample+[0,H/2,0],'bell':[R+.53,TOP+.20,.87]}

def replay(frame):
    im=Image.new('RGB',(480,404),'#293749')
    p=ImageDraw.Draw(im)
    for i in range(9):
        x=i*47+13
        y=269-(1-t(frame,626,693))*211*(i==6)
        theta=1.13*t(frame,607+16*i,633+16*i)
        points=[(x+a*cos(theta)-b*sin(theta),y+b*cos(theta)+a*sin(theta)) for a,b in [(0,0),(26,0),(26,-102),(0,-102)]]
        p.polygon(points,'#ffba36' if i==6 else '#34baa9',outline='#0c222f',width=3)
    p.rounded_rectangle((23,290,23+int(422*t(frame,601,762)),299),4,'#f65061')
    p.text((237,341),'0.25x   /   B2',font=font(43),anchor='mm',fill='white')
    return im

def compose(frame,camera_id='auto'):
    view(__file__,frame,camera_id)
    if frame<20:camera((1.5,3.25,-.54),8.65,-33,35,0,.65)
    elif frame<86:camera((1,3.02,.2),10.85,-19,19,0,.6)
    elif frame>=810:camera((1.97,2.94,1.92),6.1,168,38,0,.86)
    if 600<=frame<810:
        workshop(frame)
        viewer(frame,777,'n','B2','DOUBLE BELL NEXT',replay(frame))
    else:return rescue(frame)
