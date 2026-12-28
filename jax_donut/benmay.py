"""A single static neighbourhood. Camera alternatives test coverage only."""
from stage import *
import engine as e
import random, csv
rng=random.Random(24)
@lru_cache(None)
def font(n):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
out=Path('market-proof');out.mkdir(exist_ok=True)
setup(900)
white='fff1ce'; dark='1c3546'
def b(m,x,y,z,w,h,d,c,tex=''):
    box(m@T(x,y,z),w,h,d,c,tex,2 if tex else 0)
def printboard(m,w,h,lines,bg,ink):
    key=str((lines,bg,ink,w,h))
    if key not in texs:
        im=Image.new('RGB',(1200,round(1200*h/w)),'#'+bg);p=ImageDraw.Draw(im)
        for i,s in enumerate(lines):
            size=int(im.height*.84/len(lines))
            while font(size).getlength(s)>1120:size-=3
            p.text((600,im.height*(i+.5)/len(lines)),s,font=font(size),fill='#'+ink,anchor='mm')
        texture(key,im)
    box(m,w+.1,h+.1,.1,white);flat(m@T(0,0,.056),w,h,key)
texture('oak',Image.open('oak.jpg'))
# Folded, serrated leaves. Each side has a ridge and a row of pointed blades.
def frond():
    pos=[];nor=[]
    def tri(a,b,c):
        n=unit(np.cross(np.subtract(b,a),np.subtract(c,a)))
        if n[1]<0:n=-n
        pos.extend([a,b,c]);nor.extend([n]*3)
    def rib(t,z=0):
        return (t,.32*sin(pi*t)-.24*t-.45*abs(z),z)
    for k in range(10):
        a=k/10; b=a+.1
        for side in (-1,1):
            w=side*.19*sin(pi*(a+.05))**.65
            p=rib(a); q=rib(b); r=rib(min(1,a+.15),w); h=rib(b,w*.43)
            tri(p,q,h);tri(p,h,r)
    geo('frond',pos,nor,[(0,0)]*len(pos),list(range(len(pos))))
frond()
def plant(m,s=1):
    cyl(m@T(0,.26*s,0),.74*s,.52*s,.74*s,'cc5e36')
    for a in range(0,360,45):
        draw('frond',m@T(0,.5*s,0)@Y(a)@Z(48+a%29)@S(s),'5aa23c' if a%90 else '248749')
def tree(x,z):
    # A tapered palm with a bent trunk and separate tiers of arched leaves.
    phase=abs(x*37+z*11)
    m=T(x,.23,z)@Y(phase*7)
    height=6.3+phase%3
    b(m,0,.18,0,1.7,.36,1.7,'b26c42')
    for k in range(10):
        h=height/10; d=.62-.028*k
        m=m@Z(1.9-k*.46)
        cyl(m@T(0,h*.5,0),d,h+.04,d,'9a6338' if k%2 else '81502f')
        cyl(m@T(0,h-.04,0),d+.04,.085,d+.04,'583720')
        m=m@T(0,h,0)
    for j in range(17):
        pitch=(-14,11,41)[j%3]+7*sin(j*16+phase)
        length=(3.48,3.16,2.53)[j%3]*(1+.1*cos(j+phase))
        draw('frond',m@Y(137*j)@Z(pitch)@S(length, length, length*1.35),
             ('116437','168739','70b528','26983c','488f1b')[j%5])
def house(m,i):
    palette=[('ffce63','bd4331'),('68c8c0','176783'),('fb9478','983454'),('ffedbe','168278'),('92b2e1','384c94'),('ffc88e','bf3724')]
    wall,trim=palette[i%6];n=[2,3,2,1,2][i%5];top=7+5*n
    def cube(*args):b(m,*args)
    box(m@T(0,top/2,-3.6),11.95,top,7,wall,'',-5)
    # Rounded light is avoided: real stepped trim casts a crisp shadow.
    for side in (-1,1):
        cube(side*5.64,top/2,.04,.44,top,.38,white)
        for level in range(n+1):
            cube(side*5.65,6.72+level*5,.22,.75,.24,.55,trim)
        for k in range(4):
            cube(side*5.59,.49+k*.67,.59,.82,.6,.22,'c68d6a')
        cube(side*5.95,5.77,-3.51,.28,.33,6.96,trim)
        for j in range(n):
            y=7+j*5
            cube(side*5.98,y,-3.55,.38,.23,7,white)
            cube(side*6.01,y+2.59,-3.65,.21,3.11,1.95,white)
            cube(side*6.14,y+2.59,-3.65,.12,2.8,1.72,'2c4559')
            for k in range(6):
                cube(side*6.23,y+1.56+k*.42,-3.65,.18,.25,1.73,trim)
            cube(side*6.19,y+4.23,-3.65,.72,.18,2.34,white)
    cube(0,3,-.01,10.7,5.7,.25,'244150')
    for x in (-3.64,0,3.64):
        cube(x,2.8,.15,3.39,5.1,.17,'36566e')
        cube(x,3.42,.27,3.27,3.4,.12,'69979e')
        cube(x,2.8,.36,.1,5.2,.1,white)
    for side in (-1,1):cube(side*5.6,3.25,.14,.69,6.5,.99,white)
    printboard(m@T(0,6.02,.54),10.5,1.44,[['NHÀ SÁCH','TIỆM HOA','TẠP HÓA','BÁNH MÌ','CÀ PHÊ','HỚT TÓC'][i%6]],trim,'ffffff')
    for j in range(-6,7):
        c=trim if j%2 else white
        box(m@T(j*.85,4.83,1.45)@X(14),.85,.18,2.3,c)
        cube(j*.85,4.37,2.55,.85,.43,.12,c)
    for j in range(n):
        y=7+j*5
        cube(0,y,.52,12,.38,2.22,white)
        for x in (-3.45,0,3.45):
            cube(x,y+2.36,.01,2.97,3.96,.32,white)
            for edge in (-1,1):
                cube(x+edge*1.4,y+2.36,.28,.18,3.89,.42,white)
            cube(x,y+4.39,.26,3.21,.18,.86,white)
            cube(x,y+4.55,.18,3.08,.115,.62,trim)
            cube(x,y+.47,.35,3.12,.19,.96,white)
            cube(x,y+2.36,.2,2.63,3.63,.09,'214564')
            cube(x,y+3.12,.26,2.44,1.9,.08,'5799bf')
            cube(x,y+2.36,.31,.125,3.72,.11,trim)
        for k in range(-10,11):cube(k*.55,y+.95,1.49,.09,1.67,.11,dark)
        cube(0,y+1.8,1.49,11.35,.14,.19,dark)
        if j==0:
            for a in range(3):cube(-2+a*1.9,y+1.18,1.58,1.52,1.65,.09,['f4f6f2','ec5260','338dea'][a])
        plant(m@T(4,y+.18,.92),1.36)
    cube(0,top,.16,12.18,.43,1.42,white)
    cube(0,top+.46,-.12,11.98,.52,.4,trim)
    for side in (-1,1):
        cube(side*5.84,top+.44,-3.6,.25,.91,7,white)
        cube(side*6.02,top*.5,-3.6,.15,top,.28,white)
    cube(0,top+.42,-6.87,12,.9,.24,white)
    for n in range(3):
        cube(-3+n*1.46,top+1,-3.2,1.33,.26,3.29,'285074')
        for k in range(4):cube(-3+n*1.46,top+1.15,-4.4+k*.79,1.34,.04,.048,'9bb9c9')
        cube(-3+n*1.46,top+.5,-3.2,.19,1,.2,dark)
    if i%2:
        cyl(m@T(2,top+1.67,-2),1.98,3,1.98,'91a6bd')
        for h in (1,2,3):cyl(m@T(2,top+h,-2),2.08,.12,2.08,'536781')
def bench(m):
    for side in (-1,1):
        box(m@T(side*1.82,.58,0),.23,1.16,1.37,dark)
        box(m@T(side*1.82,1.68,-.59),.17,1.64,.15,dark)
    for i in range(4):
        box(m@T(0,1.19,.54-.36*i),4.65,.14,.33,'ebbb85','oak',2)
    for i in range(3):
        box(m@T(0,1.65+i*.35,-.51),4.65,.3,.12,'e9ac76','oak',2)
    plant(m@T(3,0,0),1.38)
def district():
    sky=Image.new('RGB',(4,512));p=ImageDraw.Draw(sky)
    for j,c in enumerate(np.linspace((16,96,242),(201,245,255),512)):p.line((0,j,4,j),tuple(map(int,c)))
    texture('sky',sky)
    for a in range(0,360,90):flat(Y(a)@T(0,53,-65),136,150,'sky')
    box(T(0,-.18,-24),136,.36,80,'536279','',-2,False)
    for k in range(-10,3):b(I,0,.009,k*5,.16,.016,2.1,'f6efce')
    for k in range(-5,6):b(I,1.12*k,.014,-13,.68,.02,3.6,'fffcdb')
    for s in (-1,1):
        box(T(10*s,.1,-16),7,.25,64,'eba47c','',-1,False)
        b(I,6.49*s,.12,-16,.24,.27,64,'ffe9cb')
        b(I,6.04*s,.01,-16,.12,.018,64,'fff5b4')
        for i in range(6):house(T(12*s,0,8-i*12)@Y(-90*s),i+(1 if s==1 else 3))
        for z in (-40,-24,-15,6):tree(7.75*s,z)
        for z in (-30,-20):
            bench(T(s*8,.23,z)@Y(-90*s))
        for z in (-35,-15,5):
            b(I,s*8.4,5.1,z,.25,10.2,.28,dark)
            b(I,s*8.4,9.7,z,2.7,.16,.19,dark)
            b(I,s*7.24,9.47,z,.82,.25,.46,white)
        for k in range(3):b(I,s*(8+.47*k),9.92,-16,.061,.07,68,dark)
    for i in range(-3,4):house(T(12*i,0,-56),i+4)
    for z in (-18,-36):
        for h in (10,10.34):b(I,0,h,z,21,.064,.064,dark)
    for i in range(-12,13):
        x=.8*i;y=9.92+.011*x*x
        b(I,x,y,-16,.81,.066,.077,dark)
        box(T(x,y-.38,-16)@Z(4*sin(i)),.61,.74,.04,['f94e43','ffbe26','009982','2285d9'][i%4])
    # Clock at the far end of the market street
    q=T(0,0,-49)
    box(q@T(0,16,0),9,16,4,'f4b15c','',-5)
    for s in (-1,1):
        b(q,s*4,4,0,1.42,8,4,'fde2a1')
        for h in (.55,6.7,7.7):b(q,s*4,h,0,1.87,.49,4.45,'bf4932')
        for k in range(9):
            b(q,s*(3.31-.135*k),6.73+.15*k,0,.32,.29,4,white)
        b(q,s*3.93,15.8,2.02,.53,15.4,.36,white)
        for x in (8,13):
            b(q,s*x,4,0,1,8,3,white)
            b(q,s*x,8,0,7.5,1.2,4,'cf4935')
            for k in range(4):b(q,s*x,8.67+.36*k,0,7.7-.35*k,.38,4.8-.42*k,'147071')
    b(q,0,10,2.25,9.81,.64,1.7,'157374')
    for i in range(-2,3):b(q,i*1.35,11.56,2.1,.72,1.9,.21,'305366')
    b(q,0,15.38,2.16,9.4,.34,.65,white)
    for h in (16,22,23):b(q,0,h,0,9.54,.54,5,white)
    cyl(q@T(0,19,2.1)@X(90),4.9,.27,4.9,'244460')
    cyl(q@T(0,19,2.28)@X(90),4.4,.2,4.4,'fff8d8')
    for a in range(0,360,30):box(q@T(0,19,2.4)@Z(a)@T(0,1.82,0),.12,.3,.06,dark)
    for a in (-62,15):box(q@T(0,19,2.44)@Z(a)@T(0,.76,0),.16,1.52,.08,dark)
    for k in range(6):b(q,0,24+.48*k,0,10-1.44*k,.53,6.5-k,'b6342b')
from landmarks import town as town_marks
stall=town_marks.at('kiosk')
def fruit():
    q=stall
    for x in (-3.52,3.52):
        b(q,x,3.18,-.6,.16,6.36,.16,'784624')
    for j in range(-6,7):
        c='ef3946' if j%2 else 'fff1c6'
        box(q@T(.62*j,6.27,-.45)@X(12),.62,.18,4.6,c)
        b(q,.62*j,5.57,1.81,.62,.46,.09,c)
    b(q,0,1,0,7,2,2,'ac7051','oak')
    for i in range(-3,4):b(q,i,1.05,1.02,.97,1.9,.1,'f6d097','oak')
    for x in (-2.35,0,2.35):
        b(q,x,2,0,2.32,.2,2.3,'e8b169','oak')
        for j in range(4):
            for k in range(3):
                t=q@T(x+(j-1.5)*.56,2.35+.06*sin(j+k),.53*(k-1))
                ball(t,.59,.56,.58,'ff861c' if x<0 else 'a0c934' if x>0 else 'e82e29')
                draw('frond',t@T(0,.29,0)@Z(29)@S(.28,.14,.32),'357032')
        b(q,x,2.2,1,2.28,.36,.14,'f4cc8e','oak')
    b(q,0,1.49,1.34,4.74,2.32,.18,'ffde97','oak')
    printboard(q@T(0,1.49,1.46),4.51,1.88,["TRÁI CÂY","BẾN MÂY"],"ffdf86","9a222a")
    plant(q@T(-2.83,0,1.72),1.36)
    plant(q@T(2.93,0,1.6),1.15)
def quay():
    box(T(0,-1.4,34),134,.35,45,'169fb0','',-4,False)
    b(I,0,-1.03,15,130,2,2,'8a6961')
    for k in range(-22,23):
        b(I,k*2.8,-.23,15.96,2.77,.43,.36,'caa679')
        b(I,k*2.8,-.77,15.99,2.77,.6,.23,'70564b')
        b(I,k*2.8,-1.12,15.99,2.77,.21,.24,'37565a')
    for s in (-1,1):
        for i in range(4):
            house(T(s*(18+i*12),0,14.1),i+(0 if s>0 else 3))
            tree(s*(22+i*12),16)
        for j in range(4):
            house(T(s*26,0,-5-j*13),j)
        for i in range(9):
            box(T(s*(27+i*4),1,-52+sin(i)*5)@Y(32*i)@Z(43),19,21+i,22,'589875')
    for j in range(42):
        z=16+j*.77; y=.4+1.84*sin(pi*j/41)
        b(I,0,y-.34,z,7.8,.48,.765,'ffdeaf','oak')
        for s in (-1,1):
            b(I,s*3.64,y+1.32,z,.22,.22,.82,'bb291c')
            b(I,s*3.64,y+.46,z,.18,.16,.82,'cf4229')
            if j%3==0:
                b(I,s*3.64,y+.61,z,.31,1.94,.32,'ab291f')
                ball(T(s*3.64,y+1.68,z),.43,.4,.43,'ffbe41')
    for x in (-4.7,4.7):
        b(I,x,4.7,15.8,.41,9.4,.41,'982f25')
        for d in (-1,1):
            cyl(T(x+d*.77,7.1,15.8),1.15,1.42,1.15,'ff482a')
            for h in [6.36,7.84]:cyl(T(x+d*.77,h,15.8),.76,.17,.76,'ffd156')
    b(I,0,8.41,15.8,12,.32,.55,'ab2c25')
    printboard(T(0,8.92,16.21),6.4,1.71,['BẾN MÂY'],'12616b','ffdf87')
    for k in range(4):b(I,0,9.97+k*.24,15.8,13-.75*k,.26,2.7-.53*k,'186269')
    for x,z in [(10,21),(22,19),(-12,20),(-22,23)]:
        q=T(x,-.91,z)@Y(x*1.45)
        for j in range(-6,7):
            y=.36*(j/6)**4
            b(q,.65*j,y,0,.67,.68,2.6-.048*j*j,'8e3322')
            b(q,.65*j,y+.4,0,.68,.13,2.7-.048*j*j,'eeb354')
        for a in (-1,1):
            for s in (-1,1):b(q,a*1.9,1.6,s,.12,2.4,.12,'894b2d')
        for j in range(-4,5):
            box(q@T(0,2.95-.033*j*j,.32*j)@X(j*10),4.65,.13,.37,'ffba35' if x>0 else '14a986')
        for j in range(5):ball(q@T(-2.7,.61,.62*sin(j*5)),.61,.67,.64,'ec7b29')
def lane():
    for i in range(3):
        q=T(-8,.25,-4-i*4)
        for a in (-1,1):
            cyl(q@T(.83,.84,a*1.46)@Z(90),1.47,.24,1.47,'202430')
            cyl(q@T(.83,.84,a*1.46)@Z(90),.85,.26,.85,'a2b7ba')
        b(q,.83,1.55,0,1,1,2.66,['d8322a','3995c3','fff4ab'][i])
        b(q,.83,2.12,-.43,1.1,.25,1.97,'34252c')
        b(q,.83,2.1,1.34,1.2,1.48,.42,'bb3930')
        b(q,.83,2.82,1.35,1.9,.16,.16,'29313d')
        ball(q@T(.83,2.71,1.65),.69,.66,.41,'fff4bd')
    printboard(T(0,13.5,-46.85),5.8,2.1,['CHỢ MÂY'],'126159','ffdf88')
    for z in (-10,-26):
        for x in range(-6,7,3):
            y=10.3+.023*x*x
            b(I,x,y+.94,z,.06,1.87,.06,dark)
            ball(T(x,y,z),1.08,1.26,1.08,'f74726' if x else 'ffb71e')
            cyl(T(x,y-.74,z),.095,.58,.095,'ffbe31')
        b(I,0,11.96,z,24,.076,.074,dark)
district();quay();lane();fruit()
scene=queue.copy();queue.clear()
views=[((0,7,-12),48,-12,29,0,.84),((1,5,-13),17,-7,5,0,.85),((4.5,5.8,15),25,17,14,0,.93)]
if __name__=="__main__":
    sheet=Image.new('RGB',(1080,640))
    for i,v in enumerate(views):
        queue.extend(scene);camera(*v)
        print('camera',i,e.eye)
        im=Image.fromarray(render(water_height=-1.225))
        im.save(out/f'benmay{i+1}.png')
        sheet.paste(im.resize((360,640),Image.Resampling.LANCZOS),(i*360,0))
    sheet.save(out/'cast.jpg',quality=96)
