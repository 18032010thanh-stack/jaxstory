"""One front-facing festival camera. Fabric gathered on the cart's right hinge."""
from ..common.core import *
from ..common.social import PHONE,layout,phone
CAM={
 'impact':cam((-4.65,3.28,3.95),11.9,-9,9,'See Mimi push Jax and the cart handle before the curtain opens.',.48),
 'house':cam((0, 3.2, 1.65),14.9,0,10,'Fixed recital angle preserves hands and the face under the deck.',0.64),
 'wing':cam((0,3,2),13,62,10,'Test the front upright against the seated face.'),
 'child':cam((-1,2.8,7.6),7,145,6,'Story cut to row A. Never the festival feed.'),
 'bow':cam((0,3.2,5.6),10.4,0,4,'Shared grip and voluntary bow.'),
 'phone':PHONE}
PREVIEW=(96,'house')
HIT=812

def state(f):
    cart=key(f,(0,-1.65),(39,0),(382,0),(445,9))
    gather=phase(f,48,91)
    fold=phase(f,300,327)
    # A front hem ring travels with the moving edge of the gathered cloth.
    edge=cart-3.05+5.37*gather
    hem=np.array([edge,3.58+1.08*fold,2.16])
    bow=phase(f,948,970)*(1-phase(f,978,989))
    people={}
    if f<36:
        people['j'],people['a']=push(f,'a',-4,3.8)
        if f<7: people['j']['arms']=(12,-90)
    elif f<840:
        x,z=key(f,(35,(-1.76,4.48)),(79,(-5.05,3.6)),(197,(-5.05,3.6)),
                (283,(3.81,3.64)),(328,(3.81,3.64)),(364,(4.08,4.75)),(468,(4.08,5.5)))
        lift=phase(f,288,302)*(1-phase(f,328,346))
        assist=phase(f,329,350)*(1-phase(f,389,410))
        swing=key(f,(410,0),(462,55),(479,154),(498,22),(560,18))
        j=pose('j',x,z,180*lift,'sad' if f<213 else 'wink' if 401<=f<414 else 'happy',
               arms=(76*assist+15+swing,90*lift+58*fold*lift),leg=walk(f,36,79)+walk(f,197,283,5)+walk(f,330,388))
        if 301<=f<=328:
            # Follow the circular reach of the raised arm around the shoulder.
            a=90+degrees(np.arcsin(1.08*fold/1.58))
            j=pose('j',edge+1.5,2.16+1.58*sin(radians(a)),180,'smile',(0,a))
        people['j']=j
        if f<152: people['a']=pose('a',-8.5,2,47,'laugh')
    if 36<=f<201:
        # Grip from in front, move with the ring, then release it.
        people['b']=pose('b',edge+1.5+phase(f,92,126)*3.5,3.74,180,
                        'cool',arms=(0,90-84*phase(f,92,132)),turn=78,leg=walk(f,49,91,2))
    bx,bz=key(f,(0,(cart,0)),(155,(cart,0)),(202,(.76,.22)),(308,(.76,.22)),
              (347,(.08,4.75)),(395,(.08,5.45)),(495,(0,5.45)),(545,(.145,8.0)),(549,(.145,8.0)),(600,(0,5.4)),
              (840,(-2.25,5.6)),(876,(-5.3,4.1)),(900,(-5.3,4.1)),(936,(-2.25,5.6)))
    stand=phase(f,349,389)
    give=phase(f,506,542)
    early=phase(f,429,446)*(1-phase(f,465,485))
    hide=phase(f,124,145)*(1-phase(f,204,234))
    nod=phase(f,412,420)*(1-phase(f,420,430))
    ben=pose('k',bx,bz,0,'wow' if f<122 else 'sad' if f<211 else 'smile' if f<426 else 'happy',
             (62+85*early-6*give,145*hide+79*phase(f,321,347)*(1-phase(f,385,401))),
             (0,32*hide),nod=23*hide+19*nod,y=1.57+1.43*stand,sit=1-stand,leg=walk(f,495,545,2))
    if f>=840:
        join=phase(f,901,935)
        ben=pose('k',bx,bz,-63*(1-join),'wow' if f<901 else 'happy',(0,86*join),
                 turn=61*(1-join),leg=walk(f,840,876,2)+walk(f,901,936,2),tilt=26*bow,nod=14*bow)
        people['j']=pose('j',2.25,5.6,face='smile' if f<934 else 'happy',
                         arms=(86*phase(f,853,881),0),turn=-39*(1-join),tilt=26*bow,nod=14*bow)
    if 349<=f<=394:
        # Rigid hand-to-hand support while rising, both wrists travel together.
        jy=people['j']['m'][1,3]+.58
        by=ben['m'][1,3]+.58
        a=degrees(np.arcsin((jy-by)/(2*1.36)))
        ben['arms']=(ben['arms'][0],90+a)
        people['j']['arms']=(90-a,0)
        people['j']['m']=T(bx+3.98,3,bz)
    people['k']=ben
    for i,w in enumerate(('n','d')):
        small=pose(w,-2.45+4.9*i,10.8,180,'laugh' if 122<=f<163 or 481<f<572 else 'happy',
                   (0,30+117*phase(f,203+i*445,228+i*445)),y=1.58,sit=True,scale=.73)
        if i==0: small['arms']=(145*phase(f,503,543),small['arms'][1])
        small['nod']=-19
        small['m'][2,3]-=.30*phase(f,503,543) if i==0 else 0
        people['row'+str(i)]=small
    if 36<=f<840:
        look(people['j'],pt(head(people['row0'])) if 210<=f<272 or 392<=f<401 else hem if 283<=f<328 else pt(head(ben)))
    if 232<=f<414: look(ben,pt(head(people['row0' if f<301 else 'j'])))
    wand=palm(people['j'],0)
    other=palm(ben,1)
    return dict(people=people,cart=cart,gather=gather,fold=fold,hem=hem,bow=bow,
                flowers=palm(ben,0) if f<543 else key(f,(543,palm(ben,0)),(552,palm(people['row0'],0))),
                wand=wand,other=other,ui=layout(f,HIT,'d',24) if 748<=f<840 else None)

def flowers(g,p,scale,c):
    m=T(*p)@S(scale)
    for i in range(-2,3):
        h=1.14-.14*abs(i)
        g.bar(p,pt(m,i*.29,h,0),.063,'138360')
        for a in range(0,360,72):
            g.ball(m@T(i*.29,h)@Z(a)@T(0,.17),.29,.38,.19,c if i%2==0 else gold)
        g.ball(m@T(i*.29,h,.13),.24,.24,.18,cream)
    g.box(m@T(0,.29),.48,.21,.29,red)

def hall(g,f):
    g.planks(34,19,-1)
    if 204<=f<248 or 677<=f<760:g.box(T(0,6,23.2),52,47,.4,'42253b')
    g.box(T(0,14.3,-7.46),36,5,.38,ink)
    g.box(T(0,-1.22,16),36,.34,36,ink)
    g.box(T(0,6,-7.45),34,14,.36,'542737')
    for x in range(-14,15):
        g.cyl(T(x,6,-6.9),1.27,12,1.32,'702038' if x%2 else '932a41')
    for i in (-1,1):
        g.box(T(i*11,5,-4),5,10,.3,ink)
        for j in range(7): g.box(T(i*(8.3+j*.31),5,-3.7),.27,10,.24,'b87642')
        g.plaque(T(i*11,7,-3.8),2,.73,'EXIT','146962')
        for j in range(4):
            g.cyl(T(i*6,10,2*j)@X(20),.55,.93,.55,ink)
            g.cyl(T(i*6,9.53,2*j-.17)@X(20),.49,.05,.49,cream)
    g.plaque(T(0,7.5,-6.11),11,1.45,'SPRING SHOW',ink,gold)
    for i in range(3):
        y=-1.1+i*.53
        g.box(T(0,y-.22,13.8+i*3.4),36,.44,3.4,ink)
        for j in (-3,-2,-1,0,1,2):
            g.seat(T(j*4.9+2.45,y,13.8+i*3.4)@Y(180),'67353c')
    for x in range(-8,9,2):
        g.cyl(T(x,.06,8.27),.39,.13,.39,cream if f<447+x else gold)

def table(g,s):
    m=T(s['cart'],0,0)
    g.box(m@T(0,5.02),6.65,.27,4.35,'ba7751','wood',2)
    g.box(m@T(0,4.77,2.06),6.57,.25,.25,gold)
    for i in (-1,1):
        for j in (-1,1):
            g.box(m@T(i*3.08,2.61,j*1.87),.2,4.52,.2,steel)
            g.cyl(m@T(i*3.08,.19,j*1.87)@Z(90),.38,.24,.38,ink)
    g.box(m@T(0,.075),5.86,.15,3.5,ink)
    g.bar(pt(m,-.85,3.58,2.18),pt(m,-.85,4.75,2.18),.09,steel)
    # Rightmost corner folds upward only after the horizontal pull.
    for i in range(20):
        h=4.32-4.23*s['fold']
        w=(6.1-5.37*s['gather'])/20
        q=m@T(3.05-w*(i+.5),4.66-h/2,2.16+.053*(i%2))
        g.box(q,w+.012,h,.09,('353387','5348b3')[i%2])
        g.box(q@T(0,-h/2,.05),w,.066,.06,gold)
    g.ball(T(*s['hem']),.23,.23,.23,gold)

def compose(frame,camera_id):
    s=state(frame)
    post=600<=frame<840
    g=Stage(CAM[camera_id],{} if post else s['people'])
    if camera_id=="child":g.e.camera((0,2.72,10.8),9.85,180,7,0,1.57)
    if post:
        if 677<=frame<760:
            hall(g,frame)
            for i,w in enumerate(('n','d')):
                p=pose(w,(-1 if i==0 else 1)*2.45,10.8,180,'laugh',(35,30+126*phase(frame,689+32*i,706+32*i)),y=1.58,sit=True,scale=.73)
                actor(**p)
                flowers(g,palm(p,1),.55,mint if i==0 else red)
            return
        g.home()
        phone(g,'Duo','Front row magic',frame,s['ui'],group=[('Ben','23abda'),('Jax','167dff')],
              icon='D',alert='Too soon!' if frame<711 else 'Try it together')
        return
    hall(g,frame)
    table(g,s)
    flowers(g,s['flowers'],.83,'fa526c')
    flowers(g,palm(s['people']['row0'],1),.54,'48c5f1')
    if 411<=frame<600 or frame>=840:
        d=s['wand']
        axis=Z(90 if frame>=840 else -28+108*phase(frame,465,482))
        p=T(*d)@axis
        g.cyl(p@T(0,.75),.14,2.82,.14,ink)
        for y in (-.63,2.11): g.cyl(p@T(0,y),.18,.36,.18,cream)
