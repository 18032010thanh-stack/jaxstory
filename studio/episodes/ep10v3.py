"""Jax hosts freeze dance. Set the rule, repeat it at cosmic scale, lose it to a giggle."""
from episodes.pov_acting import *
from library.jax20.sets import backdrop

def brow(f):
    return pulse(f,54,63,83,90)+pulse(f,124,139,275,281)

def host(f):
    a=t(f,0,38)
    b=t(f,18,44)
    break_up=t(f,254,285)
    bounce=t(f,288,310)
    phase=2*pi*u(f,-3,38)+.29*max(0,f-290)
    m,feet,swing=walk(-3.81+1.03*a,.03+2.38*a,4+59*b-32*t(f,106,127)-15*break_up,
                       phase,1-t(f,29,42)+bounce*.77,4*a+break_up*(6+8*sin(f*.53)))
    return m,feet,swing

def dancer(f,i):
    # A free foot swings from the hip. The weight stays over the planted shoe.
    delay=i*4
    g=f-delay
    held=min(22,max(0,g-65))+min(144,max(0,g-137))
    beat=g-held
    s=1 if i==0 else -1
    wave=sin(.298*beat+i)
    v=pulse(g,52,65,87,99)
    high=pulse(g,115,137,281,295)
    echo=pulse(g,295,310,314,327)*i
    teeter=pulse(g,231,245,278,294)*sin(.53*g)
    a=(1-v-high-echo)*29*wave+v*62+high*(83-49*i+teeter*5)+echo*94
    side=(1-i)*t(g,30,49)
    yaw=-21-31*side+50*i+6*wave-16*high*(1-i)+20*echo
    x,z=(2.79,2.36) if not i else (.03,-2.44)
    root=T(x,3.025,z)@Y(yaw)
    lean=Z(s*(6*wave+8*teeter+5*high))@X(-high*9+8*sin(pi*u(g,290,304)))
    m=root@T(s*.5,-1,0)@lean@T(-s*.5,1,0)
    kick=m@T(-s*.5,-1,0)@X(-a)@T(0,-1,0)
    support=root@T(s*.5,-2,0)
    # Roll the toe up on the downbeat to keep both shoes above the boards.
    kick=T(0,max(0,.025-low(kick)),0)@kick
    return m,[kick,support] if not i else [support,kick],a,beat,wave,teeter

def stage(f):
    backdrop('S08')
    for side in (-1,1):box(T(17*side,7,0),.25,18,36,'432140')
    box(T(0,13,1),36,.17,27,'24253d','',0,False)
    # Cover the older show title on the reusable S08 curtain.
    box(T(0,7.5,-5.89),11.93,1.79,.2,'711931')
    if not 305<=f<322:
        label(T(0,9.22,-5.45),'FREEZE DANCE',12.8,1.83,'191735','ffce5d')
    # Show the freeze over the player. Let the audience see it before the next kick.
    pause=pulse(f,64,68,85,89)+pulse(f,137,141,277,281)
    if pause>.03:
        ball(T(2.79,6.27,2.70),1.41*pause,1.41*pause,.10,"342147")
        for s in (-1,1):
            lit(T(2.79+s*.24*pause,6.27,2.81),.30*pause,.91*pause,.06,'ffdf50')
    j,feet,swing=host(f)
    laugh=t(f,269,283)
    lift=brow(f)
    g=t(f,7,20)-.73*pulse(f,109,126,130,140)
    grin=.24+.48*pulse(f,76,95,112,124)+.76*t(f,244,274)
    student('j',j,face(g,lift,grin,blink(f,24,79,110,265,283,284,290,305),.38,laugh),
            turn=27*pulse(f,10,21,30,47)+16*t(f,32,46)-29*pulse(f,110,127,136,141)+16*t(f,230,246),
            nod=-5*lift+14*pulse(f,68,75,81,89)+9*pulse(f,230,237,251,269)+laugh*9*sin(f*.53),
            roll=-9*lift-5*grin+3*sin(f*.16),leg=swing,feet=feet,
            bends={0:(11+swing,19+42*laugh,9),1:(15-swing+29*laugh,16+49*laugh,7+7*lift)})
    for i,w in enumerate(('b','a')):
        m,steps,leg,k,move,wobble=dancer(f,i)
        look=t(f,32,48)
        stop=pulse(f,63,71,87,94)+pulse(f,134,140,277,294)
        laugh=t(f,269+11*(1-i),295+10*(1-i))
        e=face(-look+2*i*pulse(f,228,234,242,251),.53*stop,.74-.6*stop+.23*laugh,
               blink(f,17+8*i,82+i*3,111+i*4,250+6*i,295+i*10),stop*(1-i),.6*(1-stop)+.4*laugh)
        open_arm=i*pulse(f,297,304,322,329)
        clear=(1-i)*(pulse(f,51,63,86,101)+pulse(f,120,136,281,297))
        student(w,m,e,turn=(-23+7*sin(k*.19))*look-54*i*t(f,241,254)+18*i*t(f,295,315),
                nod=7*move+14*pulse(f,232,240,244,253),roll=7*move-6*wobble,feet=steps,leg=leg,
                bends={0:((34+49*move+88*clear)*(1-open_arm)-52*open_arm,32+24*move+15*clear,29+17*move+10*wobble+23*clear),
                       1:(31-55*move-65*clear,37-18*move,27-18*move-13*wobble+32*clear)})
    if f<51:
        q=t(f,0,55)
        lens(camera,(-.44+.52*q,3.8,.59+1.27*q),13.48-2.2*q,-14+19*q,11-5*q,4-6*q)
    elif f<65:
        lens(camera,(-2.78,4.57,2.41),2.72-.62*t(f,51,65),57+10*u(f,51,65),-2,-6*lift)
    elif f<105:
        q=u(f,65,105)
        lens(camera,(.06,3.08,2.31),10.99-.7*sin(pi*q),-6+13*q,4+5*q,-3+4*q)
    elif f<121:
        lens(camera,(2.65,3.22,2.36),6.42-.72*u(f,105,121),-19-7*u(f,105,121),6,-4)
    elif f<137:
        q=t(f,121,137)
        lens(camera,(-2.78,4.6,2.41),3.24-1.37*q,18+9*q,-4+6*q,-8*q)
    elif f<149:
        lens(camera,(.02,3.15,2.34),10.7-.5*u(f,137,149),-4-5*u(f,137,149),5)
        hoop(T(-2.78,.26,2.41)@X(90),.6+.56*(f-137),.16,"fff5b0")
    elif 231<=f<241:
        lens(camera,(1.65,1.09,2.71),4.69+.63*u(f,231,241),-2,5,3)
    elif f<257:
        q=u(f,231,257)
        lens(camera,(.19,3,2.34),10.52-.43*q,-7+17*q,6+5*q,-3+5*q)
    elif f<283:
        lens(camera,(-2.78,4.41,2.41),2.46+.48*t(f,257,276),51+5*u(f,257,283),2,-4)
    elif 305<=f<322:
        q=t(f,305,322)
        lens(camera,(.04,3.15,-2.44),7.06-.25*q,-22+6*q,3+3*q,4-6*q,1.65)
    else:
        q=t(f,276,330)
        lens(camera,(0,3.17,1.63),10.57+1.7*q,7-18*q,6+8*q,-2+4*q)

def orbit_stage(f):
    space(f)
    cyl(T(0,-.27,0),39,.5,39,'121328')
    for r in [2.9,3.05,7.6,12.9,18]:
        hoop(X(90),r,.06,'ffa525')
    for i in range(24):
        m=Y(i*15)@T(0,0,18.65)
        box(m@T(0,4,0),1.4,8,.65,'282342')
        lit(m@T(0,5,.4),.21,10,.13,'ffc451')
        lit(m@T(0,8.4,0)@Z(45),.57,.57,.76,'fffad2')
    planet=T(1,11,-14)@Z(-18)
    q=t(f,188,231)
    if f>=188:
        # Decelerate to a dead stop, with the camera still drifting.
        spin=1-(1-u(f,187,207))**2
        draw('gasgiant',planet@Y(187*spin)@S(7.93),'ffffff','jasper',0,False)
        for r in (9,9.3,10.3,10.48,12):
            hoop(planet@X(77),r,.14 if r!=9 else .46,'ffcb72')
    student('j',pose(0,0,0),face(-.67+1.64*q,1,.15+.5*q,blink(f,208)),nod=-10+14*q,turn=-11+25*q,
            roll=-6+3*q,bends={0:(9,15,9),1:(14,23,13)})
    if f<188:
        for row in range(3):
            for i in range(4):
                w=['a','b','n','lead_f','lead_m'][(i+row*2)%5]
                g=min(f,155+row*10+i)
                step=sin(.33*g+i+row)
                m=pose((i-1.5)*4.9,5.8+row*4.3,180+(i-1.5)*18,step)
                person(w,m,'wow' if g<f else 'happy',leg=32*step,arms=(86+57*step,78-69*step),out=(27,20),roll=12*step)
        r=2+.49*(f-149)
        for d in (0,-.43,-.66):hoop(T(0,.36,0)@X(90),r+d,.19 if not d else .055,'fff5b0')
        a=u(f,149,188)
        lens(camera,(0,2.51,5.3),10+8*a,154+47*a,22+40*a,-9+15*a,.83)
    else:
        v=t(f,202,231)
        lens(camera,(0,5.53-.98*v,0),10.56-8.02*v,-16+27*q,-18+9*q,-6+7*q)
    confetti(f,155)

def frame(f):
    reset()
    if 149<=f<231:
        orbit_stage(f)
        return grade(render(),.64)
    stage(f)
    im=render()
    if abs(f-149)<3:
        a=.48-.16*abs(f-149)
        im=cv2.convertScaleAbs(im,alpha=1-a,beta=255*a)
    return title(im,('POV: Your eyebrow','pauses everyone'),1-t(f,42,51))
