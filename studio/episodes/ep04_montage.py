"""A day of leisure above a night of kitchen takes. Both views use the same studio clock."""
from episodes.ep04 import *
from library.actions import raise_phone
from library.party_room import link
from library.street import sign

ASSETS=Path('../studio/library/ep04')
texture('food04',Image.open(ASSETS/'food/Textures/colormap.png'),False)

@lru_cache(None)
def parts(name):
    # This subset of Kenney GLBs has one mesh, one unstrided buffer and no skeleton.
    path=ASSETS/('furniture' if name=='laptop' else 'food')/(name+'.glb')
    b=path.read_bytes()
    end=20+int.from_bytes(b[12:16],'little')
    doc=json.loads(b[20:end])
    def rows(i):
        a=doc['accessors'][i]
        view=doc['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        start=end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(b,dtype,a['count']*n,start).reshape(-1,n)
    output=[]
    for index,q in enumerate(doc['meshes'][0]['primitives']):
        attr=q['attributes']
        key='ep04_'+name+str(index)
        geo(key,rows(attr['POSITION']),rows(attr['NORMAL']),rows(attr['TEXCOORD_0']),rows(q['indices']))
        material=doc['materials'][q['material']]['pbrMetallicRoughness']
        color=''.join('%02x'%round(v*255) for v in material.get('baseColorFactor',[1,1,1])[:3])
        output.append((key,color,'food04' if 'baseColorTexture' in material else ''))
    return output

def prop(name,m):
    for key,col,tex in parts(name):draw(key,m,col,tex)

def pad(q):
    box(q,1.64,.68,.59,'282340')
    for s in [-1,1]:
        ball(q@T(s*.62,-.08,0),.73,.94,.62,'292241')
    for i,c in enumerate(['fa4e50','4fffb3','ffc033','36abff']):
        cyl(q@T(.51+.15*cos(i*pi/2),.15*sin(i*pi/2),.317)@X(90),.119,.068,.119,c)
    for a in [0,90]:box(q@T(-.51,.04,.32)@Z(a),.12,.41,.07,'958caf')

def hangout(f,u):
    t=f/30
    if f<346 or f>=556:
        room(True)
        box(T(0,5.68,-5.09),6.13,4.14,.21,'fff1bc')
        box(T(0,5.68,-4.93),5.79,3.81,.14,'152051','',1)
        ball(T(1.41,6.39,-4.82),1.1,1.1,.11,'fff3a9')
        for i in range(22):
            ball(T(-2.61+5.2*((i*13)%23)/23,4.12+3*(i%5)/5,-4.81),.05,.05,.04,'ffffff')
        for x in [-5,5]:
            box(T(x,1.2,-1.3),2,2.4,2,'b44f49','wood',2)
            cyl(T(x,3.3,-1.3),.21,1.8,.21,'fbbe69')
            draw('cyl',T(x,4.23,-1.3)@S(1.36,1.3,1.36),'ffec9e','',1)
        for s,who in [(-1,'b'),(1,'a')]:
            q=T(2.17*s,0,0)
            box(q@T(0,.59,-.24),4.18,1.18,6.32,'674357')
            box(q@T(0,1.36,-.24),4.17,.45,6.29,'fff8f0')
            box(q@T(0,1.61,1.32),4.17,.19,3.22,'e87463' if s>0 else '6e6ddd')
            ball(q@T(0,1.74,-2.11),3.42,.53,1.59,'ffe2be')
            sleep=phase(f,298+6*s,329+6*s) if f<346 else phase(f,581+14*s,629+14*s)
            bob=sin(f*.43+s)
            root=q@T(0,1.67+.64*sleep,-.52)@X(-84*sleep)@T(0,1.04+.06*bob,0)
            if f<311:
                joy=phase(f,251,274) if s>0 else 0
                a=50+120*joy+7*bob
                actor(who,root,'happy' if s>0 else 'cool' if f<262 else 'sad',nod=11*bob,arm_pose=pair(root,a))
                pad(paired_phone(root,a))
            else:
                actor(who,root,'shut' if sleep>.5 else 'laugh',arms=(32+32*bob,40-33*bob),sit=1-sleep,nod=2*bob)
                pad(q@T(s*.91,2.04,2.31)@X(-73))
                if sleep>.77:
                    for i in range(3):
                        flat(q@T(.61*i-1,3.17+.32*i+.12*sin(t*6),-1.74),1.86,.44,sign('Z','182654','ffde64'))
        camera((0,3.46-.55*phase(f,294,345) if f<346 else 3.23,-.21),10.77-.86*u,-6+13*u,8+20*(phase(f,310,346) if f<346 else phase(f,600,660)),2*sin(t*4),.82)
    else:
        garden()
        for s in [-1,1]:tree(s*7,17,1.24)
        if f<452:
            box(T(0,1.48,21),9,.39,2.77,'bc663e','wood',2)
            for x in [-3.7,3.7]:box(T(x,.69,21),.41,1.51,2.57,'13496b')
            for s,who in [(-1,'b'),(1,'a')]:
                m=T(s*2.22,2.74+.077*sin(t*11+s),21)@Y(-s*16)
                a=63+4*sin(t*6+s)
                actor(who,m,'laugh',arm_pose=pair(m,a),nod=5*sin(t*9))
                display(paired_phone(m,a),100 if s<0 else 1000,CAST[who])
            camera((0,3.74,21),10.52-1.04*u,6-11*u,6,2-4*u,.79)
        else:
            base=T(0,2.01,22)
            for s in [-1,1]:
                box(T(0,1,22+s*.64),.64,2,.31,'007cbb')
            beam=base@Z(17*sin((f-452)*pi/28))
            box(beam,11.2,.32,1.07,'f6433e')
            cyl(base@X(90),.57,1.71,.57,'ffb332')
            for s,who in [(-1,'b'),(1,'a')]:
                q=beam@T(s*4.21,.16,0)@Y(-s*72)
                box(q@T(0,.15,0),2.61,.29,1.86,'ffd446')
                actor(who,q@T(0,1.34,0),'laugh',arms=(60+20*sin(t*7),118+22*sin(t*7)),roll=8*sin(t*6))
            camera((0,3.19,22),13.64-.87*u,6-12*u,4,-3*sin(t*4),.96)
    return render()[480:1440].copy()


def tripod():
    # On the counter, with the back facing the viewer.
    m=T(-2.39,3.71,3.33)@Y(156)@S(.61)
    dslr(m,False)
    for i in range(3):
        p=T(-2.39,3.41,3.33)@Y(i*120)
        link(p[:3,3],(p@T(.58,-.89,0))[:3,3],.054,'1a2534')
    ball(T(-2.73,3.92,3.68),.106,.106,.106,'ff1b32')

def hot(f,m):
    t=f/30
    lift=phase(f,219,249)
    slurp=phase(f,246,264)
    burn=phase(f,261,273)
    flick=sin(t*23)*burn
    a=70+42*lift-72*burn
    hand=arm(m,-1,a,23)
    h=actor('j',m,'yum' if f<228 else 'wow' if f<258 else 'shut' if f<267 else 'panic',
            nod=11-15*lift+5*flick,roll=flick*5,tear=burn,sit=False,
            arms=(a,38+114*burn+19*flick),arm_pose={0:hand})
    prop('bowl',T(0,2.52,1.86)@S(3.48))
    cyl(T(0,3.25,1.86),1.69,.07,1.69,'d42f0b')
    for i in range(13):
        q=T(0,3.32,1.86)@Y(i*137)@T(.55,0,0)
        ball(q,.48,.109,.21,'ffbf34')
    for i in range(7):
        prop('pepper',T(1.42+i*.28,2.52,1.42+.72*sin(i*5))@Y(47*i)@S(3.15))
    flat(T(2.44,3.29,1.85),2.23,.51,sign('FIRE RAMEN','ca1e29','ffed8c'))
    grip=(hand@T(0,-1.51,0))[:3,3]
    lip=(h@T(0,-.244,.64))[:3,3]
    tip=np.array([-.22,3.47,1.8])*(1-lift)+(lip+[-.11,0,.11])*lift
    tip+=np.array([-.74,-1.25,.28])*burn
    axis=unit(tip-grip)
    xaxis=unit(np.cross(axis,[0.,1.,0.]))
    mat=I.copy()
    mat[:3,:3]=np.stack([xaxis,np.cross(axis,xaxis),axis],1)
    for side in [-1,1]:
        prop('chopstick',T(*tip)@mat@T(.068*side,0,-.96)@Y(-side*2)@S(3.3,3.3,4.31))
    if f<264:
        for i in range(5):
            start=tip+[.052*i,0,0]
            for j in range(1,9):
                end=tip+[.052*i+.068*sin(j+i+t*12),-(tip[1]-3.31)*(1-slurp)*j/8,(1.86-tip[2])*(1-slurp)*j/8]
                link(start,end,.028,'ffce55')
                start=end
    if burn:
        puff=burn*(1+.081*sin(t*24))
        base=h@T(0,-.256,.607)@X(33+7*flick)
        ball(base@T(0,0,.29*puff),.31*puff,.27*puff,.8*puff,'dc1b40')
        tongue=base@T(0,-.07*puff,.74*puff)@X(29)
        ball(tongue,.79*puff,.41*puff,1.18*puff,'ff3752')
        for j in range(9):
            a=j/9
            ball(tongue@T(0,.204*puff*cos(a),.59*puff*sin(a)),.024*puff,.017*puff,.093*puff,'c91d42')
        ball(tongue@T(.20*puff,.127*puff,.343*puff),.17*puff,.09*puff,.1*puff,'ffb1ac')
        for s in [-1,1]:
            for i in range(5):
                u=(t*3+i*.2)%1
                p=h@T(s*(.64+.55*u),.05+u,.11)
                ball(p,.21*(1-u),.27*(1-u),.24*(1-u),'fff7ce')

def stunt(f,m):
    t=f/30
    if f<385:
        actor('j',m,'panic',turn=18*sin(t*9),nod=-14,arms=(98+39*sin(t*9),98-39*sin(t*9)),sit=False)
        for i in range(5):
            u=((f-311)/43+i/5)%1
            prop('orange',T((u-.5)*3.3,3.36+10*u*(1-u),1.37+.18*cos(i))@Y(i*134)@S(4.39))
        for i in range(16):
            prop('orange',T((-1)**i*(1.39+.45*(i%7)),2.52,1.13+i%4*.72)@S(4.3))
    elif f<452:
        lift=phase(f,399,425)
        actor('j',m,'wow' if lift<.9 else 'happy',arms=(73+59*lift,73+59*lift),sit=False,nod=12-23*lift)
        for s in [-1,1]:
            box(T(s*1.22,3.11,1.94),.1,1.18,1.87,'bd803f')
            box(T(s*1.22,3.7,1.94)@Z(-s*(89+48*lift))@T(0,.57,0),.09,1.14,1.85,'edb77c')
            box(T(0,3.09,1.94+s*.92),2.5,1.14,.1,'e1a05c')
        flat(T(0,3.13,2.928),2,.46,sign('MYSTERY BOX','422757','fff690'))
        prop('soda-bottle',T(.06,2.64+2.77*lift,1.99)@Y(t*280)@Z(7*sin(t*10))@S(3.1))
    elif f<556:
        k=f-452
        attempt=min(2,k//35)
        dt=(k-35*attempt)/35
        a=74+46*sin(2*pi*dt)
        actor('j',m,'cool' if dt<.57 else 'panic',sit=False,arms=(a,58+29*sin(t*8)),turn=-8+20*dt,nod=-12*sin(dt*pi)+12*dt)
        q=T(-1.55+2.41*dt,3.29+2.47*4*dt*(1-dt)-.48*dt,1.55)
        prop('soda-bottle',q@Z(-450*dt)@S(2.91)@T(0,-.29,0))
        for i in range(attempt):
            prop('soda-bottle',T(1.73,2.789,2.09+i*.7)@Z(-90)@S(2.91)@T(0,-.29,0))
        box(T(2.81,3.98,1.35),2.38,1.58,.24,'2b1339')
        flat(T(2.81,4.24,1.48),2.26,.52,sign('TRY '+str(45+attempt),'ff2c45','ffffff'))
        flat(T(2.81,3.69,1.48),2.26,.52,sign('00:%05.2f'%(dt*1.17),'221639','74f7ed'))
    else:
        jump=clamp((f-588)/28)
        splash=phase(f,612,623)
        h=actor('j',m,'happy' if f<587 else 'wow' if f<614 else 'panic',arms=(71+84*splash,71+79*splash),
               sit=False,nod=13-18*sin(pi*jump)-11*splash,roll=7*sin(12*t)*splash)
        cyl(h@T(0,1.03,0),1.58,.84,1.58,'fff9e8')
        for i in (-1,0,1):ball(h@T(i*.53,1.47,0),1.13,.83,1.67,'fffdf2')
        q=T(0,2.52,1.92)
        prop('bowl',q@S(4.72))
        cyl(q@T(0,1,0),2.25,.067,2.25,'47cdff')
        prop('fish',q@T(.31*sin(t*12),.83+1.78*sin(pi*jump),0)@Z(19*sin(t*21))@Y(81+365*jump)@S(2.94))
        for i in range(52):
            z=(f-610-i%7)/30
            if z<=0:continue
            y=3.52+(7+5*sin(i*13))*z-13*z*z
            if y>2.54:
                ball(T(.86*cos(i)+z*5*sin(43*i),y,1.8+z*(i%9-4)),.17,.28,.2,'53c5ff')

def filming(f,u):
    kitchen()
    tripod()
    m=T(0,3.04+.043*sin(f*.44),0)
    if f<311:hot(f,m)
    else:stunt(f,m)
    if f<228:camera((0,3.98,1.28),8.7-1.28*u,8-12*u,10,2,.81)
    elif f<264:camera((0,4.11,.88),4.62-1.02*u,-24+17*u,13-8*u,-4+6*u,.83)
    elif f<311:camera((0,4.33,.91),3.72-.84*u,5+21*u,2-7*u,4*sin(f*.23),.89)
    elif f<385:camera((0,4.3,1.33),8.75-.56*u,15-30*phase(f,311,385),7,-3+6*u,.81)
    elif f<452:camera((0,4.57,1.47),8.76-1.13*u,-11+22*phase(f,385,452),8,3-6*u,.91)
    elif f<556:camera((.44,4.25,1.09),8.62-.48*u,5-11*phase(f,452,556),7,2*sin(f*.13),.77)
    else:camera((0,4.39,1.21),8.28-2.35*phase(f,556,642),17-21*phase(f,556,642),9-7*u,-3+5*u,.82)
    return render()[480:1440].copy()


@lru_cache(None)
def clip():
    return Image.fromarray(filming(287,.6)).resize((548,487))

def laptop(f,u):
    img=clip()
    p=phase(f,699,722)
    name='take04'+str(f)
    im=Image.new('RGB',(1100,570),'#fbf7f1')
    pen=ImageDraw.Draw(im)
    im.paste(img,(32,41))
    pen.text((823,111),'Studio',anchor='mm',font=font(70),fill='#201837')
    pen.text((823,207),'My funniest fails',anchor='mm',font=font(43),fill='#292548')
    pen.rounded_rectangle((620,293,1032,422),59,fill='#0aa774' if f>=722 else '#ef2241')
    pen.text((826,355),'UPLOADED!' if f>=722 else 'UPLOAD',fill='white',font=font(54),anchor='mm')
    pen.rounded_rectangle((620,470,1032,493),10,fill='#dddad5')
    if p:pen.rounded_rectangle((620,470,621+411*p,493),10,fill='#02ba82')
    texture(name,im)
    kitchen()
    base=T(0,2.528,1.18)@Y(180)@S(6.75)
    prop('laptop',base@T(-.3,0,0))
    flat(base@T(0,.194,-.421)@X(-24),.56,.292,name)
    a=80-25*phase(f,686,701)+25*phase(f,702,716)
    m=T(0,3.055+.044*sin(f*.42),0)
    actor('j',m,'sad' if f<656 else 'laugh' if f<681 else 'happy',nod=12+6*sin(f*.47),sit=False,
          arm_pose={0:arm(m,-1,a,16),1:arm(m,1,63,13)})
    if f>=681:box(T(0,5.51,11),24,11,.19,'bc7543','wood',2,False)
    if f<681:camera((0,4.26,.31),3.82-.84*u,-23+12*u,10,-3+6*u,.81)
    else:camera((.05,3.71,3.92),5.09-.37*phase(f,681,752),201-3*phase(f,681,752),32,1,.93)
    out=render()
    texs.pop(name).release()
    return out

def montage(f,u):
    if f>=647:return laptop(f,u)
    top=hangout(f,u)
    bottom=filming(f,u)
    im=np.vstack((top,bottom))
    im[954:966]=(255,237,206)
    cv2.circle(im,(66,1014),15,(249,44,62) if f%30<23 else (255,219,170),-1,cv2.LINE_AA)
    cv2.putText(im,'REC',(94,1029),cv2.FONT_HERSHEY_DUPLEX,1.3,(255,255,255),3,cv2.LINE_AA)
    return im

