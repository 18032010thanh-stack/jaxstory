"""EP05. Two scales of the same Kenney street, with a practical falling facade."""
from library.press import *
from library.street import sign
from library.materials import paint
from library.furnishings import bookcase
from pathlib import Path
import engine
ROOT=Path('../studio/library/ep05')
ASSETS={p.stem:p for p in ROOT.glob('*/*.glb')}

@lru_cache(None)
def load(name):
    p=ASSETS[name]
    b=p.read_bytes()
    end=20+int.from_bytes(b[12:16],'little')
    doc=json.loads(b[20:end])
    def rows(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        start=end+8+v.get('byteOffset',0)+a.get('byteOffset',0)
        dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        w={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        return np.ndarray((a['count'],w),dt,buffer=b,offset=start,strides=(v.get('byteStride',w*dt.itemsize),dt.itemsize))
    output=[]
    def visit(i,parent):
        n=doc['nodes'][i]
        assert n.get('rotation',[0,0,0,1])==[0,0,0,1] and 'matrix' not in n
        m=parent@T(*n.get('translation',(0,0,0)))@S(*n.get('scale',(1,1,1)))
        if 'mesh' in n:
            for q in doc['meshes'][n['mesh']]['primitives']:
                a=q['attributes']
                key='kit05'+name+str(len(output))
                geo(key,rows(a['POSITION']),rows(a['NORMAL']),rows(a['TEXCOORD_0']),rows(q['indices']))
                material=doc['materials'][q['material']]['pbrMetallicRoughness']
                color=''.join('%02x'%round(v*255) for v in material.get('baseColorFactor',[1,1,1])[:3])
                tex=''
                if 'baseColorTexture' in material:
                    tex='palette_'+p.parent.name
                    if tex not in texs:texture(tex,Image.open(p.parent/'Textures/colormap.png'),False)
                output.append((key,m,color,tex,'wheel' in n.get('name','')))
        for child in n.get('children',[]):visit(child,m)
    for i in doc['scenes'][0]['nodes']:visit(i,I)
    return output

def kit(name,m,spin=0):
    for g,local,c,t,wheel in load(name):
        pose=m@local
        draw(g,pose@X(spin) if wheel else pose,c,t,2 if not t else 0)

def phase(f,a,b):return ease((f-a)/(b-a))
def point(m,x=0,y=0,z=0):return (m@[x,y,z,1])[:3]
def arm(m,s,a,inward=0):
    return m@T(s*1.5,.58,.03)@Y(-s*inward)@X(-a)@T(0,-.58,0)

def sky():
    if 'dome05' not in texs:
        texture('dome05',Image.open(ROOT/'kloppenheim_06.jpg').resize((4096,2048),Image.Resampling.LANCZOS))
        grid('dome05',[[[39*cos(b)*sin(a),39*sin(b),-39*cos(b)*cos(a),0,1,0,
                         .5+a/(2*pi),.481-b/pi] for a in np.linspace(-pi,pi,97)] for b in np.linspace(-.36,1.57,34)])
    draw('dome05',I,'ffffff','dome05',1,False)

def lit_sign(m,w,h,s,color='f53436',ink='ffffff'):
    box(m,w+.07,h+.066,.09,'212238')
    flat(m@T(0,0,.051),w,h,sign(s,color,ink))

# The city unit is one third of a studio unit. Same cars, stripes and clock tower on both sets.
RATIO=.34
BASE=.22
CENTER=1.715
HIT=69
def skyline(root,full,cut=False,clear=False,workbench=False):
    if full:sky()
    length=6 if full else 2
    box(root@T(0,-.088,0),25,.164,36 if full else 18,'728897')
    for j in range(-length,3):
        kit('road-crossing' if j in (0,-2) else 'road-straight',root@T(0,-.038,j*3.6)@Y(90)@S(3.6))
    for s in [-1,1]:
        for i in range(-length,3):
            z=i*3.6
            if cut and abs(i)<3:
                if workbench and s<0 and i in (-1,0):continue
                if i==2 or (i==-1 and s>0) or (i==0 and s>0):continue
                kit('building-c',root@T(5.41*s,.01,z)@Y(-90*s)@S(2.09,1.87 if i<=0 else 2.62,2.11))
                continue
            if i==2 and not full:continue
            if i==0 and s>0:continue
            if i==-1 and not full and s>0:continue
            a='habcemc'[(i+2*s)%7]
            if i<-1 or i==1 and s<0:
                a='skyscraper-'+'cbdae'[(i+1+s)%5]
            style=2.45 if a.startswith('skyscraper') else 2.32
            kit('building-'+a,root@T(3.64*s,.001,z)@Y(-90*s)@S(style))
            if i in (0,1,-2,-3) and not (clear and i>=0):
                kit('light-curved',root@T(1.64*s,.035,z-1.27)@Y(90*s)@S(2.65))
                kit('tree_blocks',root@T(1.84*s,.07,z+.8)@S(.87))
            if full and i<0:
                kit('building-skyscraper-'+'acbde'[(i+3*s)%5],root@T(7.41*s,0,z)@Y(90)@S(2.64,3.73,2.64))
        if full:
            kit('building-skyscraper-d',root@T(s*1.87,0,-23.6)@S(2.58,2.19,2.58))
            kit('building-skyscraper-b',root@T(s*5.66,0,-22.65)@S(3.23))
    for k in range(-4,5):box(root@T(k*.301,.012,1.55),.176,.01,.56,'fff6d6')
    # Yellow traffic lights and red-and-white crossing stripes act as scale cues.
    for s in (-1,1):
        if clear:continue
        t=root@T(s*1.49,.04,2.44 if s<0 else -2)
        cyl(t@T(0,.861,0),.049,1.722,.049,'253941')
        box(t@T(0,1.74,0),.24,.58,.18,'ffa818')
        for k in range(3):
            cyl(t@T(0,1.909-.17*k,.103)@X(90),.154,.077,.154,'222a3a')
            draw('cyl',t@T(0,1.909-.17*k,.148)@X(90)@S(.12,.02,.12),['ff3b27','855337','25554c'][k],'',1)
    if full:
        kit('sign-highway-detailed',root@T(0,0,-6.11)@Y(90)@S(3.53))
        lit_sign(root@T(0,2.48,-5.68),2.41,.51,'DOWNTOWN  ↑','006e64')
        kit('detail-awning-wide',root@T(-2.11,1.05,.07)@Y(90)@S(2.28))
        if not clear:lit_sign(root@T(-1.91,2.22,1.32)@Y(25),1.26,.44,'METRO','ed3939')
        lit_sign(root@T(2.14,2.34,3.7)@Y(-48),1.58,.48,'GRAND','1359b8')
        for i in range(0 if clear else 3):kit('construction-cone',root@T(-1.33,0,1.62+i*.61)@S(2.62))
        kit('van',root@T(-.76,0,-3.5)@Y(180)@S(.43))
        kit('police',root@T(.75,0,-7.47)@S(.43))
    else:
        if not cut:kit('building-skyscraper-c',root@T(-7.4,0,-5.36)@S(2.6,1.36,2.6))
        kit('building-e',root@T(-7,0,.03)@S(2.3))
        kit('building-c',root@T(-7,0,4.86)@S(2.51))
        kit('building-a',root@T(9.5,0,.01)@S(2.03))
        kit('building-m',root@T(9.66,0,6.01)@S(2.47,1.43,2.47))
        kit('tree_blocks',root@T(7.51,0,.04)@S(.97))
        kit('building-skyscraper-a',root@T(6.15,0,3.2)@S(2.45,1.94 if not cut else 1.11,2.45))
        kit('tree_blocks',root@T(5.4,0,6.1)@S(1.43))

def wreck(root,f):
    from library.avenue05 import hotel
    k=phase(f,60,HIT)
    b=root@T(CENTER,0,-.66)
    hotel(b,k)
    if k<.01:return
    rng=random.Random(842)
    for i in range(48):
        x=rng.uniform(-1.1,1.1)
        z=rng.uniform(-1.2,1.2)
        t=clamp((f-61-rng.random()*5)/rng.uniform(11,24))
        a=t*(2-t)
        y=(1-t)*rng.uniform(.14,1.56)+4*t*(1-t)*rng.uniform(.14,1.34)
        pos=b@T(x*(.46+2.41*a),.092+y,z*(.54+1.69*a))@Y(i*53)@X(490*t+45*i)
        box(pos,rng.uniform(.11,.47),.072,.25,rng.choice(['a76834','f3c990','ffc060','89cbe4','d6eef6','fef3d5']))
    if f<82:
        for i in range(19):
            t=clamp((f-61)/21)
            d=(.3+.65*t)*sin(pi*t)
            if d>.01:ball(b@T((1+1.55*t)*sin(i*2.4),.23+.46*t,(1+1.26*t)*cos(i*2.4)),d,d,d,'d4b9a0')

def shoe(q):
    # White canvas shoe, mint collar, rubber toe and a tread pattern on the sole.
    box(q@T(0,.115,.098),1.056,.211,1.35,'fff5df')
    box(q@T(0,.26,.08),1.034,.263,1.26,'fff9f3')
    box(q@T(0,.139,.1),1.069,.056,1.365,'109777')
    box(q@T(0,.407,-.056),1.024,.084,1.03,'10a681')
    for i in range(3):box(q@T(0,.4,.37+.12*i),.65,.038,.067,'ebded0')
    for i in range(7):
        for s in [-1,1]:
            box(q@T(.24*s,.008,-.45+i*.18)@Y(13*s),.46,.031,.092,'a48163')

def car_z(f):return 1.24+.126*min(f,57)
def traffic(root,f):
    kit('taxi',root@T(.86,.005,car_z(f) if f<58 else 6.68)@S(.463),min(f,36)*73)
    kit('sedan-sports',root@T(-.86,.005,4.56-.092*min(f,44))@Y(180)@S(.42),f*42)
def boot(f):
    return T(CENTER,2.534*(1-phase(f,60,69))+8.43*(1-phase(f,33,60))+.138,-.66)@X(-18*(1-phase(f,46,60)))@S(1/RATIO)

def workshop():
    # The taped street rests on the floor of the media room. Leave the centre clear.
    for i in range(-4,5):
        for j in range(-3,4):paint('box',T(i*4,-.085,j*4)@S(3.996,.17,3.99),'deck',False)
    for s in (-1,1):
        wall=Y(90-90*s)@T(0,0,-10)
        box(wall@T(0,6,0),30,12,.18,'f4bb82','',0,False)
        box(wall@T(0,1.25,.11),29,2.5,.1,'177b88','',0,False)
        for i in range(-20,21):box(wall@T(i*.7,1.25,.17),.042,2.46,.04,'2498a1','',0,False)
        for y in (.14,2.56,9.73):box(wall@T(0,y,.17),30,.17,.16,'fff2cc','',0,False)
        for a in (-1,1):
            w=wall@T(6.84*a,5.93,.25)
            box(w,4.8,5.44,.18,'fff5e2','',0,False)
            for x in (-1.09,1.09):
                for y in (-1.25,1.25):box(w@T(x,y,.095),2,2.31,.04,'afe4ff' if y>0 else 'd7f7ff','',1,False)
            box(w@T(0,-2.74,.15),5.04,.21,.61,'fcffee')
            kit('bookcaseOpen',wall@T(8.98*a-1.61,0,1.75)@S(7.58))
            bookcase(wall@T(11.9*a,0,2.2)@S(.82))
            kit('pottedPlant',wall@T(5.83*a,0,1.9)@S(4.35))
        box(wall@T(0,5.96,.18),7.66,4.71,.19,'fff4df')
        box(wall@T(0,5.96,.29),7.37,4.46,.095,'174361')
        lit_sign(wall@T(0,6.8,.39),5.8,1.12,'FILM CLUB','174361','ffd057')
        for j in range(-2,3):
            q=wall@T(j*1.34,5.09,.44)@Z(sin(j*3.73)*11)
            box(q,1.16,1.32,.04,'fcf4e5')
            box(q@T(0,.087,.03),1,.92,.036,['fb755b','33bfb3','ffc34b','75c0ee','f196b0'][j])
            box(q@T(0,.66,.044),.56,.19,.051,'f5ca83')
        side=Y(90*s)@T(0,0,-13.2)
        box(side@T(0,6,0),22,12,.19,'a1deda','',0,False)
        for i in (-1,1):
            kit('desk',side@T(i*4-2.77,0,3.4)@S(7.55))
            kit('computerScreen',side@T(i*4-1.48,2.91,1.65)@S(7.5))
            kit('computerKeyboard',side@T(i*4-.99,2.91,3.09)@S(6.7))
            kit('computerMouse',side@T(i*4+1.46,2.91,3.09)@S(6.7))
            kit('lampRoundTable',side@T(i*4-2.41,2.91,2.2)@S(6.42))
            kit('chairDesk',side@T(i*4,0,4.2)@Y(180)@S(6.9))
    for i in range(4):
        kit('cardboardBoxClosed',T(-7+i%2*1.44,i//2*1.807,-5.83)@S(6.44))
        kit('books',T(4.6+.83*i,0,-5.64)@S(5.31))
    kit('cardboardBoxOpen',T(5.33,0,3.76)@S(6))
    for i in range(-4,5):
        box(T(i*3.09,10.68,0),3.08,.12,23,'ffedd3','',0,False)
        box(T(i*3.09,10.59,0),1.39,.1,5.38,'fffff7','',1,False)

def board():
    box(T(0,.096,0),8.74,.19,6.42,'bb794b')
    box(T(0,.193,0),8.61,.041,6.36,'ecd097')
    for s in [-1,1]:
        for j in range(3):box(T(s*4.38,.04+j*.052,0),.016,.019,6.34,'ffd580')
        for d in [-1,1]:box(T(s*3.94,.226,d*2.73)@Y(45*s*d),1.12,.016,.392,'ffe591')

def model(f,broken=True,cut=False):
    """True shows the wreck, False seats the intact hotel, None clears its lot for assembly."""
    board()
    root=T(0,BASE,0)@S(RATIO)
    skyline(root,False,cut,workbench=broken is not True)
    # Keep the opening double centre lines and glass facades on the physical miniature.
    from library.avenue05 import exterior,streetscape
    streetscape()
    box(root@T(0,.047,0),2.59,.022,15.91,'cacad3','asphalt_02',2,False)
    for side in (-1,1):
        box(root@T(side*.05,.062,0),.045,.005,15.91,'ffbd35','',0,False)
        if not cut:exterior(root@T(4.091*side,0,-5.01),3.32,6.54,3.46,side%4)
    for j in range(-5,6):box(root@T(j*.22,.065,1.69),.14,.006,.56,'eee9db','',0,False)
    if broken:wreck(root,max(74,f))
    elif broken is False:wreck(root,0)
    if broken:traffic(root,62)
    return root

def recorder():
    m=T(.04,.61,2.976)@Y(180)@S(.49)
    dslr(m,False)
    for x,z in ((.22,.18),(-.22,.18),(0,-.21)):
        link((.04,.42,2.976),(.04+x,.224,2.976+z),.037,'151829')
    ball(T(.34,.79,3.19),.087,.087,.071,'ff1b14')

def tread(m):
    box(m@T(0,.373,0),1.42,.49,1.85,'aa643a')
    box(m@T(0,.571,0),1.58,.225,1.941,'efbd72')
    for s in (-1,1):
        q=m@T(.712*s,.255,0)
        box(q,.263,.521,1.92,'282544')
        for j in range(4):
            a=q@T(.135*s,0,j*.45-.675)@Z(90)
            cyl(a,.411,.06,.411,'d48944')
            cyl(a,.19,.1,.19,'ffde89')
        box(q@T(0,0,1.01),.22,.253,.14,'f9d55b','',1)
    for s in (-1,1):box(m@T(s*.412,.424,.94),.275,.134,.058,'fff7bb','',1)
    lit_sign(m@T(0,.393,.978),.756,.279,'JAX','115cbc')
    for z in [-.64,.58]:box(m@T(0,.7,z),1.6,.071,.122,'946239')

# Toy coordinates are measured from the middle of the tread contact patch.
# Only the tube rotates. The bolted turret ring never leaves the deck.
DECK=.705
PIVOT=.435
MOUNT_Z=.338
CROWN=.638

def mount(m):
    return m@T(0,DECK,MOUNT_Z)

def tube(m,angle,kick):
    return m@T(0,PIVOT,0)@X(-angle)@T(0,0,-.164*kick)

def barrel(m,angle=0,kick=0):
    for i,(g,local,c,t,_) in enumerate(load('weapon-cannon')):
        if i==0:draw(g,m@S(1.13)@local,c,t)
        else:draw(g,tube(m,angle,kick)@S(1.13),c,t)
    cyl(m@T(0,.042,0),.751,.084,.751,'884224')
    for s in (-1,1):
        cyl(m@T(s*.199,PIVOT,0)@Z(90),.279,.093,.279,'fbd574')
        cyl(m@T(s*.249,PIVOT,0)@Z(90),.124,.032,.124,'693429')
    q=tube(m,angle,kick)
    cyl(q@T(0,0,.574)@X(90),.366,.955,.366,'bf7947')
    for z in (.45,.93):cyl(q@T(0,0,z)@X(90),.381,.092,.381,'ffe79d')
    cyl(q@T(0,0,1.07)@X(90),.268,.044,.268,'482f2c')

def toy(m,angle=0,kick=0):
    tread(m)
    barrel(mount(m),angle,kick)

def paper(q):
    cyl(q,.225,.821,.225,'fff3da')
    for j in range(5):cyl(q@T(0,.43+j*.065,0),.268-.049*j,.077,.268-.049*j,'ff4b36')
    for i in range(3):box(q@Y(i*120)@T(0,-.29,.13)@X(-32),.043,.28,.204,'ef4541')
    cyl(q@T(0,.11,0),.237,.085,.237,'1d64d5')
