"""Three rounds on one live feed. The pair laugh as a new audience discovers Jax."""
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

def tripod():
    # On the counter, with the back facing the viewer.
    m=T(-2.39,3.71,3.33)@Y(156)@S(.61)
    dslr(m,False)
    for i in range(3):
        p=T(-2.39,3.41,3.33)@Y(i*120)
        link(p[:3,3],(p@T(.58,-.89,0))[:3,3],.054,'1a2534')
    ball(T(-2.73,3.92,3.68),.106,.106,.106,'ff1b32')


def pulse(f,a,b,c,d):
    return phase(f,a,b)*(1-phase(f,c,d))

def point(m,*v):
    return (m@T(*v))[:3,3]

def cone(m,n=3):
    prop('ice-cream-cne',m@S(3.63))
    for i in range(n):
        mint=i!=1
        prop('ice-cream-scoop-'+('mint' if mint else 'chocolate'),
             m@T(0,.87+.405*i,0)@S(3.7,4.39 if mint else 3.7,3.7))

def lemon_pose(f,m):
    eat=pulse(f,227,251,264,279)
    hand=arm(m,-1,84+23*eat,8+33*eat)
    grip=point(hand,0,-1.12,0)
    fruit=T(*(grip+[.13+.30*eat,.30-.12*eat,.32-.69*eat]))@X(-23-67*eat)
    return hand,fruit

@lru_cache(None)
def sour_mesh(stage):
    # A single curved patch over the cylindrical cheek. Build the upper bow,
    # uneven lower lip and recessed smile-free seam as one continuous surface.
    swell=stage/20
    x,v=np.meshgrid(np.linspace(-1,1,85),np.linspace(-1,1,57))
    fall=np.maximum(0,1-x*x)**.58
    bow=1+.21*np.exp(-((abs(x)-.31)/.21)**2)-.12*np.exp(-(x/.14)**2)
    seam=-.263+.017*np.cos(x*3.7)+.008*np.sin(6*x)
    w=.195+.227*swell
    height=np.where(v>0,.141*bow,.184*(1+.09*x))*(.29+.71*swell)
    X=w*x
    Y=seam+v*height*(.21+.79*fall)
    skin=np.sqrt(.603**2-X**2)
    cushion=np.maximum(0,np.sin(pi*abs(v)))**.73
    depth=(.077+.146*cushion+.036*(v<0)*cushion)*fall**1.26
    folds=np.sin(x*52+v*.83)+.48*np.sin(x*89-v*.7)
    Z=skin-.014+(.26+.74*swell)*(depth+.004*folds*fall*cushion)
    pos=np.stack((X,Y,Z),axis=-1)
    dy,dx=np.gradient(pos,axis=(0,1))
    normals=np.cross(dx,dy)
    normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=2,keepdims=True))
    key='sour04_'+str(stage)
    grid(key,np.dstack((pos,normals,.5+.498*x,.5+.498*v)))
    if 'sour04' not in texs:
        tint=np.where((v>0)[...,None],[185,57,73],[218,83,92])
        tint=tint+((5*folds+11*cushion)*fall)[...,None]
        line=np.exp(-(v/.135)**2)[...,None]
        tint=tint*(1-line)+np.array([76,24,40])*line
        edge=np.clip((abs(v)-.70)/.30,0,1)**2
        edge=np.maximum(edge,np.clip((abs(x)-.78)/.22,0,1)**2)[...,None]
        tint=tint*(1-edge)+[250,162,136]*edge
        texture('sour04',Image.fromarray(np.uint8(np.clip(tint,0,255))))
    return key

def swelling(f):
    return round(20*pulse(f,270,284,309,329)+2*sin(pi*phase(f,281,289)))

def lemon(f,m):
    hand,q=lemon_pose(f,m)
    sour=pulse(f,265,277,305,327)
    steel=phase(f,296,326)
    face=straight_face() if f<244 else 'wow' if f<253 else 'shut' if f<291 else 'cry' if f<320 else 'sad'
    h=actor('j',m,face,sit=False,arm_pose={0:hand},arms=(0,72+61*sour),
        nod=-6*sour+7*steel,turn=-24*pulse(f,287,302,307,324),
        roll=5*sin(f*.55)*pulse(f,266,272,276,285),tear=0)
    prop('lemon-half',q@S(5*(1-.19*phase(f,256,264)))@T(0,-.065,0))
    size=swelling(f)
    if size:draw(sour_mesh(size),h,'ffffff','sour04',2,False)
    # Water gathers at the outer corners and falls clear of the swelling.
    for side in (-1,1):
        for start in (279,300):
            t=(f-start-2*side)/20
            if 0<t<1:
                r=.104*min(1,5*t,4*(1-t))
                drop=h@T(side*(.279+.50*t),-.111-1.03*t*t,.565+.164*t)
                ball(drop,r,1.26*r,r*.84,'53c9ff')
    for i in range(13):
        t=(f-267-i%5)/20
        if 0<t<1:
            side=(-1)**i
            r=.134*(1-t)
            ball(T(side*(.22+(1.6+i%3*.41)*t),4.24+(2+i%4)*t-5*t*t,.88+.83*t),r,1.3*r,r,'ffec4c')

def cone_pose(f,m):
    bite=pulse(f,342,371,385,400)
    hand=arm(m,1,74+(5+24*phase(f,371,385))*bite,8+18*bite)
    grip=point(hand,0,-.99,0)
    return hand,T(*(grip+[-.12-.19*phase(f,371,385),-.43-.088*bite,.29-.21*bite]))@Z(2+22*bite)@X(-5-23*bite)

def freeze(f,m):
    hand,q=cone_pose(f,m)
    cold=pulse(f,386,398,436,455)
    quake=cold*sin(f*1.26)
    face=straight_face() if f<359 else 'wow' if f<374 else 'shut' if f<389 else 'panic' if f<419 else 'shut'
    h=actor('j',m,face,sit=False,nod=8*phase(f,357,372)-19*cold+4*quake,
        turn=17*pulse(f,330,348,355,371),roll=4*quake,arm_pose={1:hand,0:arm(m,-1,73+48*cold+5*quake,32*cold)})
    cone(q,3-sum(f>=a for a in (371,378,385)))
    if cold:
        for i in range(8):
            t=((f-390)/36+i/8)%1
            r=.56*t*cold
            ball(h@T(-.06-t,-.24-.21*sin(4*t),.73+t),r,.75*r,r,'defbff')
        for i in range(9):
            a=i*2.4+f*.024
            p=T(cos(a)*1.43,4.56+1.25*sin(a),1.32)@Z(f*3+i*31)@S(.83*cold)
            for k in range(6):
                d=p@Z(k*60)
                box(d@T(0,.11,0),.042,.24,.04,'99f2ff','',1)
                for s in [-1,1]:box(d@T(s*.038,.15,0)@Z(-s*35),.029,.1,.04,'f3ffff','',1)

def can_pose(f,m):
    shake=pulse(f,463,472,490,503)*sin((f-463)*.74)
    open_can=pulse(f,494,508,513,526)
    kick=pulse(f,519,532,551,574)
    lower=phase(f,570,600)
    tilt=phase(f,568,581)
    hand=arm(m,-1,81+10*shake-8*kick-15.1*lower,19+5*shake-25*lower)
    can=T(*(point(hand,0,-1.12,0)+[.34+.42*open_can,.21,.29-.36*open_can]))@Z(-22*(1-tilt)-10*shake+18*kick)
    return hand,can,shake,open_can,kick

def opening_hand(m,open_can,kick):
    return T(-.27*open_can,0,.44*open_can)@arm(m,1,67+38*open_can+70*kick,55*open_can)

def soda(f,m):
    hand,can,shake,open_can,kick=can_pose(f,m)
    prop('soda-can',can@S(3.5)@T(0,-.1753,0))
    tab=point(can,.11,.62,0)
    ball(T(*tab),.28,.048,.28,'2e2034' if f>=510 else 'fcfcff')
    h=actor('j',m,straight_face() if f<510 else 'wow' if f<522 else 'shut' if f<555 else 'panic' if f<585 else 'sad' if f<679 else 'wow',
        sit=False,nod=8*open_can-23*kick+14*pulse(f,574,599,658,684),
        turn=-19*phase(f,650,675)+22*phase(f,680,705),roll=4*shake-6*pulse(f,568,589,652,677),
        arm_pose={0:hand,1:opening_hand(m,open_can,kick)})
    mouth=point(h,0,-.248,.656)
    for i in range(39):
        t=(f-510-i*1.05)/10
        if 0<=t<=1:
            pos=tab*(1-t)+mouth*t+[.061*sin(5*i),1.67*t*(1-t),.57*sin(pi*t)]
            r=.235+.09*sin(i*1.73)
            ball(T(*pos),r,r*1.45,r,'fff6d7' if i%3 else 'fcad42')
    foam=phase(f,519,542)
    if foam:
        for i in range(29):
            x=.53*sin(4.73*i)
            y=-.32-.53*(1-abs(x))*(i%8)/7
            r=(.256+.072*cos(17*i))*foam
            ball(h@T(x,y,.65-.38*x*x),r,r,r,'fff3d5' if i%3 else 'ffffff')
        for i in range(48):
            t=(f-519-i*.77)/16
            if 0<t<1:
                r=(.17+.071*cos(i))*(1-t)
                ball(T(*(mouth+[(-1)**i*t*(i%4+1),t*(i%6)-5*t*t,t*2])),r,r,r,'fff5ce')

def filming(f,u):
    kitchen()
    if f<188:tripod()
    m=T(0,3.04,0)
    if f<188:
        actor('j',m,'sad' if f<170 else straight_face(),sit=False,arms=(77,70+6*u),turn=-18+18*u,nod=14-10*u)
        prop('lemon-half',T(-1.16,2.53,2.54)@S(5.7))
        prop('lemon',T(-1.74,3.02,2.23)@Z(90)@S(4.8)@T(0,-.12,0))
        cyl(T(.83,2.82,2.45),.53,.6,.53,'ed4b57')
        cone(T(.83,2.62,2.45))
        prop('soda-can',T(2.13,2.53,2.45)@S(3.5))
        camera((-.24,3.81,1.91),6.35-.71*u,10,9,0,.86)
    elif f<329:
        lemon(f,m)
        if f<264:camera((-.27,4.12,1),6.01-1.53*u,-13,7,0,.86)
        else:camera((0,4.45,.88),3.75-.83*phase(f,264,287)+.23*phase(f,313,329),0,0,0,.81)
    elif f<455:
        freeze(f,m)
        if f<388:camera((.36,4,1.02),6.49-1.15*u,-25,6,0,.89)
        else:camera((0,4.51,.84),4.29-.54*u,0,2,0,.72)
    else:
        soda(f,m)
        if f<510:camera((-.18,4,.97),5.97-.71*u,-8,6,0,.76)
        elif f<568:camera((0,4.06,1.17),5.55-.72*u,9,4,0,.77)
        elif f>=650:camera((0,4.09,.86),4.15-.53*u,0,4,0,.78)
        else:camera((0,4.27,1),3.94-.57*u,0,3,0,.73)
    return render()

def club():
    room(True)
    box(T(0,4.47,-5.1),14,7.8,.22,'264566')
    for i in range(-9,10):box(T(i*.71,4.47,-4.95),.043,7.8,.12,'385776')
    for s in [-1,1]:
        plant(T(s*5.86,0,-1.88),1.45)
        box(T(s*4.79,4.92,-4.67),.12,6,.16,'ffcb56','',1)
    flat(T(0,6.45,-4.69),6.26,1.44,sign('CREATOR CLUB','122540','ffcf50'))
    box(T(0,1.69,-2.48),10.32,3.38,1.14,'b42c55')
    box(T(0,.96,-1.79),10.24,1.91,2.18,'e44858')

def watching(f,u):
    club()
    for s,code in [(-1,'b'),(1,'a')]:
        look=pulse(f,227,249,262,276)+pulse(f,299,312,324,347)+pulse(f,404,428,442,465)+pulse(f,572,599,610,633)
        sour=pulse(f,272,285,301,312)
        shiver=pulse(f,396,405,419,434)
        splash=pulse(f,517+s*3,531+s*3,548,569)
        laugh=pulse(f,282+s*6,294+s*6,321,334)+pulse(f,418+s*5,430+s*5,447,461)+phase(f,557+s*5,581+s*4)
        n=sin(.51*f+s)*laugh
        move=phase(f,218,243) if s>0 else 1.
        m=T(s*(2.06+.71*(1-move)+.24*splash),3.04+.07*n,0)@Y(-s*(12+12*move+6*look))@Z(s*(6*move-12*splash))
        bend=pulse(f,601+s*4,619+s*4,630+s*4,654)
        m=m@X(bend*(16+3*n))
        a=91-11*look+4*n-11*splash+9*bend
        close=arm(m,-s,a,4) if s<0 else arm(m,-s,54+36*move+30*sour+43*splash,14)
        other=arm(m,s,25+95*laugh+104*splash+44*sour+81*shiver+14*n-71*bend,27*splash+21*shiver+35*bend)
        face='laugh' if laugh>.45 else 'shut' if sour>.5 and s>0 else 'panic' if splash>.4 or shiver>.5 else 'smile' if s<0 else 'wow'
        actor(code,m,face,sit=False,turn=-s*(15+36*look),nod=19-18*look+8*n-27*splash+6*shiver*sin(f),
            roll=s*(8*look+9*sour),leg=(22*sin(f*.36)*sin(pi*move)),arm_pose={int(s<0):close,int(s>0):other})
        if s<0:
            p=close@T(.36,-1.21,0)@X(a)@Y(154)@X(-11)
            phone(p,mode='off',w=.93)
    if f>=601:
        camera((0,4.23,.32),7.96-.86*u,0,-4,0,.82)
        return render()
    camera((0,4.23,.56),8.86-.39*u,0,2,0,.81)
    return render()[480:1440].copy()

@lru_cache(None)
def stream():
    im=Image.new('RGB',(540,1024),'#f9f5ed')
    p=ImageDraw.Draw(im)
    thumbnail=filming(232,.45)
    im.paste(Image.fromarray(thumbnail[480:1440]).resize((540,480)),(0,212))
    p.rounded_rectangle((22,31,176,102),27,fill='#e52543')
    p.text((99,66),'LIVE',font=font(43),fill='white',anchor='mm')
    p.text((205,67),'Jax',font=font(54),anchor='lm',fill='#1e233b')
    p.text((270,157),"DON'T REACT!",font=font(57),anchor='mm',fill='#211942')
    p.text((270,755),'0 subscribers',font=font(49),anchor='mm',fill='#1e233b')
    p.text((270,883),'2 watching',font=font(51),anchor='mm',fill='#cc2847')
    name='ep04stream'
    texture(name,im)
    return name

def watch_pose():
    p=T(0,3.57,1.866)@Y(180)@X(-5)
    zig=T(-2.26,3.04,0)
    mimi=T(2.39,3.04,0)
    left=T(0,0,.25)@arm(zig,1,90,9)
    right=arm(mimi,-1,42,11)
    return p,zig,mimi,left,right

def insert(f,u):
    tex=stream()
    club()
    q,zig,mimi,left,right=watch_pose()
    actor('b',zig,'smile',nod=9,sit=False,arm_pose={1:left})
    actor('a',mimi,'laugh',nod=10,sit=False,arm_pose={0:right})
    box(q,1.04,1.953,.09,'100d21')
    flat(q@T(0,0,.047),.97,1.864,tex)
    camera((0,3.49,1.85),2.24-.55*u,180,9,0,1.21)
    return render()

def montage(f,u):
    if f<188:return filming(f,u)
    if f<218:return insert(f,u)
    if f>=650:return filming(f,u)
    if f>=601:return watching(f,u)
    im=np.vstack((watching(f,u),filming(f,u)[480:1440]))
    im[954:966]=(255,237,206)
    return im
