from score_sets import *
from shorts import r6,FACES
from shorts.director import performance
def V(*p):return np.array(p)

def facade(m,j):
    idx=j%7
    wall=['f59579','59c2b4','ffe186','7c95c9','da8899','fbc496','90c7c0'][idx]
    trim=['a02f43','185660','1766a4','673a63','b63552','d14825','036d5d'][idx]
    frame=['fff3cd','fff8ed','f6efe1'][idx%3]
    height=[18,15,21,16,20,18,14][idx]
    def b(x,y,z,w,h,d,c):box(m@T(x,y,z),w,h,d,c,'',0,False)
    b(0,height*.5,-3.11,11.88,height,6.1,wall)
    b(0,height,.12,11.95,.45,.86,frame)
    b(0,height-.44,.23,11.92,.28,.94,trim)
    for level in range(3 if height>16 else 2):
        y=2.76+level*5.54
        for k in [-1,1]:
            x=k*(2.68 if idx%2 else 2.21)
            b(x,y,0,4.05,4.56,.3,frame)
            b(x,y,.18,3.74,4.24,.16,['275578','206477','344769'][idx%3])
            b(x,y,.28,.13,4.27,.12,frame)
            b(x,y+1.16,.28,3.71,.11,.12,frame)
            if level>0 and idx%3==1:b(k*5,y,.22,.78,4.5,.3,trim)
        if level:
            width=10.94-1.5*(idx%3)
            b(0,y-2.28,.86,width,.37,1.92,frame)
            for k in range(-6,7):b(width*k/12.3,y-1.39,1.69,.1,1.59,.13,'172944')
            b(0,y-.59,1.69,width,.15,.19,'172944')
            if idx%2==level-1:
                b(1.6,y-1.56,1.96,2.15,.64,.59,'ae4531')
                for k in range(4):draw('leaves',m@T(.86+k*.53,y-1.06,1.91)@S(.95,.86,.89),'4e9838')
    b(0,5.64,.43,10.85,1.49,.49,trim)
    label(m@T(0,5.64,.7),9.62,1.33,['TIỆM HOA','GẠO NGON','NHÀ SÁCH','MÌ GÕ','TẠP HÓA','BÁNH MÌ','CÀ PHÊ'][idx],trim,'fff4ce')
    for k in range(-5,6):
        box(m@T(k*.99,4.68,1.23)@X(13),1,.19,2.24,frame if k%2 else trim)
        b(k*.99,4.27,2.31,.995,.47,.13,frame if k%2 else trim)
    if idx%2==0:
        b(4.82,7.72,1.25,.18,.18,2.52,'19384a')
        for signside in [-1,1]:
            label(m@T(4.82,6.67,1.57)@Y(90*signside),1.84,1.89,['24H','01','A+','02','68','03','☕'][idx],trim,'fff0a9')
    if height>=18:
        for x in [-1.87,1.87]:b(x,height+1.22,-1,.17,2.73,.18,'244566')
        b(0,height+2.51,-1,4.3,.15,.19,'244566')
    else:b(0,height-1.7,.14,10.05,.97,.24,trim)

def street():
    sky()
    box(T(0,-.1,-9),105,.2,124,'627388','',-2,False)
    for k in range(12):block(0,.004,13-k*5.5,.22,.009,2.51,'fdf7df',False)
    for s in [-1,1]:
        box(T(s*10.2,.01,-12),6,.36,76,'d7855e','',-1,False)
        block(s*7.29,.14,-12,.29,.32,76,'fff1c9',False)
        for j in range(5):facade(T(s*12.55,0,7-12*j)@Y(-90*s),j*2+3*s)
        for j in range(3):
            tree(s*8.57,-.4-17*j+1.1*s,1.1+.15*sin(2*j+s))
            block(s*8.21,6.5,2-18*j,.2,13,.22,'23354c',False)
        for k in range(3):block(s*8.21,11.4+.42*k,-8,.08,.08,72,'19283b',False)
    for z in (-5,-19,-32):
        for k in (0,.51):box(T(0,11.78+k,z)@Z(5),24,.069,.093,'17212d','',0,False)
    for x in range(-12,13,4):tree(x,-48,1.18+sin(x)*.26)
    for x in (-24,-12,0,12,24):facade(T(x,0,-47),x//12+2)
def pho(f):
    outlet('pho')
    # Outdoor plastic tables, red stools and a porcelain bowl.
    for x in (-.22,6.85,-7.04):
        block(x,2.21,2.61,5.94,.23,2.93,'1668e8')
        block(x,2.04,2.61,5.78,.22,2.71,'174cba')
        for s in [-1,1]:
            for z in [1.54,3.67]:block(x+2.69*s,1,z,.24,2.06,.28,'1958d1')
    for x in (2.18,6.85,-7):
        block(x,1.32,0,2.19,.23,1.88,'ea3932')
        for s in (-1,1):
            for z in [-.75,.75]:block(x+s*.89,.66,z,.21,1.31,.21,'ce2825')
    for x,c in [(-2.86,'e53a32'),(-2.38,'fcc338')]:
        cyl(T(x,2.84,3.47),.4,1.02,.4,c)
        cyl(T(x,3.46,3.47),.16,.26,.16,'fff5dd')
    bowl=V(.79,2.33,2.59)
    kit('bowl',T(*bowl)@S(4.48))
    cyl(T(.79,3.14,2.59),2.07,.053,2.07,'df8b39')
    for j in range(24):
        k=j*2.4
        box(T(.79+(.75+.08*sin(j))*cos(k),3.185,2.59+.72*sin(k))@Y(j*20),.143,.038,.083,'3a9f37' if j%3 else 'e6e777')
    for j in range(9):
        cyl(T(.75+.11*sin(j),3.174,2.7+.087*cos(j)),.52+.064*j,.017,.33+j*.062,'efaa56')
    cyl(T(-1.67,2.38,2.52),1.97,.11,1.8,'fff8de')
    pile=[V(.43,3.24,2.38),V(1.19,3.26,2.4),V(.93,3.23,3.02)]
    for q in pile:ball(T(*q),.42,.4,.42,'924424')
    for i in (0,1):box(T(1.92+i*.13,2.39,2.7)@Y(-9),.066,.066,2.1,'662b19')

def person(name,x,z,yaw,face,arms=(0,0),head=(0,0,0),walk=False):
    p=r6.Pose(z,2,yaw=yaw,head=head,arms=arms,shift=x)
    if walk:
        p.legs,p.height,p.lift,_,_=r6.stride(.35,0,1.15)
    m=p.matrices(name!='jax')
    r6.draw(name,m,FACES.index(face))
    return m

def paper(m):
    q=T(*(m['arm0']@np.array([0,-1,0,1]))[:3])@T(-.30,.35,.52)@Y(-13)@Z(6)
    box(q,1.63,2.05,.045,'fff6df')
    label(q@T(0,.68,.03),1.51,.42,'NGỮ VĂN','fff6df','193668')
    label(q@T(0,.03,.035),1.5,1.04,'10','fff6df','dd202a',388)
    for i in range(3):box(q@T(0,-.59-i*.135,.035),1.22,.025,.01,'708ca3')

def snap(k,view):
    camera(*view)
    im=Image.fromarray(render())
    im.save(out/f'{k}.png')
    return im
setup(720)
out=Path('opening')
out.mkdir(exist_ok=True)
frames=[]
for k in range(4):
    if k<3:street()
    else:pho(0)
    if k==0:
        view=((0,4.5,-5),20.2,-6,17,-3,.91)
    elif k==1:view=((-0.15,3.95,1.3),5.65,-17,-9,2,.73)
    elif k==2:
        for s in (-1,1):
            block(s*3.87,3.62,.26,.14,7.24,.15,'6d3b25')
        for j in range(-5,6):
            box(T(.78*j,7.08,1.08)@X(10),.78,.15,3.91,'218475' if j%2 else 'fff5cf')
            block(j*.78,6.55,3,.78,.45,.1,'218475' if j%2 else 'fff5cf')
        block(0,1,2.2,8,2,1.64,'985131')
        block(0,2,2.2,8.18,.19,1.75,'fff0cb')
        for j in range(-5,6):
            for z in [1.88,2.54]:kit('orange',T(.68*j,2.1,z)@S(4.7))
        box(T(0,1.13,3.1),5.6,1.94,.14,'7f251c')
        label(T(0,1.13,3.18),5.4,1.78,'1 ĐIỂM =|10.000 đ','ffd267','a12420',136)
        view=((0,3.31,1.62),8.94,9,4,0,.69)
    else:view=((0,4,0),10.92,-8,6,0,.71)
    bg=queue.copy()
    snap(f'set{k+1}',view)
    queue.extend(bg)
    if k==0:
        for n,x,z,a in [('ben',4,-5,-25),('theo',-4,-2,23),('mom',-5,-10,162),('dad',3,-14,158),('rosa',-1,-19,20)]:
            person(n,x,z,a,'Friendly Smile',(21,-19),walk=True)
        paper(person('jax',.75,2,-6,'Cheerful Grin',(89,-26),walk=True))
    if k==1:paper(person('jax',.94,.2,-12,'Joyful Smile',(107,14),(-6,4,2)))
    if k==2:person('mom',0,.2,7,'Happy Wink',(9,118),(4,3,4))
    if k==3:
        person('ben',1.9,0,-29,'Cheerful Grin',(42,14),(-10,19,0))
        person('rosa',-2.5,-.55,37,'Skeptic',(8,35),(14,6,3))
    frames.append(snap(f'shot{k+1}',view))
sheet=Image.new('RGB',(1440,640))
for i,im in enumerate(frames):sheet.paste(im.resize((360,640)),(360*i,0))
sheet.save(out/'preview.jpg',quality=95)
