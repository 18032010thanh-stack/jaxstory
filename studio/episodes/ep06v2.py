"""A flat pavement seen from the one spot that gives the illusion depth."""
from episodes import ep06 as v1
from bisect import bisect_right
from episodes.ep06 import sparrow,knee,sky,kit
from episodes.ep06v2_clock import *
from library.backlot import *
from episodes.sinkhole06 import bake,E,H,EXTENT
from math import atan2,degrees

def plaza(f):
    bake()
    sky()
    for i in range(-2,3):
        for j in range(-2,3):
            if not i and not j and f<533:
                artwork(f)
                continue
            draw('plane',T(i*EXTENT,0,j*EXTENT)@X(-90)@T(0,0,-.5)@S(EXTENT,EXTENT,1),
                 'ffffff','paving' if i or j else 'sinkhole',0,False)

    for i in range(-3,4):
        x=i*6.9
        kit('building-a',T(-18,0,-x)@Y(90)@S(6.8,7+i%3,6.8))
        a=T(-13,0,-x)@Y(90)
        box(a@T(0,3,0),6.84,6,2,['ffc092','f69a76','f9d98c'][i%3])
        for j in (-1,0,1):
            box(a@T(j*2,2,1),1.85,3.64,.08,'1c3651')
            box(a@T(j*2,2.5,1.05),1.7,2.35,.03,'3e7589')
            box(a@T(j*2,1.94,1.09),1.7,.08,.03,'fff8d9')
        for j in range(12):
            c='fff7dc' if j%2 else ['ed474a','159d87','fc922e'][i%3]
            box(a@T((j-5.5)*.55,4.1,1.67)@X(22),.552,.18,1.6,c)
            box(a@T((j-5.5)*.55,3.68,2.38),.552,.34,.12,c)
        lit_sign(a@T(0,5.17,1.05),3.5,.87,['BLOOM','STUDIO','CAFE'][i%3],'25344c')
    for side in (1,):
        for j in range(-2,3):
            if j in (-1,0):continue
            x,z=side*(8.4+abs(j)*.72),j*5.5
            kit('tree_blocks',T(x,0,z)@S(4.25))
            box(T(x,.32,z),2.2,.64,2.2,'bd6d46')
            box(T(x,.72,z),2.36,.17,2.36,'ffd293')
            box(T(x,.86,z),2.03,.18,1.98,'589048')
            kit('building-a',T(18*side,0,z)@Y(-90*side)@S(6.5))
    for x in (-5.7,5.7):
        box(T(x,.34,-8.7),3.8,.68,1.7,'ffc798')
        for j in range(6):ball(T(x-1.45+.58*j,1,-8.7),1,1.3+.36*cos(j*6),1.3,'4bac56')
    for i in range(-3,4):
        x=i*6.9
        kit('building-a',T(x,0,-21)@S(6.8,7+i%3,6.8))
        a=T(x,0,-16)
        box(a@T(0,3,0),6.84,6,2,['ffc092','f69a76','f9d98c'][i%3])
        for j in (-1,0,1):
            box(a@T(j*2,2,1),1.85,3.64,.08,'1c3651')
            box(a@T(j*2,2.5,1.05),1.7,2.35,.03,'3e7589')
            box(a@T(j*2,1.94,1.09),1.7,.08,.03,'fff8d9')
        for j in range(12):
            c='fff7dc' if j%2 else ['ed474a','159d87','fc922e'][i%3]
            box(a@T((j-5.5)*.55,4.1,1.67)@X(22),.552,.18,1.6,c)
            box(a@T((j-5.5)*.55,3.68,2.38),.552,.34,.12,c)
        lit_sign(a@T(0,5.17,1.05),3.5,.87,['BLOOM','STUDIO','CAFE'][i%3],'25344c')
    for i in range(-3,4):
        x=i*6.9
        kit('building-a',T(x,0,21)@Y(180)@S(6.8,7+i%3,6.8))
        a=T(x,0,16)@Y(180)
        box(a@T(0,3,0),6.84,6,2,['ffc092','f69a76','f9d98c'][i%3])
        for j in (-1,0,1):
            box(a@T(j*2,2,1),1.85,3.64,.08,'1c3651')
            box(a@T(j*2,2.5,1.05),1.7,2.35,.03,'3e7589')
            box(a@T(j*2,1.94,1.09),1.7,.08,.03,'fff8d9')
        for j in range(12):
            c='fff7dc' if j%2 else ['ed474a','159d87','fc922e'][i%3]
            box(a@T((j-5.5)*.55,4.1,1.67)@X(22),.552,.18,1.6,c)
            box(a@T((j-5.5)*.55,3.68,2.38),.552,.34,.12,c)
        lit_sign(a@T(0,5.17,1.05),3.5,.87,['BLOOM','STUDIO','CAFE'][i%3],'25344c')

    kit('tree_blocks',T(-8,0,3.4)@S(4.65))
    box(T(-8,.36,3.4),2.55,.73,2.55,'e18954')

def sight(target,width):
    dist=math.hypot(H,E-target)
    camera((0,0,target),width,0,degrees(atan2(H,E-target)),0,width/dist)
    assert np.linalg.norm(engine.eye-[0,H,E])<.0001


@lru_cache(None)
def finish_paint():
    return bake().resize((1536,1536),Image.Resampling.LANCZOS)

def artwork(f):
    # Preserve the recognizable lake and the smeared ink during the first chalk strokes.
    im=v1.puddle(min(f,241))
    base=Image.new('RGB',(1536,1536))
    pavement=texs['paving']
    if 'floor_image' not in globals():
        globals()['floor_image']=Image.frombytes('RGBA',pavement.size,pavement.read()).convert('RGB').resize(base.size)
    base=globals()['floor_image'].copy()
    cut=(166,213,1114,1040)
    base.paste(im.crop(cut),(cut[0]+128,cut[1]+128))
    if f>=325:
        x=round(1536*(.36*phase(f,325,377)+.25*phase(f,377,425)+.39*phase(f,472,532)))
        mask=Image.new('L',base.size)
        p=ImageDraw.Draw(mask)
        p.polygon([(0,0)]+[(x+int(35*sin(y*33)),y) for y in range(0,1550,8)]+[(0,1536)],255)
        base.paste(finish_paint(),(0,0),mask)
    if 'draft' in texs:texs.pop('draft').release()
    texture('draft',base)
    draw('plane',X(-90)@T(0,0,-.5)@S(EXTENT,EXTENT,1),'ffffff','draft',0,False)

# Characters return from +Z. Face camera points back along +Z, so Ziggy is screen right.
def fright(kind):
    key='face'+kind
    if key in texs:return kind
    im=Image.new('RGBA',(512,512))
    p=ImageDraw.Draw(im)
    ink='#291525'
    for x in [165,347]:
        p.ellipse((x-63,215,x+63,342),fill='white',outline=ink,width=8)
        p.ellipse((x-14,275,x+14,311),ink)
        p.ellipse((x-8,281,x-1,288),'white')
        p.arc((x-56,145,x+56,243),192,344,ink,12)
    h=52 if kind=='shriek' else 41
    p.ellipse((186,389-h,326,389+h),ink)
    p.rounded_rectangle((211,398-h,301,413-h),7,'#fff8ed')
    p.ellipse((215,395+h-31,297,386+h),'#f66675')
    texture(key,im)
    return kind

def pose(i,f):
    s=2*i-1
    walk=phase(f,582,653)
    delay=(1-i)*8
    flinch=phase(f,736+delay,747+delay)
    spring=clamp((f-745-delay)/19)
    air=sin(spring*pi)
    grab=phase(f,763,778)-phase(f,790,803)
    back=phase(f,767,796)
    fall=phase(f,790+delay,809+delay)
    skid=phase(f,784,817+delay)
    step=sin((f-582)*.34+i*pi)*min(1,1.45*(1-walk))
    lean=sin(f*.93+i)*flinch*(1-fall)
    x=(-4.17 if not i else .38)+s*(-.38*walk-.32*grab+.40*fall)
    z=9.32-(5.51 if i else 5.03)*walk+.96*spring+1.12*back+.69*skid
    # Pivot about the heels, then settle the shoulder blades onto the pavement.
    twist=-s*(4+9*grab+10*fall)
    turn=Y(180)@T(x,0,-z)@Y(twist)
    lift=.14*abs(step)+air*(.88 if i else .57)+.14*abs(sin(back*3*pi))
    a=88*fall+air*11+flinch*(1-fall)*(3.5+1.7*lean)
    m=turn@T(0,.58+lift+.095*fall,0)@X(-a)@T(0,2.43,0)
    return m,step,flinch,air,grab,fall,back,lean

def duo(f):
    for i in (0,1):
        s=i*2-1
        m,k,panic,air,grab,fall,back,tremble=pose(i,f)
        mood='laugh' if f<644 else 'cool'
        if f>=737 and not panic:mood='wow'
        if panic>0:mood=fright('shriek' if panic>.21 and fall<.87 else 'alarm')
        if fall>.96 and f>826:mood='panic'
        glance=phase(f,642,674)
        head=9+12*glance+6*sin(f*.33)*(1-glance)-panic*34+8*abs(tremble)+fall*38
        nod=39*sin(f*.51+i)*panic*(1-fall)
        arms=[21+23*k,21-23*k]
        for j in range(2):
            arms[j]+=panic*(104+(-1)**j*nod+20*air-68*fall)+glance*(1-panic)*(27 if j==i else 3)
        poses={}
        if grab:
            poses[1-i]=arm(m,-s,arms[1-i]*(1-grab)+86*grab,8*grab)
        leg=30*k+(1-fall)*panic*(s*air*42+32*sin(4*pi*back))+fall*13*sin(.45*f)
        actor('ab'[i],m,mood,sit=False,nod=head,turn=-s*(7+21*grab)+4*tremble,
              roll=4*tremble+air*s*9,leg=leg,arms=arms,arm_pose=poses,
              out=(10+18*panic,10+12*panic))
        if .24<panic and fall<.3:
            # Small sweat beads on the outer temple, away from the glasses.
            u=clamp((f-740-8*(1-i))/23)
            if 0<u<1:
                for j in range(2):
                    q=m@T(s*(.83+u*(.39+.35*j)),1.5+sin(u*pi)*(.81+.41*j),.48)
                    ball(q,.14,.24*(1-u)+.06,.13,'81e3ff')

def shoe_pose(f):
    lift=phase(f,660,679)
    extend=phase(f,704,721)
    recoil=phase(f,728,740)
    a=lift*(25+9*extend+2.1*sin(f*1.13)*extend)-21*recoil
    return T(.62+.12*lift,2.,4.18-.29*lift+.45*recoil)@Y(191+7*lift)@X(-a)@T(0,-2,0)

def shoe(f):
    q=shoe_pose(f)
    box(q@T(0,2.42,0),.989,4.04,.99,'ea3b4d')
    box(q@T(0,.2,.03),.995,.4,1.08,'fff8ee')
    box(q@T(0,.245,.397),1.002,.452,.827,'fffaf0')
    box(q@T(0,.049,.158),1.024,.102,1.346,'d9d6d3')
    for i in range(3):
        box(q@T(0,.485,.488+.098*i),.59,.032,.033,'d2c9bd')
    if f<682:
        box(T(-.47,2.22,4.21),.989,3.66,.99,'ea3b4d')
        box(T(-.47,.2,4.18),.995,.4,1.08,'fff8ee')
        k=phase(f,660,682)
        camera((.23,.67,3.68-.89*k),2.8+.34*k,94,15+11*k,-3,.86)
    else:
        k=phase(f,705,727)
        recoil=phase(f,728,738)
        camera((-.08,.095,1.51+.41*k-.31*recoil),4.50-.46*k+.64*recoil,-12,54+4*k,2*k,.91)

def return_shot(f):
    duo(f)
    u=phase(f,582,653)
    camera((1.83,3.33,9.32-5.34*u),8.46-.36*u,180,4,0,.74)

def stand():
    # Single phone on the far side of the square, facing the returning pair.
    mark=Y(180)@T(0,v1.EY,v1.EZ)@X(-v1.ANGLE)
    phone(mark,mode='off',w=1.34)
    for i in range(3):
        a=2*pi*i/3
        link((0,2.5,-v1.EZ),(1.22*sin(a),.03,-v1.EZ+1.22*cos(a)),.061,'26243b')
    cyl(T(0,(v1.EY+1.43)/2,-v1.EZ),.138,v1.EY-3.57,.138,'262337')
    box(mark@T(0,-1.25,0),1.31,.27,.29,'141629')
    link((0,v1.EY-1.15,-v1.EZ),point(mark,0,-1.22,0),.094,'212735')
    ball(mark@T(.34,1.04,-.105),.073,.073,.056,'ff3030')
    return mark

def setup_camera(f,u):
    stand()
    if f<325:
        camera((0,v1.EY-.24,-v1.EZ),3.41-.85*u,0,-18,0,.85)
    elif f<472:
        a=sin(f*.48)*(1-u)
        m=Y(180)@T(-2.34,3.07+.17*abs(a),3.5+5.87*u)@Y(15+86*u)
        actor('j',m,'wow',leg=31*a,arms=(22-52*a,22+52*a),sit=False,nod=-18*u)
        camera((1.61,3.21+u,-5.84-3.16*u),6.3-1.25*u,69,10,0,1.03)
    else:
        actor('j',Y(180)@T(-2.32,3.04,9.91)@Y(128+33*u),'smile',turn=-18+31*u,nod=-22+17*u,sit=False,arms=(30,97+44*sin(u*8)))
        camera((1.23,4.78,-9.71),4.96-1.46*u,-2,5,0,.72)

def phone_shot(f,u):
    plaza(f)
    return_shot(f)
    im=Image.fromarray(render()).resize((540,1040))
    p=ImageDraw.Draw(im)
    p.rounded_rectangle((21,29,163,85),radius=13,fill='#e41a36')
    p.text((92,57),'● REC',font=font(30,False),anchor='mm')
    p.ellipse((223,923,317,1017),'#f12438','#fffafa',9)
    if 'screen62' in texs:texs.pop('screen62').release()
    texture('screen62',im)
    plaza(f)
    duo(f)
    mark=stand()
    flat(mark@T(0,0,.061),1.24,2.405,'screen62')
    actor('j',Y(180)@T(-2.04,3.05,8.62)@Y(33),'smile',turn=-9,nod=-12,sit=False,arms=(10,27+9*sin(.19*f)))
    camera((1.14*(1-u),v1.EY-.81*(1-u),-v1.EZ),4.11-2.78*u,180+5*(1-u),21+11*u,0,.91)

def revelation(f,u):
    m=knee(-1.56,-3.44,56,7)
    h=arm(m,-1,45+16*sin(pi*u),16)
    actor('j',m,'smile',sit=False,nod=4+7*u,turn=-4+21*u,arm_pose={0:h},arms=(0,20),kneel=T(-1.56,0,-3.44)@Y(56))
    cyl(h@T(-.08,-.77,.37)@Z(-37),.182,1.49,.162,'fffce1')
    k=(f-836)/15.
    q=T(.15,.36*abs(sin(pi*k)), -3.05+6.72*k/3)@Y(-73)
    for foot in (-.19,.19):
        ball(q@T(.12,.002,foot),.24,.006,.104,'251a16')
    sparrow(q,f*.43)
    for j,c in enumerate(['ffeebd','ff876a','8ad8ff','fffefa']):
        cyl(T(.78+j*.23,.053,-3.85+.095*sin(j*7))@Y(18+j*5)@X(90),.103,.63,.103,c)
    camera((0,1.04,-.67),9.04+.40*u,85,13,0,.72)

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=phase(f,CUTS[i],CUTS[i+1])
    if 627<=f<660:
        phone_shot(f,u)
        return render()
    plaza(f)
    if f<162:v1.opening(f,u)
    elif f<303:v1.loss(f,u)
    elif f<325 or 425<=f<472 or 533<=f<582:setup_camera(f,u)
    elif f<582:
        v1.paintwork(f,u)
        if f<377:camera((-.81,.43,-.52),6.85-1.92*u,5,63,0,.78)
    elif f<627:return_shot(f)
    elif f<682:shoe(f)
    elif f<705:sight(1.08+.12*u,5.98-.62*phase(f,682,705))
    elif f<737:shoe(f)
    elif f<766:
        duo(f)
        if f<750:
            k=phase(f,737,751)
            camera((.02,4.61+.66*k,4.16+.52*k),3.56-.66*k,174,11-10*k,3,.73)
        else:
            k=phase(f,750,765)
            camera((3.79,4.72+.62*k,4.58+.72*k),3.46-.53*k,185,12-9*k,-3,.73)
    elif f<836:
        duo(f)
        k=phase(f,766,818)
        camera((1.88,3.86-2.28*k,4.97+3.87*k),7.95+2.46*k,180+6*k,6+31*k,0,.89)
    elif f<882:revelation(f,u)
    elif f<912:v1.ending(f+223,u)
    elif f<1003:
        v1.crowd(f-85 if f<962 else 841+(f-962)*.46)
        camera(v1.MARK,8.35-.18*u,0,v1.ANGLE,0,v1.LENS)
    elif f<1128:v1.result(f-76,u)
    else:v1.ending(1140+(f-1128)*29/41,u)
    return render()
