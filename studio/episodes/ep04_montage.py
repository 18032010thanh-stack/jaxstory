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
            sleep=phase(f,312+4*s,337+4*s) if f<346 else phase(f,581+14*s,629+14*s)
            bob=.19*sin(f*.19+s)*(1-sleep)
            root=q@T(0,1.67+.64*sleep,-.52)@X(-84*sleep)@T(0,1.04+.06*bob,0)
            if f<311:
                joy=phase(f,251,274) if s>0 else 0
                a=52+14*joy+6*bob-23*phase(f,292,310)
                actor(who,root,'happy' if s>0 else 'cool' if f<262 else 'sad',nod=7*bob-8*joy,arm_pose=pair(root,a))
                hold=paired_phone(root,a)
                drop=phase(f,293,310)
                pos=hold[:3,3]*(1-drop)+np.array([2.17*s+s*.91,2.04,2.31])*drop
                pad(T(*pos)@X(-7-66*drop))
            else:
                actor(who,root,'shut' if sleep>.5 else 'laugh',arms=(32+22*bob,40-23*bob),sit=1-sleep,nod=2*bob)
                pad(q@T(s*.91,2.04,2.31)@X(-73))
                if sleep>.77:
                    for i in range(3):
                        flat(q@T(.61*i-1,3.17+.32*i+.12*sin(t*6),-1.74),1.86,.44,sign('Z','182654','ffde64'))
        camera((0,3.46-.55*phase(f,294,345) if f<346 else 3.23,-.21),10.08,0,8+18*(phase(f,297,344) if f<346 else phase(f,585,638)),0,.78)
    else:
        garden()
        for s in [-1,1]:tree(s*7,17,1.24)
        if f<452:
            box(T(0,1.48,21),9,.39,2.77,'bc663e','wood',2)
            for x in [-3.7,3.7]:box(T(x,.69,21),.41,1.51,2.57,'13496b')
            for s,who in [(-1,'b'),(1,'a')]:
                m=T(s*2.22,2.74+.017*sin(t*5+s),21)@Y(-s*16)
                a=62+1.5*sin(t*5+s)
                actor(who,m,'laugh',arm_pose=pair(m,a),nod=3*sin(t*4))
                display(paired_phone(m,a),100 if s<0 else 1000,CAST[who])
            camera((0,3.74,21),9.18,0,6,0,.79)
        else:
            base=T(0,2.01,22)
            for s in [-1,1]:
                box(T(0,1,22+s*.64),.64,2,.31,'007cbb')
            beam=base@Z(12*sin((f-452)*pi/40))
            box(beam,11.2,.32,1.07,'f6433e')
            cyl(base@X(90),.57,1.71,.57,'ffb332')
            for s,who in [(-1,'b'),(1,'a')]:
                q=beam@T(s*4.21,.16,0)@Y(-s*72)
                box(q@T(0,.15,0),2.61,.29,1.86,'ffd446')
                actor(who,q@T(0,1.34,0),'laugh',arms=(45+7*sin(t*4),77+11*sin(t*4)),roll=1.8*sin(t*6))
            camera((0,3.19,22),12.49,1,4,0,.88)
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
    burn=phase(f,267,279)
    flick=sin((f-267)*.42)*burn*(1-phase(f,282,301))
    a=70+42*lift-72*burn
    hand=arm(m,-1,a,23)
    h=actor('j',m,'yum' if f<228 else 'wow' if f<258 else 'shut' if f<267 else 'panic',
            turn=-16*burn,nod=11-15*lift+4*flick,roll=flick*2,tear=burn,sit=False,
            arms=(a,38+95*burn+6*flick),arm_pose={0:hand})
    prop('bowl',T(0,2.52,1.86)@S(3.48))
    cyl(T(0,3.25,1.86),1.69,.07,1.69,'d42f0b')
    for i in range(13):
        q=T(0,3.32,1.86)@Y(i*137)@T(.55,0,0)
        ball(q,.48,.109,.21,'ffbf34')
    for i in range(13):
        prop('pepper',T(1.24+i%7*.28,2.52+.19*(i//7),1.42+.72*sin(i*5))@Y(47*i)@S(3.68))
    flat(T(2.44 if f<228 else 3.95,3.29,1.85),2.23,.51,sign('FIRE RAMEN','ca1e29','ffed8c'))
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
        puff=burn*(1+.12*sin(pi*phase(f,268,289)))
        base=h@T(0,-.256,.607)@X(23+3*flick)
        ball(base@T(0,0,.29*puff),.31*puff,.27*puff,.8*puff,'dc1b40')
        tongue=base@T(0,-.08*puff,.74*puff)@X(21)
        ball(tongue,.64*puff,.305*puff,1.26*puff,'ff3752')
        for j in range(9):
            a=j/9
            ball(tongue@T(0,.153*puff*cos(a),.54*puff*sin(a)),.024*puff,.017*puff,.093*puff,'c91d42')
        ball(tongue@T(.20*puff,.127*puff,.343*puff),.17*puff,.09*puff,.1*puff,'ffb1ac')
        for s in [-1,1]:
            ball(h@T(s*.36,-.16,.49)@Y(s*35),.29*burn,.13*burn,.066,'f6583d')
            for i in range(5):
                u=(t*3+i*.2)%1
                p=h@T(s*(.64+.55*u),.05+u,.11)
                ball(p,.21*(1-u),.27*(1-u),.24*(1-u),'fff7ce')

def fruit(f):
    # One miss on the rim, then a clean bucket. The pot stays put.
    second=f>=346
    start=346 if second else 311
    r=start+10
    throw=phase(f,start+2,r+2)
    relax=phase(f,r+2,r+14)
    x=-1.84
    m=T(x,3.025,0)@Y(16)
    a=57+54*throw-63*relax
    hand=arm(m,1,a,-6)
    reaction=phase(f,r+16,r+23)
    actor('j',m,('happy' if second else 'sad') if reaction>.3 else 'cool',sit=False,
          turn=11+19*throw,nod=-12*sin(pi*phase(f,r,r+17))+7*reaction,
          arms=(18+119*reaction*second,0),arm_pose={1:hand})
    prop('pot',T(2.58,2.52,1.82)@Y(90)@S(3.28))
    flat(T(2.59,3.03,2.93),1.54,.37,sign('1 / 2' if f>=375 else '0 / 2','123343','ffca37'))
    for i in range(8):
        prop('orange',T(-1.6+(i%4)*.74,2.52,2.25+(i//4)*.72)@S(4.18))
    def release(k):
        aa=57+54*phase(k,start+2,r+2)
        return (arm(m,1,aa,-6)@T(0,-1.35,0))[:3,3]
    t=clamp((f-r)/17)
    dest=np.array([2.58 if second else 1.53,3.95,1.82])
    pos=release(min(f,r))*(1-t)+dest*t+[0,7.3*t*(1-t),0]
    if f>r+17:
        v=clamp((f-r-17)/9)
        pos+=np.array([0 if second else -1.14,(-1.06*v*v if second else .67*v-1.73*v*v),.13*v])
    prop('orange',T(*pos)@Y(295*t)@S(4.25)@T(0,-.084,0))
    if second:prop('orange',T(.39,2.52,1.95)@S(4.25))

def chop(f,m):
    # Six cuts. The leading edge advances by one slice per stroke.
    hits=range(396,427,6)
    tap=sum(1-phase(abs(f-k),0,3) for k in hits)
    win=phase(f,427,438)
    hand=arm(m,1,103-23*tap-21*win,5)
    actor('j',m,'happy' if f>=432 else 'cool',sit=False,arm_pose={1:hand},
          arms=(32+91*win,0),turn=16*win,nod=13+3*tap-17*win)
    prop('cutting-board',T(.21,2.52,1.99)@S(3.94))
    # The Kenney mesh lies on its side, with the handle along positive X.
    grip=(hand@T(0,-1.39,0))[:3,3]
    prop('cooking-knife-chopping',T(*grip)@X(90)@S(3.1)@T(-.215,-.02,.044))
    advance=sum(phase(f,k,k+5) for k in hits)
    for i in range(7):
        d=clamp(advance-i)
        z=1.73-.194*i+.194*min(advance,i)
        pos=np.array([.34,3.06,z])*(1-d)+np.array([-.54+.61*(i%3),2.856,2.31+.63*(i//3)])*d
        q=T(*pos)@T(0,.21*sin(pi*d),0)@X(90-90*d)
        cyl(q,.59,.19,.59,'287647')
        for s in (-1,1):cyl(q@T(0,.096*s,0),.49,.006,.49,'bde982')
    box(T(2.97,3.35,1.71),2.19,1.66,.21,'28223b')
    flat(T(2.97,3.79,1.83),2.06,.48,sign('6 SLICES' if f<426 else 'DONE!','ce2845' if f<426 else '00975f','ffffff'))
    flat(T(2.97,3.15,1.83),2.04,.48,sign('00:%05.2f'%(clamp((f-390)/36)*1.2),'211b32','ffdc69'))

def launch(m,f):
    a=83+31*phase(f,0,13)-80*phase(f,14,28)
    return arm(m,-1,a,5)

def flip_pose(f):
    second=f>=499
    k=f-(499 if second else 452)
    m=T(0,3.02,0)
    start=(launch(m,min(11,k))@T(0,-1.33,0))[:3,3]
    t=clamp((k-11)/21)
    if not second:
        pos=start*(1-t)+np.array([1.24,2.81,1.76])*t+[0,9.15*t*(1-t),0]
        after=clamp((k-32)/9)
        return pos+[.42*after,.17*sin(pi*after),0],-450*t
    # The tilted base clips the hair. The last quarter turn ends upright.
    apex=np.array([.24,5.94,.62])
    pos=start*(1-t)+apex*t+[0,5.48*t*(1-t),0]
    v=clamp((k-32)/13)
    pos=pos*(1-v)+np.array([1.04,3.353,1.94])*v+[0,1.39*v*(1-v),0]
    return pos,-284*t-76*v

def bottle(f):
    k=f-(499 if f>=499 else 452)
    m=T(0,3.02,0)
    hit=phase(f,530,535)*(1-phase(f,537,544))
    smile=phase(f,544,551)
    face='cool' if k<28 else 'sad' if f<499 else 'shut' if f<537 else 'wow' if f<548 else 'happy'
    actor('j',m,face,sit=False,turn=-9+21*phase(k,9,32),nod=-15*sin(pi*phase(k,9,34))+14*hit+6*phase(k,33,44),
          arm_pose={0:launch(m,k)},arms=(0,21+113*hit+122*smile))
    pos,angle=flip_pose(f)
    prop('soda-bottle',T(*pos)@Z(angle)@S(2.87)@T(0,-.29,0))
    if f>=499:prop('soda-bottle',T(2.25,2.785,2.69)@Z(-90)@S(2.87)@T(0,-.29,0))
    flat(T(3.06,4.02,1.46),2.22,.59,sign('TRY 46' if f<499 else 'TRY 47','d82f3f','ffffff'))
    if f>=544:flat(T(3.06,3.38,1.46),2.15,.51,sign('LANDED!','00995f','fff5bf'))

def chef(f,m):
    rise=phase(f,579,605)
    flop=phase(f,610,630)
    startle=phase(f,591,607)
    h=actor('j',m,'happy' if f<583 else 'wow' if f<605 else 'panic' if f<629 else 'shut',
            arms=(54+70*startle,56+73*startle),sit=False,nod=9-18*rise+26*flop,roll=6*flop)
    cyl(h@T(0,.95,0),1.5,.68,1.5,'fff9e8')
    for i in (-1,0,1):ball(h@T(i*.46,1.27,0),1.06,.66,1.43,'fffdf2')
    q=T(0,2.52,1.92)
    prop('bowl',q@S(4.72))
    cyl(q@T(0,1,0),2.25,.067,2.25,'47cdff')
    swim=np.array([.13*sin(f*.26),3.36,1.94])
    brim=(h@T(.27,.82,.81))[:3,3]
    fish=swim*(1-rise)+brim*rise+[.63*sin(rise*pi),1.47*sin(rise*pi),0]
    fish=fish*(1-flop)+swim*flop
    prop('fish',T(*fish)@Z(13*sin(f*.51)+35*rise)@Y(81+180*rise)@S(2.98)@T(0,-.15,0))
    for i in range(48):
        z=(f-585-i%7)/30 if f<621 else (f-623-i%6)/30
        if z<=0:continue
        y=3.52+(7+4*sin(i*13))*z-13*z*z
        if y>2.54:ball(T(.7*cos(i)+z*4*sin(43*i),y,1.8+z*(i%9-4)),.12,.24,.12,'53c5ff')

def filming(f,u):
    kitchen()
    tripod()
    m=T(0,3.04+.011*sin(f*.15),0)
    if f<311:
        hot(f,m)
        if f<228:camera((0,4.03,1.24),8.07-.36*u,0,10,0,.77)
        elif f<264:camera((0,4.09,.98),4.96-.32*u,-7,11,0,.76)
        else:camera((0,4.24,.92),4.38-.37*u,17,3,0,.74)
    elif f<385:
        fruit(f)
        camera((.01,4.22,1.28),8.92-.31*phase(f,311,385),0,6,0,.74)
    elif f<452:
        chop(f,m)
        camera((.44,3.89,1.33),8.12-.36*phase(f,385,452),0,14,0,.73)
    elif f<556:
        bottle(f)
        camera((.16,4.39,1.15),8.91-.38*phase(f,452,556),0,6,0,.75)
    else:
        chef(f,m)
        camera((0,4.46,1.21),8.15-1.32*phase(f,588,620),0,8,0,.79)
    return render()[480:1440].copy()

@lru_cache(None)
def clip():
    return Image.fromarray(filming(607,.6)).resize((548,487))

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
    for r in range(4):
        for i in range(11):
            box(T((i-5)*.298,2.764,2.28+r*.282),.265,.041,.245,'223340')
    box(T(0,2.755,1.69),1.18,.035,.64,'415163')
    a=93-16*phase(f,685,697)+16*phase(f,698,710)
    m=T(0,3.035+.012*sin(f*.142),0)
    actor('j',m,'sad' if f<656 else 'laugh' if f<681 else 'happy',nod=10+2*sin(f*.147),sit=False,
          arm_pose={0:arm(m,-1,a,16),1:arm(m,1,81,13)})
    if f>=681:box(T(0,5.51,11),24,11,.19,'bc7543','wood',2,False)
    if f<681:camera((0,4.26,.31),3.78-.34*u,-10,9,0,1.23)
    else:camera((.05,3.71,3.92),5.09-.37*phase(f,681,752),194,29,0,.93)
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
