"""Off-axis hand theatre. The wall receives projected moving polygonal edges."""
from ..common.core import *
from ..common.social import PHONE,phone,layout

LAMP=np.array([-.38,1.45,0])
FIRST=np.array([6.53,1.45,9])
WALL=-5
CENTER=LAMP[0]*(1-1.95/5)
OFFSET=1.5+1.36*sin(radians(42))+.97
TRIPOD=np.array([5.5,2.63,5.5])
CAM={
 'club':cam((1,3.6,1.2),16,16,12,'Queue, vacant mark, shutter and low beam in depth.'),
 'shutter':cam((5.5,3.15,5.55),5,32,18,'Read button and hand before exposure.'),
 'wall':cam((0, 5.32, -1),12.4,0,1,'Keep the join above the eyes with a centered optical axis.',0.4),
 'cross':cam((0,5,-1),10,57,4,'Oblique control for silhouette overlap.'),
 'print':cam((8,5,-4.5),5.8,0,1,'Read the mounted class portrait before the live demonstration.'),
 'home':cam((0,4,-1),9,0,4,'Desk lamp experiment.'),
 'phone':PHONE}
PREVIEW=(952,'wall')
HIT=813

def project(p,lamp=LAMP,wall=WALL):
    return lamp+(p-lamp)*((wall-lamp[2])/(p[2]-lamp[2]))

def outline(p,i):
    # Two articulated contact contours, mirrored at the two palms.
    # Keep the actor mesh untouched. Local edge offsets turn with the wrist.
    s=(1 if i==0 else -1)*(-1 if p['who']=='m' else 1)
    origin=palm(p,i)
    angle=(abs(p['out'][i])-(degrees(np.arcsin(.53/1.36)) if p['who']=='m' else 42))*s
    return [pt(T(*origin)@Z(angle),s*x*.97/.65,y,0) for x,y in
            [(-.65,.22),(-.43,.49),(-.14,.55),(.12,.45),(.26,.22),(.25,-.06),(.05,-.35),(-.65,-.94)]]

def trace(p,i,lamp=LAMP,wall=WALL):
    return [project(q,lamp,wall) for q in outline(p,i)]

def pair(f,late):
    t=phase(f,896,936) if late else phase(f,387,439)
    result={}
    for side,who in [(-1,'k' if late else 'j'),(1,'d' if late else 'k')]:
        u=t if side==-1 else phase(f,906,943) if late else phase(f,402,450)
        a=74+106*u
        result[who]=pose(who,CENTER+side*OFFSET,-1.95,face='happy' if u>.93 else 'wow',
                         arms=(a,8) if side>0 else (8,a),
                         out=(-42*u,0) if side>0 else (0,-42*u),turn=-side*(27-21*u),nod=-8)
    return result

def state(f):
    people={}
    s=dict(people=people,edges=[],lamp=FIRST if f<300 else LAMP,wall=WALL,mode='club',
           timer=0 if f<327 or f>470 else max(0,1+(469-f)//30),
           exposure=f in (161,470),touch=0)
    if 600<=f<690 or 788<=f<840:
        s.update(mode='post' if f<690 else 'follow',ui=layout(f,HIT,'m',-31) if f>=788 else None)
        return s
    if 690<=f<788:
        s.update(mode='desk',lamp=np.array([-.15,2.99,1.4]),wall=-4)
        u=phase(f,719,756)
        people['classmate']=p=pose('m',-.15*(1-3.1/5.4),-1.7,face='happy' if f>=760 else 'wow',
                             arms=(180,180),out=(degrees(np.arcsin(.53/1.36))*u,)*2)
        s['edges']=[(p,1),(p,0)]
        return s
    if f<36:
        people['j'],people['a']=push(f)
    elif f<387:
        x,z=key(f,(35,(2.24,.68)),(88,(7,2)),(138,(7,3.52)),(196,(7,3.52)),
                (226,(2.2,-1.95)),(273,(2.2,-1.95)),(307,(7,3.52)),(337,(7,3.52)),
                (364,(-2,2.4)),(386,(CENTER-OFFSET,-1.95)))
        press=key(f,(135,0),(159,1),(164,1),(180,0),(305,0),(324,1),(333,1),(348,0))
        wave=phase(f,218,238)*(1-phase(f,265,284))
        j=pose('j',x,z,face='sad' if f<161 else 'wow' if f<251 else 'happy',
               arms=(15+75*press+wave*(151+12*sin(f*.28)),5),out=(wave*24,0),
               leg=walk(f,36,138,5)+walk(f,196,226,2)+walk(f,273,307,2)+walk(f,337,386,3))
        people['j']=look(j,FIRST if 199<=f<218 else (0,7,-5) if 218<=f<281 else TRIPOD)
        if 159<=f<=165 or 216<=f<=275: s['edges']=[(j,0)]
        s['touch']=press
        if f<165: people['a']=pose('a',-5.7,-1.9,face='cool')
    if f<387:
        people['b']=pose('b',key(f,(0,0),(38,0),(93,0)),key(f,(23,-3.4),(84,-1.7)),28,'cool',
                         arms=(0,83*phase(f,65,79)),turn=15,leg=walk(f,23,84))
        people['k']=pose('k',4,-2,face='wow' if 220<=f<246 else 'smile',
                         arms=(158*phase(f,246,263),0),turn=-63*phase(f,220,245))
        if f>=188: people.pop('b')
    elif f<506 or f>=840:
        late=f>=840
        people.update(pair(f,late))
        s['edges']=[(people['k' if late else 'j'],1),(people['d' if late else 'k'],0)]
        if late: people['j']=pose('j',CENTER,2.05,face='happy',turn=15*(1-phase(f,899,933)))
    else:
        for i,w in enumerate(('j','k','n')):
            people[w]=look(pose(w,-3+4.3*i,2.1,face='happy',arms=(0,88*phase(f,540,561)),
                                leg=walk(f,506,561)),TRIPOD)
    return s

def gallery(g,f,s):
    g.box(T(0,-.1,6),34,.2,33,'d5cabc')
    g.box(T(0,7,-5.18),28,14,.34,'eee7d6')
    g.box(T(0,.12,-4.94),28,.24,.12,ink)
    for x in [-13,13]:
        g.box(T(x,7,0),.46,14,11,'c7bbaf')
        g.box(T(x,7,11),.46,14,5,'c7bbaf')
    for x in range(-10,11,4):
        for z in range(-3,10,4):
            g.box(T(x,13.8,z),3.85,.16,3.85,'fff8e9',kind=1)
            g.cyl(T(x+1.91,13.59,z),.28,.4,.28,ink)
    g.plant(-10,-3)
    for x in (-8,8):
        g.box(T(x,5,-4.88),4.55,4,.13,ink)
        g.box(T(x,5,-4.79),4.32,3.76,.06,cream)
        g.plaque(T(x,6.1,-4.75),4,.62,'PHOTO CLUB' if f<840 else 'CLASS SHOW')
        if f>=840:
            for i,w in enumerate(('a','k','j','d','b')):
                actor(**pose(w,x+(i-2)*.785,-4.47,face='happy',scale=.18,y=4.56))
            continue
        for i,c in enumerate((red,'ffc531','2486fc','34c7db','c689e1')):
            g.box(T(x-1.5+i*.75,4.46,-4.73),.67,1.65,.07,c)
            g.ball(T(x-1.5+i*.75,5.23,-4.66),.64,.65,.15,cream)
    for x in (CENTER-OFFSET,CENTER+OFFSET):
        for i in [-1,1]: g.box(T(x+i*.5,.016,-1.95),.63,.024,1.1,gold)
    for angle in range(0,360,120):
        g.bar(TRIPOD,pt(T(*TRIPOD)@Y(angle),1.21,-2.63,0),.095,ink)
    g.box(T(*TRIPOD),1.83,.81,.8,ink)
    g.cyl(T(5.5,2.63,4.82)@X(90),.76,.66,.76,steel)
    g.box(T(5.5,2.96,5.03),.38,.13,.38,ink)
    g.cyl(T(5.5,3.09,4.95),.28,.13,.28,red)
    g.plaque(T(5.5,2.63,5.92),1.61,.63,str(s['timer']) if s['timer'] else
             'SAVED' if f>=161 else 'READY')
    if 162<=f<199:
        sample=state(161)['people']['j']
        for i in range(4):
            offset=(-.49 if i%2==0 else .49,-1 if i<2 else -.56,0)
            v=project(palm(sample,0,*offset),FIRST)
            g.ball(T(5.5+v[0]*.065,2.63+(v[1]-8)*.06,5.94),.075,.075,.035,steel)
    if s['exposure']: g.box(T(6,3.13,5.34),.46,.23,.24,cream,kind=1)

def compose(frame,camera_id):
    s=state(frame)
    lens=CAM[camera_id]
    if frame<36:lens=cam((-1.2,3.42,.4),10.6,7,14,'Shoulder detail')
    if 690<=frame<788:lens=cam((0,5,-1),10.7,0,5,'Keep the heart clear of the top edge')
    g=Stage(lens,s['people'])
    if s['mode'] in ('post','follow'):
        g.home()
        branches=[trace(p,i) for p,i in state(470)['edges']]
        phone(g,'Ben' if frame<690 else 'Jax','Light + marks',frame,s['ui'],
              alert='Class   Photo + demo',icon='B' if frame<690 else 'J',
              heart=[[(x*.39,4.17+(y-9)*.39,.05) for x,y,z in b] for b in branches])
        for i in (-1,1):
            g.box(T(.8*i,2.95,.04),.38,.19,.07,gold)
            g.bar((.8*i,3.05,.03),(0,3.47,.03),.035,cream)
        return
    if s['mode']=='desk':
        g.home(compact=True)
        g.box(T(-.15,1.28,1.4),1.1,2.56,.97,steel)
        g.box(T(-.15,2.63,1.4),1.25,.14,1.14,cream)
    else: gallery(g,frame,s)
    l=s['lamp']
    base=0 if s['mode']=='club' else 2.7
    g.cyl(T(l[0],base+.06,l[2]),.94,.12,.94,ink)
    g.bar((l[0],base,l[2]),l,.1,steel)
    aim=np.mean([palm(p,i) for p,i in s['edges']],axis=0) if s['edges'] else np.array([0,5,-2])
    housing=line_matrix(l,aim)
    housing[:3,3]=l
    g.cyl(housing@T(0,-.22),.69,.42,.69,ink)
    g.cyl(housing,.59,.06,.59,'ffda89')
    for p,i in s['edges']:
        if palm(p,i)[2]>=l[2]-.2: continue
        if frame<300:
            # First discovery uses the actual four palm corners.
            corners=[palm(p,i,x,y,0) for x,y in ((-.49,-1),(-.49,-.56),(.49,-.56),(.49,-1),(-.49,-1))]
            path=[project(q,l,s['wall']) for q in corners]
        else:
            path=trace(p,i,l,s['wall'])
        for a,b in zip(path,path[1:]):
            g.bar(a,b,.29,'3e3040')
            g.ball(T(*a),.29,.29,.29,'3e3040')
