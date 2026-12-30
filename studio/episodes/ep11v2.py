"""Sixth grade POV. A paper crown, an amber court and a classroom welcome."""
from episodes.pov import *
from episodes import ep11v2_clock as clock
from episodes.ep11v2_clock import CLICK,REVEAL
from stage import school

def crown(h,gold=True):
    base=h@T(0,.93,-.04)@Z(-5)
    shade='ffbe38' if gold else 'ffefbd'
    cyl(base,1.75,.28,1.75,shade)
    for i in range(10):
        m=base@Y(i*36)@T(0,0,.8)
        box(m@T(0,.175,0)@Z(45),.443,.443,.095,shade)
        if gold:
            ball(m@T(0,.48,0),.105,.105,.105,'fff7b2')
            box(m@T(0,.02,.09)@Z(45),.144,.144,.08,'00babf' if i else 'ed2947')
            lit(m@T(0,-.11,.033),.54,.04,.081,'fff6b6')
        else:box(m@T(0,.04,.065),.25,.035,.03,'b4915e')

def board(f):
    a=180*pulse(f,33,43,48,56)
    m=T(0,3.57,1.6)@Y(a)@Z(2*sin(f*.58))
    box(T(0,1.54,1.6),.13,3.08,.15,INK)
    cyl(T(0,.055,1.6),1.03,.11,1.03,INK)
    for b,txt,c in [(0,'GRADE 6','106160'),(180,'GRADE 1','db3846')]:
        label(m@Y(b)@T(0,0,.065),txt,3.06,1.03,c,'fff2ca')

def classroom(f):
    school(True,overhead=True)
    label(T(0,5.65,-4.68),'WELCOME',9.1,1.95,'135354','fff5c9')
    if f<32:
        j,m,h=fall(f)
        s=len(engine.queue)
        k=sin(pi*u(f,0,23))
        head=person('j',j,'shut' if f<3 or 21<=f<25 else 'panic' if f<21 else 'sad',
                    turn=12+29*t(f,21,32),arm_pose={0:brace_arm(j,f)},arms=(0,45+103*k),out=(8,13))
        for i,q in zip([1,3],legs(j,f)):
            record_limb(q)
            replace_part(s+i,q)
        crown(head,False)
        person('a',m,'cool' if f<13 else 'laugh',turn=-23,nod=12+5*sin(.43*f),arm_pose={0:h})
        label(T(0,3.52,-4.8),'GRADE 6',4.13,1.21,'106160')
        a=t(f,1,26)
        lens(camera,(.71-3.15*a,3.67-1.17*a,.4),10.91-4.55*a,28-12*a,10+7*a,-5+6*a+3*sin(f*.59)*exp(-f/9))
    elif f<48:
        board(f)
        m=pose(2.38,.19,-29)
        person('b',m,'laugh',turn=-18,nod=13+9*sin(.55*f),hands={0:(1.5*cos(radians(180*t(f,33,43))),3.57,1.59)},arms=(0,52))
        lens(camera,(.67,3.76,.5),6.68-.64*u(f,32,48),8-9*u(f,32,48),7)
    elif f<75:
        a=t(f,51,68)
        j=pose(-2.54,.4,64,sit=1-a)
        h=person('j',j,'sad' if f<59 else expression(.75,t(f,60,70),1),turn=12,nod=15*sin(pi*u(f,60,69))-8*(1-a),sit=1-a)
        crown(h,False)
        n=pose(2.58,0,-62)
        salute=t(f,54,60)
        arm1=arm(n,1,66+97*salute,-14*salute)
        sleeve=arm(n,0,81,4)
        person('n',n,'smile' if f<64 else 'happy',turn=-21,nod=16*(1-a),arm_pose={1:arm1,0:sleeve})
        box(sleeve@T(0,-1.15,0)@X(81)@Y(18*t(f,66,74)),.64,1.06,.1,INK)
        lit(sleeve@T(0,-1.23,.33),.13,.12,.1,'fe393e')
        if f<61 or f>=69:board(f)
        if f<61:lens(camera,(1.02,3.76,.62),6.6-1.11*t(f,48,60),-20,4)
        elif f<69:lens(camera,(-2.54,4.62-1.5*(1-a),.4),3.46-.6*t(f,61,69),53,-4)
        else:lens(camera,(0,3.76,.4),8.94+.4*t(f,69,75),-3,5)
    else:
        a=t(f,75,92)
        k=sin(2*pi*u(f,75,93))
        j=pose(-2.54+1.94*a,.4-2.6*a,64+101*a,k)
        h=person('j',j,'cool',turn=23*(1-a),step=k)
        crown(h,False)
        for s in (-1,1):
            lit(T(s*(2.08+.62*a),4,-3.87),4.1,8,.45,'17213e')
            lit(T(s*(.06+.62*a),4,-3.53),.12,8,.08,'fff3ad')
        lit(T(0,4,-4.31),5.5,8,.25,'fff2b8')
        board(f)
        lens(camera,(-2.54+1.94*a,3.8,.4-2.6*a),6.6-2.11*a,-14-16*a,2,-5+6*a)

def court(f):
    firmament()
    draw("starsphere",T(0,5,9)@Y(.043*f)@S(28),"ffffff","dusk",1,False)
    if 141<=f<184:
        flat(T(0,10,29.8)@Y(180),68,44,"dusk")
    # Axial dais and runner, staggered inset gold trim, open roof for the last crane.
    box(T(0,-.55,10),36,.7,48,'16112c')
    for k in range(6):
        z=6.5-k*.76
        box(T(0,.15+k*.35,z-6),15,.35,12,'39213a')
        lit(T(0,.286+k*.35,z+.011),14.96,.045,.03,'ffbd49')
        box(T(0,.338+k*.35,z-6),7.45,.026,12.03,'c91a3e')
    box(T(0,-.097,20),7.45,.194,27,'ba153a')
    for s in (-1,1):
        lit(T(s*3.59,.017,20),.103,.024,27,'ffcc65')
        for i in range(8):
            m=T(s*12.73,0,-4+i*5.1)
            box(m@T(0,5,0),1.5,10,1.5,'261732')
            for j in [-1,1]:
                lit(m@T(j*.69,5,.76),.063,10,.06,'f5a338')
            for y in (1,9.3,9.72):
                box(m@T(0,y,0),2,.29,2,'cf8937')
            lit(m@T(0,10.7,0)@Y(f*1.5)@Z(45),.79,.79,.79,'ffeebc')
            if i%2==0:
                box(m@T(-s*1.88,6.32,0),2.13,6.6,.14,'831640')
                label(m@T(-s*1.88,6.48,.11),'VI',1.6,1.55,'831640','ffcd59')
    if 141<=f<184:
        for i in range(92):lit(T(18*sin(i*51.03),13+11*sin(i*32.73),33),.077,.077,.077,"ffeabe")
        return
    # Behind the dais, framed sunrise and rotating clockwork spokes.
    m=T(0,6.88,-4.3)
    for i in range(36):
        ray=m@Z(i*10+f*.17)
        lit(ray@T(0,8,0),.11 if i%3 else .27,9 if i%2 else 12,.16,'ffae37')
    for r in (5.6,6.05,8.41,8.62):hoop(m,r,.105,'ffde78')
    for j in range(5):
        lit(T(0,8.44,-3.11+j*.09),10.7-.9*j,14.6-.48*j,.07,('bf592a','ff921d','ffbe41','ffe985','fffbe0')[j])
    if 'gold_ray' not in texs:
        x=np.linspace(-1,1,512)[None,:]
        y=np.linspace(-1,1,768)[:,None]
        q=np.minimum(1,.23+.42*abs(x)+.29*y*y+.08*np.cos(21*x+4*y)+.11*np.sin(8*x-3*y))
        col=np.array([152,48,16])+np.array([111,150,52])*q[:,:,None]
        texture('gold_ray',Image.fromarray(np.clip(col,0,255).astype('uint8')))
    flat(T(0,8.44,-2.58),7.29,12.21,'gold_ray')
    for r in [2.86,3.07]:hoop(T(0,6.98,-2.45),r,.048,'ffe984')
    for k in range(24):
        lit(T(0,6.98,-2.36)@Z(k*15+f*.42)@T(0,3.4,0),.04,.41,.06,'ffdf87')
    for s in [-1,1]:
        for k in range(3):
            x=5.44+.6*k
            box(T(s*x,8.26,-2.16),.55,15.28,.82,'aa561b')
            lit(T(s*x,8.26,-1.73),.105,15.28,.06,'fff69d')
        if f<112:
            a=t(f,92,111)
            box(T(s*(2.65+5.22*a),8.33,-1.46),5.2,14.86,.33,'291935')
            lit(T(s*(.13+5.22*a),8.33,-1.25),.13,14.86,.18,'ffcc50')
    box(T(0,16.07,-2.3),14.48,.89,1.03,'ad5626')
    label(T(0,16.0,-1.7),'VI',4.5,3.2,'672042','ffde75')

def royal(f):
    v=t(f,187,216)
    j=T(0,5.15+.046*sin(f*.21),.12)@Y(-9+11*v)
    h=person('j',j,expression(.7+.3*v,.46+.54*v,.6*sin(f*.08)),turn=8-12*v,nod=-4-8*v,arms=(9,13),out=(12,10))
    crown(h)
    if 184<=f<231:return
    for s,who in [(-1,'a'),(1,'b')]:
        a=t(f,234+(s+1)*4,247+(s+1)*4)
        m=T(s*4.65,5.15,.65)@Y(-s*14)
        i=int(s>0)
        stick=arm(m,i,66+17*a,5)
        h=person(who,m,'cool',turn=-s*6,nod=3+7*a,arm_pose={i:stick})
        tip=pt(stick,0,-.84,0)
        pole=T(*tip)@Z(-s*(13-13*a))
        cyl(pole,.127,7.5,.127,'cb812c')
        lit(pole@T(0,4.04,0)@Z(45),.68,.68,.14,'fff49b')
        for side in (-1,1):
            box(m@T(side*1.52,1,0),1.2,.33,1.25,'e59927')
            box(m@T(side*1.52,.81,0),1.16,.105,1.26,'fff1a8')
        box(m@T(0,.18,.54)@Z(45),.83,.83,.08,'fcc55a')
        box(m@T(0,.18,.61)@Z(45),.45,.45,.09,'9d2047')

def ranks(f):
    for row in range(5):
        for s in (-1,1):
            b=t(f,142+row*5+(s+1)*2,154+row*5+(s+1)*2)
            w=['n','lead_m','k','lead_f'][(row+(s+1))%4]
            x=s*(5.65+.26*(row%2))
            m=T(x,3.05-1.4*b,8.6+row*4.34)@Y(180+s*29)@T(0,-.96,0)@X(43*b)@T(0,.96,0)
            start=len(engine.queue)
            person(w,m,'wow' if b<.35 else 'shut',nod=21*b-14,arms=(4+42*b,19+34*b),out=(6,7))
            for i,side in enumerate((-1,1)):
                leg=T(x,2.05-1.4*b,8.6+row*4.34)@Y(180+s*29)@T(side*.5,0,0)@X(89*b)@T(0,-1,0)
                record_limb(leg)
                if w.startswith('lead'):replace_part(start+1+2*i,leg)
                else:
                    replace_part(start+1+5*i,leg@T(0,.18,0)@S(.989,1.64,.99))
                    replace_part(start+2+5*i,leg@T(0,-.8,.03)@S(.995,.4,1.08))

def procession(f):
    court(f)
    royal(f)
    if not 184<=f<231:ranks(f)
    confetti(f,1e4,146)
    if f<141:
        a=t(f,93,143)
        lens(camera,(0,5.93-.85*a,.6),13.5+5.7*a,-7+13*a,2+4*a,-11+10*a,.75)
    elif f<184:
        a=t(f,141,184)
        lens(camera,(0,4.1,7.02+4.27*a),13.2+3.5*a,171+21*a,12+17*a,3-5*a,.78)
    elif f<231:
        a=t(f,184,231)
        lens(camera,(0,6.51+.29*a,.12),5.97-3.38*a,-16+28*a,-21+13*a,-5+7*a,.63)
    elif f<270:
        a=u(f,231,270)
        lens(camera,(0,6.32-.91*a,0),3.45+13.48*a**1.28,9-13*a,-8+13*a,-2+3*a,.75)
    else:
        a=u(f,351,390)
        lens(camera,(0,5.1+.92*a,2+6*a),14.64+11.72*a,-9+17*a,6+13*a,-4+5*a,.92)

@lru_cache(None)
def still():
    procession(204)
    return Image.fromarray(render()).crop((0,426,1080,1306)).resize((460,375))

def phone_tap(f):return tap_record(f,279)

@lru_cache(None)
def caption():
    im=Image.new('RGBA',(1080,325))
    d=ImageDraw.Draw(im)
    for i,line in enumerate(('POV: You finally make it','to 6th grade')):
        n=(66,87)[i]
        d.text((540,112+i*92),line,anchor='mm',font=font(n),fill='white' if not i else '#ffdb67',stroke_width=8,stroke_fill='#130e23')
    return np.asarray(im)

def frame(f):
    poster=still() if 270<=f<289 else None
    reset()
    if f<93:classroom(f)
    elif 270<=f<351:
        school(True)
        display(camera,f,clock,279,poster,'GRADE 6  /  DAY 1','NEXT   /   DAY 2')
        return render()
    else:procession(f)
    im=render()
    if f>=93:im=grade(im,.49)
    if 91<=f<=96:
        v=.78-.21*abs(f-93)
        im=cv2.convertScaleAbs(im,alpha=1-v,beta=255*v)
    layer=caption()
    alpha=layer[:,:,3:].astype('f')/255
    im[:325]=im[:325]*(1-alpha)+layer[:,:,:3]*alpha
    return im
