from ..common.stagecraft import *

def trackside(f):
    box(T(0,-.15,-5),55,.28,62,'78b86d')
    box(T(3,-.08,-5),13,.16,52,'be5743')
    for x in (-3.45,.86,5.17,9.45):box(T(x,.009,-5),.08,.017,52,MILK)
    box(T(3,.017,0),13,.026,.21,'ffffff')
    for x in (-4.05,10):
        box(T(x,3.56,0),.36,7.12,.46,TEAL)
        box(T(x,.17,0),.88,.34,.94,INK)
    label(T(3,7,0),'FUN RUN   +   GIVE',14.5,1.25,TEAL)
    for i in range(4):
        box(T(14+i,.46+i*.84,-7),1.1,.91,34,'bad0cf')
        for j in range(8):
            z=-20+4*j
            q=.22*t(f,555+3*j,569+3*j)*(1-t(f,570+3*j,592+3*j))
            box(T(14+i,1.54+.84*i+q,z),.84,1.25,.95,[GOLD,RED,TEAL,INK][(i+j)%4])
            ball(T(14+i,2.51+.84*i+q,z),.85,.89,.85,'f4bc91')
    for z in range(-22,10,6):box(T(18,5,z)@Z(12),.34,11,.34,'dadde4')
    box(T(15,10,-7)@Z(-8),10,.21,36,'e3ece6')
    bench(-10,-4,4,2)
    for j in range(5):prop('soda-bottle',T(-11.47+.58*j,2.5,-4)@S(1.36))
    label(T(-10,1.8,-2.96),'WATER',3.67,.86)
    camera_stand(8.6,4.7,3.67,-119)
    label(T(-9,3,-16),'DONATE  +',5,1,TEAL)
    box(T(-9,1.42,-16.13),.15,2.86,.19,INK)

def line(a,b,w,c):
    v=np.subtract(b,a)
    q=T(*mix(a,b,.5))@Y(-degrees(atan2(v[2],v[0])))@Z(degrees(atan2(v[1],hypot(v[0],v[2]))))
    box(q,np.linalg.norm(v)+.025,w,.04,c)

def ribbon(a,b,z,split):
    for i in range(2):
        last=np.asarray((a,b)[i])
        for j in range(1,10):
            r=j/9
            point=mix((a,b)[i],[-1.14+(-1 if not i else 1)*split*2.35,2.16-1.63*split,z],r)
            point[1]-=(.071+1.29*split)*sin(r*pi)
            line(last,point,.254,RED if j%3 else GOLD)
            last=point

def race(f):
    trackside(f)
    sunday=f>=870
    if sunday:
        j=T(2.69,3,-7+8*u(f,870,1019))
        grip=pt(j,1.5,-.61,.83)
        person('j',j,'happy',(-1.25,3,0),{1:grip},step=sin(f*.29))
        for i in range(3):
            m=j@T(1.5,-.61,.7+i*.13)@Z(-15+i*12)
            box(m,.085,2.65,.08,'7f5834')
            label(m@T(0,1.12,.02),'RUN >',1.73,.55,TEAL)
        kid=T(-1.15,2.22,.68)@S(.74)
        person('fan5',kid,'happy',j[:3,3],arms=(152,152),out=(-17,-17))
        line(pt(arm(kid,0,152,-17),0,-1,0),pt(arm(kid,1,152,-17),0,-1,0),.26,RED)
        label(T(-1.2,5,.13),'SUNDAY',3.74,.74)
        return
    if f<98:
        j=strike(f,T(-2.72,3,-1),'b',2.99)
        j=j@T(0,-1.25*t(f,19,49),0)
    else:
        x,y,z=track(f,(98,[-5.71,1.75,-1]),(174,[-5.71,3,-1]),(282,[-5.71,3,-1]),
                     (391,[-5.65,3,-12]),(435,[-5.46,3,-16.8]),(460,[2.48,3,-16.8]),(474,[2.48,3,-14.22]))
        if f>=474:z=-14.22+.16*(f-474)-2.12*t(f,522,562)
        j=T(x,y,z)@Y(168*t(f,167,273)-98*t(f,362,391)-70*t(f,448,474))
    if f<142:
        a=T(-1.5+4*(1-t(f,0,36)),3,-5+f*.125)
        person('a',a,'laugh' if f>42 else 'smile',step=sin(f*.38))
        if f<40:line([-3.84,3.31,0],[9.87,3.31,0],.32,RED)
        else:line(pt(a,-1,.82,.52),pt(a,.95,-.54,.53),.32,RED)
    z=-14.22+.16*max(f-474,0)
    kid=T(-1.14,2.22,z)@S(.74)
    moving=474<=f<=599
    step=sin((f-560)*.32+.42)
    if moving:
        # Preserve a grounded sole at the lower forward corner.
        a=radians(abs(32*step))
        shift=2*cos(a)+.5*sin(a)-2
        kid=kid@T(0,shift,0)
        j=j@T(0,shift,0)
    bib=kid@T(-.22*t(f,177,234)*(1-t(f,370,430)),.424,.533)@Z(31*t(f,177,234)*(1-t(f,370,430)))
    label(bib,'27',.98,.61,MILK,INK)
    label(j@T(0,.04,.543),'08',1.06,.65,TEAL)
    person('fan5',kid,'sad' if f<377 else 'happy',pt(bib,0,0,0) if f<337 else pt(j,0,1,0) if f<444 else [-1,2.4,0],
           {0:pt(bib,-.19,.24,.19)} if 168<=f<422 else None,step=step if moving else 0)
    person('j',j,'panic' if f<53 else 'sad' if f<358 else 'smile',
           pt(kid,0,1,0) if 153<f<490 or 522<=f<=570 else [-1,3,0],step=-step if moving else .61*sin(f*.25) if 290<f<470 else 0,
           arms=(79,16) if 370<=f<397 else (16,100) if 397<=f<431 else (0,0) if not moving else (15-45*step,15+45*step),
           kneel=T(-5.71,0,-1) if 39<=f<145 else None)
    ben=T(*track(f,(0,[-9.01,3,-2.11]),(352,[-9.01,3,-2.11]),(457,[-5.77,3,-.21])))@Y(29)
    helper=T(*track(f,(0,[-5.42,3,4.25]),(352,[-5.42,3,4.25]),(398,[-2.12,3,.42]),(461,[6.73,3,-.21])))@Y(-29)
    left=pt(ben,1.5,-.68,1.07)
    right=pt(helper,-1.5,-.68,1.07)
    person('k',ben,'wow' if 313<f<378 else 'smile',pt(kid,0,1,0),{1:left})
    person('n',helper,'smile',left,{0:right})
    cyl(T(*left)@Z(90),.48,.33,.48,MILK)
    if f>=398:
        end=right
        if f<463:line(left,end,.254,RED)
        else:ribbon(left,right,max(0,min(z+.397,1.64)),t(f,561,566))
    return {'bib':pt(bib,0,0,.04),'runner':pt(j,0,.04,.55),'break':[-1.14,2.16,z+.397],
            'line':[.64,.03,0],'child_root':kid[:3,3],'jax_root':j[:3,3]}

def compose(frame,camera_id='auto'):
    f=frame
    view(__file__,f,camera_id)
    if 432<=f<529:camera((.4,2.72,-14.22+.16*max(0,f-474)),10.8,16,6,0,.81)
    if f<20:camera((-.42,3.08,-1.0),10.4,-7,14,0,.69)
    if 600<=f<870:
        hall(f)
        im=Image.new('RGB',(480,404),'#bb543e')
        p=ImageDraw.Draw(im)
        for x in (15,236,465):p.line((x,0,x,404),'white',8)
        p.line((0,276,480,276),'white',15)
        for x,y,n,c in [(125,35+287*t(f,614,757),'27','#af84e8'),(343,35+265*t(f,626,781),'08','#2675ff')]:
            p.rounded_rectangle((x-67,y-110,x+67,y+54),17,c)
            p.text((x,y-39),n,font=font(63),anchor='mm',fill='white')
        viewer(f,824,'m','RUN CLUB','SUNDAY  /  EASY  9 AM',im,other='fan5')
    else:return race(f)
