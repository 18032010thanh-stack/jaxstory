"""An ordinary school courtesy becomes a coronation in Jax's head."""
from episodes.pov_acting import *
from episodes.ep11v2 import crown,court
from stage import room,desk
from math import radians

def hallway():
    room(False,True)
    box(T(0,12,-5.55),28,9,.26,'ffeacb','',0,False)
    box(T(0,10,5),25,.22,25,'fff5e5','',0,False)
    box(T(0,3.68,-5.17),7.85,7.36,.44,'1b324a')
    for s in (-1,1):
        box(T(s*1.84,3.58,-4.92),3.56,7.16,.22,'388191')
        box(T(s*1.86,4.9,-4.79),2.7,3.03,.13,'152e47')
        lit(T(s*1.86,4.9,-4.7),2.49,2.81,.04,'a3e1ef')
        for y in (4.27,5.4):box(T(s*1.86,y,-4.66),2.6,.074,.05,'f5efda')
        box(T(s*.37,2.64,-4.73),.13,.83,.23,'ffae29')
        box(T(s*7.5,4.94,-5.11),5.93,3.58,.23,'ad7249')
        box(T(s*7.5,4.94,-4.98),5.68,3.3,.08,'1a5658')
        for i,c in enumerate(['f3b342','f07c5d','58c999','90c4ff']):
            box(T(s*(5.49+i*1.33),5.34+.19*sin(i*4),-4.85)@Z(8*sin(i*8)),1,1.39,.06,c)
        desk(s*6.88,5.4)
        for i in range(5):
            box(T(s*3.24,.015,-2.5+i*2.3),.053,.023,1.44,'ffdf94')
    label(T(0,8.04,-4.89),'GRADE 6',7.33,1.38,'123b53','ffe197')

def school_pose(f):
    x=-.85+.39*t(f,0,32)+.39*t(f,78,103)
    z=-2.91+3.16*t(f,-2,34)+3.06*t(f,78,104)
    yaw=7+66*t(f,20,39)-80*t(f,78,100)
    phase=2*pi*u(f,-3,34)+2*pi*u(f,78,104)
    stride=1-t(f,25,34)+t(f,78,84)
    return walk(x,z,yaw,phase,stride,3*stride)

def school_cast(f):
    after=f>=278
    a=t(f,13,36)
    off=t(f,313,339)
    m,feet,swing=school_pose(min(f,102))
    if after:
        dist=5.6*u(f,303,342)**1.3
        m,feet,swing=walk(-.07+.28*off,3.29+dist,-7+32*pulse(f,284,296,299,313),
                          4*pi*u(f,301,341),t(f,303,311),15*t(f,304,317))
    nod=7*t(f,22,37)+9*sin(pi*u(f,67,77))-14*t(f,78,100)
    turn=31*pulse(f,10,21,24,36)-82*pulse(f,42,51,54,64)-24*pulse(f,72,81,89,99)
    gaze=t(f,6,14)-2*pulse(f,41,48,54,61)-t(f,73,81)
    smile=.32+.57*t(f,62,76)
    surprise=pulse(f,34,40,56,65)
    if after:
        nod=-9+15*t(f,280,290)+13*sin(pi*u(f,297,312))
        turn=34*pulse(f,282,291,297,310)
        gaze=pulse(f,280,284,300,309)
        smile=.97-.97*t(f,278,282)+.7*t(f,298,308)
        surprise=pulse(f,278,282,292,297)
    h=student('j',m,face(gaze,.65*t(f,65,76),smile,blink(f,19,58,83,280,297,320),surprise),
              feet=feet,leg=swing,turn=turn,nod=nod,roll=-7*pulse(f,38,44,58,69)+3*off,
              bends={0:(8+swing*1.3,20+23*off,6),1:(5-swing*1.3,14+38*off,7)})
    # Theo is holding a lane open. He keeps looking at Jax until Jax actually goes.
    b=pulse(f,24,42,292,313)
    z=1.17+4.19*off
    yaw=-47-22*a+54*t(f,81,102)+10*off
    n,nfeet,leg=walk(2.02+1.95*a-1.63*off,z,yaw,pi*u(f,12,38)+2*pi*off,
                     pulse(f,11,17,29,39)+off,0)
    target=degrees(atan2(m[0,3]-n[0,3],m[2,3]-n[2,3]))
    headturn=np.clip((target-yaw+180)%360-180,-58,58)
    student('n',n,face(-.48,.48,.72,blink(f,15,61,294),.25),turn=headturn,
            nod=13*sin(pi*u(f,58,72))-5*t(f,16,31)+6*t(f,283,307),
            roll=4*b,feet=nfeet,leg=leg,bends={0:(10+50*b,23*b+10,7+15*b),1:(12+leg,17,7)})
    for i,(s,w) in enumerate([(-1,'a'),(1,'b')]):
        k=t(f,18+9*i,39+8*i)
        v=t(f,305+6*i,340+4*i)
        p,pfeet,l=walk(s*(2.46+1.95*k-1.3*v),-2.19+2.4*v,-s*(13+29*k-32*v),pi*k+2*pi*v,sin(pi*k)+v)
        student(w,p,'happy' if f>301+i*4 else 'smile',turn=-s*(13+10*sin(f*.09+i)),nod=7*sin(pi*u(f,35+6*i,54+6*i)),
                leg=l,feet=pfeet,bends={0:(10+l,12,5),1:(7-l,14,6)})
    return h

def ordinary(f):
    hallway()
    h=school_cast(f)
    if f<40:
        a=t(f,0,40)
        lens(camera,(.36,3.9,.3),12.9-3.54*a,8-15*a,6-3*a,-1.85+2*a)
    elif f<49:
        lens(camera,(1.28,3.62,.65),9.65-.58*u(f,40,49),-5,7)
    elif f<61:
        lens(camera,(-.46,4.38,.25),3.3-.27*u(f,49,61),20+8*u(f,49,61),1)
    elif f<78:
        lens(camera,(1.48,3.66,.62),9.49-.38*u(f,61,78),-6+11*u(f,61,78),6)
    elif f<103:
        a=t(f,78,103)
        lens(camera,(0,3.47,.61+2.63*a),7.36-2.45*a,28-36*a,5-12*a,3-6*a)
    elif f<296:
        lens(camera,(0,4.35,3.31),3.4+.73*t(f,279,296),3-11*t(f,278,296),-3+7*t(f,279,296))
    else:
        a=t(f,296,340)
        lens(camera,(.49,3.26,2.68+3.5*a),10.64-1.57*a,-6+16*a,10-5*a)

def dream(f):
    # Keep the doorway axis through the match cut, then grant Jax a look down the aisle.
    c=f-10 if f<148 else 141+(f-148)*42/46 if f<194 else 184+f-194 if f<239 else 231+f-239
    court(c)
    if 141<=c<184:
        # The rear star panel fills the reverse. Remove the sky sphere on that angle.
        engine.queue[:]=[q for q in engine.queue if q[3]!='dusk' or q[0] is not engine.meshes['starsphere']]
    confetti(c,1e4,169)
    a=t(f,103,135)
    b=t(f,195,231)
    v=t(f,239,278)
    j,feet,l=walk(-.16+.16*a,-.4+.98*a,-7+14*a-16*b,pi*a,1-a,-2*b,2.09)
    h=student('j',j,face(.7-1.55*t(f,194,207)+.81*b,.92*b,.22+.78*b,blink(f,134,208),.68*(1-a)),
              leg=l,feet=feet,nod=-4-6*b+3*sin(f*.13),turn=-12+24*t(f,115,137)-26*t(f,195,214)+14*b,
              roll=-4*b,bends={0:(14+l,10,10),1:(8-l,22+15*b,9)})
    crown(h)
    if not 194<=f<239:
        for s,w in [(-1,'a'),(1,'b')]:
            r=t(f,236+(s+1)*5,250+(s+1)*5)
            m=T(s*4.61,5.14,.59)@Y(-s*14)
            i=int(s>0)
            handle=arm(m,i,65+19*r,5)
            person(w,m,'cool',nod=5+10*r,turn=-s*(8+9*a),arm_pose={i:handle})
            shaft=T(*pt(handle,0,-.87,0))@Z(-s*12*(1-r))
            cyl(shaft,.13,7.53,.13,'b1722e')
            lit(shaft@T(0,3.93,0)@Z(45),.59,.59,.18,'fff7c1')
            for k in (-1,1):box(m@T(k*1.5,1,0),1.22,.37,1.27,'ffb53c')
            box(m@T(0,.22,.56)@Z(45),.81,.81,.095,'d08826')
            box(m@T(0,.22,.62)@Z(45),.41,.41,.08,'b32441')
        for row in range(5):
            for s in (-1,1):
                w=['n','lead_f','k','lead_m'][(row+(1-s))%4]
                start=149+row*5+(1-s)*2
                bow=t(f,start,start+16)
                m=T(s*(5.85+row%2*.37),3.03,8.82+row*4.25)@Y(180+s*28)
                root=m@T(0,-1,0)@X(48*bow)@T(0,1,0)
                legs=[m@T(k*.5,-2,0) for k in (-1,1)]
                student(w,root,'shut' if bow>.45 else 'wow',feet=legs,nod=-9+26*t(f,start-3,start+9),
                        arms=(8-38*bow,22-47*bow),out=(8,10))
    if f<148:
        q=t(f,103,148)
        lens(camera,(0,5.72,.72),11.94+6.8*q,-6+12*q,1+5*q,-9+10*q,.75)
    elif f<194:
        q=t(f,148,194)
        lens(camera,(0,4.1,7.02+4.27*q),13.2+3.5*q,171+21*q,12+17*q,3-5*q,.78)
    elif f<239:
        lens(camera,(0,6.58+.25*b,.58),6.72-3.85*b,-15+23*b,-20+12*b,-4+5*b)
    else:
        lens(camera,(0,6.59-.93*v,.58+5*v),2.97+22.15*v,8-16*v,-8+24*v,1-4*v,.86)

def frame(f):
    reset()
    fantasy=103<=f<278
    if fantasy:dream(f)
    else:ordinary(f)
    im=render()
    if fantasy:im=grade(im,.47)
    else:im=cv2.convertScaleAbs(im,alpha=1.09,beta=2)
    if abs(f-103)<4:
        a=.73-.18*abs(f-103)
        im=cv2.convertScaleAbs(im,alpha=1-a,beta=255*a)
    return title(im,('POV: Your first day','as a 6th grader'),1-t(f,105,123))
