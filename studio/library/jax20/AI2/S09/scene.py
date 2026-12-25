"""Three hollow frusta. Two adjacent rubber catches, no magnetic lift."""
from ..common.core import *
from ..common.social import PHONE,phone,layout
CAM={
 'edge':cam((-0.17, 3.74, 2.06),7.5,-3,9,'Low three-quarter view across rim gap and lit palm.',0.54),
 'top':cam((-.35,3.32,2),5.45,55,51,'Compare the two docking cells. Axial air gap foreshortens.'),
 'rule':cam((0,3.9,0),15.5,0,8,'Read the rule, stop pin and right-hand record before play.'),
 'phone':PHONE}
PREVIEW=(384,'edge')
HIT=719
FLOOR=2.46
H=.82
R=.445
FOOT=.299
NEST=.205
ANGLE=13
A=-1.87
B=-.67
DEPTH=2.26
PIN=dict(handle_inner=.105,handle_offset=.58,pin_radius=.075,pin_length=.31,release_angle=18)
RIGHT=pose('j',0,0,arms=(0,70))
PAD=palm(RIGHT,1,0,-1,-.49)

def dock(x,angle):
    return T(x-FOOT,FLOOR,DEPTH)@Z(angle)@T(FOOT)

def catch(x):
    return pt(dock(x,ANGLE),-R,H,0)

def stack(f):
    cell=1 if f>=443 else 0
    x=B if cell else A
    t=f-443 if cell else f-300
    tilt=ANGLE*phase(t,0,35)
    shift=(H+.24-NEST)*phase(t,40,90)
    transfer=phase(t,91,128)
    jam=.235*phase(f,221,247)*(1-phase(f,272,300))
    lower=T(0,jam,0)@dock(x,tilt*(1-transfer))
    upper=lower@T(0,NEST+shift,0)
    dest=np.array([(A+B)/2 if cell else B,FLOOR+(H if cell else 0),DEPTH])
    if transfer:
        path=pt(upper)*(1-transfer)+dest*transfer
        path[1]+=.25*sin(pi*transfer)
        upper=T(*path)@Z(tilt*(1-transfer))
    matrices=[dock(A,0),lower,upper] if cell else [lower,upper,upper@T(0,NEST)]
    return matrices,cell,tilt,shift

def solve_arm(target,who):
    # Rotate torso about right shoulder, preserving pad contact and arm lengths.
    right=np.array([1.5,3.58,0])
    dx,dy,dz=target-right
    c=(dx*dx+dy*dy+dz*dz+9-1.58**2)/(6*hypot(dx,dz))
    yaw=degrees(atan2(dz,-dx)-np.arccos(np.clip(c,-1,1)))
    m=T(1.5,3,0)@Y(yaw)@T(-1.5)
    shoulder=pt(m,-1.5,.58,0)
    v=target-shoulder
    a=T(*shoulder)@Y(degrees(atan2(v[0],v[2])))@X(-degrees(atan2(hypot(v[0],v[2]),-v[1])))@T(0,-.58,0)
    p=pose(who,0,0)
    p.update(m=m,arm_pose={0:a,1:limb(RIGHT,1)})
    return look(p,target)

def state(f):
    t=f if f<600 else 300+(f-605)*.64 if f<690 else 300+max(0,f-740)*2.38 if f<780 else min(340,220+max(0,f-787)*1.25)
    mats,cell,tilt,shift=stack(t)
    if f>=780: mats=mats[:2]
    if 739<=f<780: mats=[mats[0],mats[1]]
    target=pt(mats[-1],0,H-.08,-R)
    who='j' if f<739 else 'd' if f<780 else 'b'
    people={}
    if f<36: people['j'],people['b']=push(f,'b',-1,-2.1)
    elif f<183:
        people['j']=look(pose('j',2.8*(1-phase(f,119,182)),-1.4*(1-phase(f,119,182)),
                           face='sad',leg=walk(f,119,182)),(4.69,3.58,.72) if f<120 else (0,6,-4))
        people['b']=pose('b',-5.1,-1,35,'laugh',(55+42*sin(f*.27),0))
    else:
        p=solve_arm(target,who)
        p['e']='wow' if t<310 else 'happy' if t>=569 else 'smile'
        if 819<=f<869: look(p,(4 if f<839 else -4,5,-3))
        if 869<=f<891: look(p,(0,6,-4))
        people[who]=p
    if f<154: people['a']=pose('a',5.03,-1.17,face='cool',arms=(90*phase(f,32,65),0))
    if 576<=f<685: people['d']=pose('d',4.72,0,-55,'wow',(92,0))
    return dict(people=people,mats=mats,tilt=tilt,cell=cell,lift=shift,target=target,who=who,
                lit=183<=f<600 or 605<=f<690 or 739<=f<780 or f>=787,
                seconds=max(0,int(np.ceil((596-f)/30))),angle=720*(1-phase(f,0,65)),
                ui=layout(f,HIT,'d',-36) if 690<=f<739 else None)

def cup(g,m,c):
    key='ai2_open_cup'
    if key not in g.e.meshes:
        g.e.lathe(key,[(0,0,0,-1),(FOOT,0,0,-1),(FOOT,0,.984,-.175),
                       (R,H-.04,.984,-.175),(R,H,1,0),(R,H,0,1),(R-.022,H,0,1),
                       (R-.022,H,-.984,.175),(FOOT-.018,.04,-.984,.175),
                       (FOOT-.018,.04,0,1),(0,.04,0,1)],44)
    g.e.draw(key,m,c)
    for i in range(28):
        g.box(m@Y(i*360/28)@T(0,H-.018,R),.107,.042,.018,cream)

def booth(g,f,s):
    g.planks(28,23)
    g.box(T(0,5,-4.6),25,10,.4,'165064')
    for x in (-8,8):
        g.box(T(x,4.5,-3),.47,9,.47,ink)
        for j in range(3):
            g.desk(x,-1,4.8,2.5+j*1.8,1.3)
            for i in range(3): g.box(T(x+(i-1)*1.2,2.91+j*1.8,-1),1.02,.8,1.1,(red,gold,mint)[i])
    g.box(T(0,7,-6),30,17,.3,'345465')
    g.cyl(T(0,9,-1),14,.72,6,'edaf63')
    g.box(T(0,6.57,-4),9,3.17,.4,ink)
    g.plaque(T(0,7.46,-3.78),8.8,.92,'SPIN  /  USE ONE HAND',gold,ink)
    if f<181 or f>=600:
        g.plaque(T(-1.19,6.29,-3.78),6.23,.99,'JAX   RIGHT   0:07' if f<181 else 'Stack tips  /  Replay')
        # A geometry insert on the booth display. The replay slows at the catch.
        if f<181:
            record=pose('j',2.53,-3.26,face='happy',scale=.247,y=6.01,
                        arms=(0,76+26*sin(.13*f)),nod=15)
            actor(**record)
            cup(g,T(*palm(record,1))@S(.42),gold)
            g.plaque(T(3.65,6.64,-3.76),.77,.49,'R',red)
        else:
            demo=300+min(90,max(0,f-(866 if f>=780 else 600))*1.23)
            for t,col in zip(stack(demo)[0][:2],('218bd9','ff793c')):
                cup(g,T(2.87,5.46,-3.29)@S(.73)@T(-A,-FLOOR,-DEPTH)@t,col)
            g.box(T(2.44,6.01,-3.26),.18,.09,.23,red)
    else:
        g.plaque(T(0,6.29,-3.78),8.72,.99,'LEFT ONLY    %02d'%s['seconds'])
    wheel=T(4.69,3.58,.72)@Z(s['angle'])
    g.bar((4.69,0,.58),(4.69,3.58,.58),.16,ink)
    g.cyl(wheel@X(90),3.4,.3,3.4,steel)
    for i,label in enumerate(('L','R')):
        q=wheel@Z(i*180)@T(-1.16,0,.165)
        g.plaque(q,.74,.85,label,mint if i==0 else red,ink)
        for k in range(4): g.box(q@T(-.21+k*.14,.51,.01),.1,.15+.08*(k%3),.1,cream)
    g.box(T(3.53,3.58,.42+.11*phase(f,50,65)),.17,.23,.25,gold)
    g.desk(-.47,2.57,6.45,FLOOR,3.6)
    for x in (A,B):
        a,b,c=catch(x)
        g.box(T(a-.066,(b+FLOOR)/2,c),.11,b-FLOOR,.22,ink)
        g.box(T(a-.05,b+.046,c),.166,.092,.22,red)
        g.box(T(a-.07,FLOOR+.014,c+.33),.21,.026,.36,gold)
    h=PAD[1]-FLOOR
    g.cyl(T(PAD[0],FLOOR+h/2,PAD[2]),1.47,h,1.47,mint if s['lit'] else steel)
    for i in range(14):
        g.box(T(*PAD)@Y(i*360/14)@T(0,0,.687),.24,.035,.087,'baff87' if s['lit'] else ink,kind=1)
    for m,c in zip(s['mats'],('137fc0','ff7540','22b993')): cup(g,m,c)

def compose(frame,camera_id):
    s=state(frame)
    g=Stage(CAM[camera_id],{} if s['ui'] else s['people'])
    if frame<36:g.e.camera((-2.24,3.71,-1.8),10.3,4,12,0,.7)
    if 302<=frame<412 or 615<=frame<690 or frame>=891:g.e.camera((-1.53,3.35,2.29),4.49,6,18,0,.64)
    if s['ui']:
        g.home()
        phone(g,'Jax','Stack tips',frame,s['ui'],group=[('Rim',red),('Lift','2b96ab')],alert='Slow replay')
    else: booth(g,frame,s)
