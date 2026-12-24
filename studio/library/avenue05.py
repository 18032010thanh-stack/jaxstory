"""EP05 V2. Street-level exterior, photographed skyline and practical hotel facade."""
from library.backlot import *

@lru_cache(None)
def streetscape():
    texture('wharf',Image.open(ROOT/'canary_wharf.jpg'))
    for name in ('asphalt_02','concrete_tile_facade'):
        texture(name,Image.open(ROOT/(name+'.jpg')))
    grid('wharf',[[[40*cos(b)*sin(a),.58+40*sin(b),-40*cos(b)*cos(a),0,1,0,
                   .40+a/(2*pi),.408-b/pi] for a in np.linspace(-2.49,3.69,162)]
                 for b in np.linspace(-.34,1.57,42)])

@lru_cache(None)
def windows(key):
    # Reflect staggered towers in individual glass bays. Interior lights sit behind mullions.
    rng=random.Random(key+57)
    w,h=1024,1536
    im=Image.new('RGB',(w,h),'#23313f')
    d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h
        d.line((0,y,w,y),tuple(int(c*(1-.65*t)) for c in (156,195,218)))
    for i in range(8):
        a=rng.randint(-150,980)
        b=rng.randint(220,1190)
        shift=rng.randrange(10,91)
        wide=rng.randrange(89,220)
        d.polygon([(a,b),(a+wide,b-shift),(a+wide,h),(a,h)],rng.choice(['#485666','#324559','#536774','#243241']))
        for y in range(b+11,h+100,23):
            d.line((a,y,a+wide,y-shift),'#223346',5)
    for y in range(0,h,192):
        for x in range(0,w,128):
            t=rng.random()
            if t<.125:
                d.rectangle((x,y,x+128,y+192),'#ac8865')
                d.rectangle((x+10,y+14,x+123,y+21),'#ffefc0')
                for u in range(x+55,x+128,14):d.line((u,y,u,y+180),'#635548',3)
            elif t<.36:
                d.rectangle((x,y,x+128,y+rng.randrange(22,131)),'#88959f')
            d.rectangle((x,y,x+6,y+192),'#1c2b38')
            d.rectangle((x,y+178,x+128,y+192),'#263848')
            d.line((x+7,y,x+7,y+192),'#bbc9d5',2)
            d.line((x,y+48,x+127,y+48),'#1c3039',5)
    name='facade05'+str(key)
    texture(name,im)
    return name

def exterior(m,w,h,d,style):
    color=['ddd2c0','986d57','c2c6c3','9a9b99'][style%4]
    wall='red_brick_03' if style%4==1 else 'concrete_tile_facade'
    box(m@T(0,h*.5,0),w,h,d,color,wall,2)
    # Front and street-facing elevations, recessed floors, lintels and parapets.
    for side,width,depth in [(0,w,d),(90,d,w),(-90,d,w)]:
        face=m@Y(side)@T(0,0,depth*.5+.009)
        floors=max(1,round((h-.76)/.586))
        fh=(h-.76)/floors
        for j in range(0,floors,8):
            n=min(8,floors-j)
            box(face@T(0,.68+(j+n*.5)*fh,0),width-.09,n*fh,.026,'ebf4ff',windows((style+j//8)%5),0,False)
        for i in range(floors+1):
            box(face@T(0,.68+i*fh,.023),width+.02,.075 if style%2 else .027,.079,color,wall,2,False)
        for i in range(-3,4,2):
            box(face@T(i*width*.124,h*.5,.036),.065 if style%2 else .025,h,.065,color,wall,2,False)
        box(face@T(0,.33,.006),width-.08,.59,.064,'a3b5b5',windows(style%5),0)
        box(face@T(0,.623,.083),width,.052,.209,'333a47')
    box(m@T(0,h,0),w+.09,.089,d+.1,'6c6e71')

def hotel(m,crush=0):
    """Use the same local origin, marquee, glazing and roof on both scales."""
    streetscape()
    q=m@S(1,1-.956*crush,1)
    # The same stucco and window modules are used on the miniature.
    exterior(q,1.84,2.604,1.961,1)
    for x in (-.82,.82):
        box(q@T(x,.34,1.16),.04,.68,.04,'ba8949')
    box(q@T(0,.698,1.14),1.85,.07,.48,'b08444')
    for i in range(12):box(q@T(-.828+.151*i,.661,1.36),.038,.023,.035,'fffbb3','',1,False)
    lit_sign(q@T(0,.837,1.336),1.72,.285,'H O T E L','9d1723','fff4c6')
    for x in (-.578,.578):
        box(q@T(x,.864,1.39),.245,.009,.02,'fbd774','',1,False)
    box(q@T(0,.355,1.027),.51,.629,.072,'171e2b')
    for x in (-.112,.112):
        box(q@T(x,.34,1.074),.202,.533,.018,'b7a88a')
        box(q@T(x*.35,.33,1.098),.018,.165,.023,'fff3b7')
    for x in (-.847,.847):
        box(q@T(x,1.68,1.022),.09,1.821,.146,'be9677','concrete_tile_facade',2)
    for i in range(3):
        box(q@T(-.799,1.15+i*.59,1.1),.17,.049,.058,'ffcf72','',1,False)

def signal(m):
    box(m,.219,.611,.172,'373939')
    for k in range(3):
        a=m@T(0,.19-.19*k,.096)
        cyl(a@X(90),.16,.087,.16,'111824')
        draw('cyl',a@T(0,0,.045)@X(90)@S(.137,.012,.137),('512128','5e3f1d','3affbd')[k],'',1,False)
        box(a@T(0,.081,.051),.167,.015,.164,'393c3e')

def street_board(root,cut):
    streetscape()
    box(root@T(0,-.042,0),24,.075,17.7,'697379')
    box(root@T(0,-.017,0),4.44,.034,17.7,'ccccd4','asphalt_02',2,False)
    for s in (-1,1):
        box(root@T(s*.042,.004,0),.022,.006,17.7,'ffb337')
        box(root@T(s*2.19,.028,0),.83,.062,17.7,'e0ddd6','concrete_pavers_02',2,False)
        box(root@T(s*1.756,.036,0),.056,.074,17.7,'b4b5bd')
        for i in (-1,0,1):
            box(root@T(s*1.153,.006,i*4.44),.033,.006,1.67,'fff7e6')
        for i in (-1,0,1):
            if s>0 and i in (-1,0):continue
            if i==1 or (cut and i==0):continue
            exterior(root@T(s*4.35,0,i*4.44+.51),3.78,3.56,4.34,(i+2*s)%4)
        for i in (-1,0,1):
            if i==1 and cut:continue
            exterior(root@T(s*9.05,0,i*4.46),3.46,2.15+.49*((i+s)%4),3.56,(i+s)%4)
    for i in range(-7,8):box(root@T(i*.233,.014,1.69),.145,.004,.564,'e2dfd2')
    for x in (-1,1):box(root@T(.826*x,.006,2.22),1.63,.009,.078,'eee9dc')

def canyon(full=True):
    streetscape()
    draw('wharf',I,'ffffff','wharf',1,False)
    for i in range(-7,3):
        z=i*4.44
        box(T(0,-.058,z),4.44,.111,4.445,'ccccd4','asphalt_02',2,False)
        for s in (-1,1):
            box(T(s*.042,.001,z),.022,.004,4.44,'ffb337','',0,False)
            box(T(s*1.153,.001,z),.033,.006,1.67,'fff7e6','',0,False)
            box(T(s*2.19,.028,z),.83,.062,4.449,'e0ddd6','concrete_pavers_02',2,False)
            box(T(s*1.756,.036,z),.056,.074,4.443,'b4b5bd')
            if i in (0,-1) and s>0:continue
            if i>=-4 and (i!=1 or s<0):
                h=(9.89,7.31,12.72,5.11,7.12,13.48,9.1)[(i+2*s)%7]
                exterior(T(s*4.35,0,z+.51),3.78,h,4.34,(i+2*s)%4)
                if not full:continue
                if i<1:
                    k=T(1.89*s,.065,z+1.18)
                    cyl(k@T(0,1.285,0),.045,2.57,.045,'303b46')
                    box(k@T(-.246*s,2.57,0),.571,.032,.045,'303b46')
                    box(k@T(-.519*s,2.562,0),.32,.076,.116,'36363b')
                    box(k@T(-.52*s,2.517,0),.27,.03,.091,'ffffd8','',1,False)
                    if i in (0,-1,-2):
                        lit_sign(k@T(0,1.686,0)@Y(-s*14),.611,.146,['METRO','PARK','24 H'][abs(i)],'154b52')
    for i in range(-7,8):box(T(i*.233,.014,1.69),.145,.004,.564,'e2dfd2','',0,False)
    for x in (-1,1):box(T(.826*x,.006,2.22),1.63,.009,.078,'eee9dc')
    if not full:return
    for x in (-1,1):
        cyl(T(1.75*x,1.613,-4),.056,3.23,.056,'262433')
        box(T(x*.91,3.18,-4),1.78,.047,.062,'323945')
        signal(T(x*.829,2.856,-4))
        if x<0:continue
        for i in range(16):
            def pt(j):return (x*1.75*(j/8-1),3.59-.32*sin(pi*j/16),-4)
            link(pt(i),pt(i+1),.009,'282833')
    lit_sign(T(-.11,3.01,-3.899),.968,.253,'6th AVE','0f6048')
    for i in range(7):
        k=T(-2.38,.81,2.48-.502*i)
        box(k@T(.198,0,0)@Z(-13),.65,.061,.5,'9b3032' if i%2 else 'fff2cf')
    lit_sign(T(-2.108,1.213,2.392)@Y(42),.71,.241,'CAFE','30665f')
    for i in (-2,-1,0):
        x=-2.019
        z=-.91+i*3.14
        for y in (.25,.68):box(T(x,y,z),.078,.06,1.73,'41424a')
        for j in range(4):box(T(x,.38,z-.84+.56*j),.038,.76,.036,'383945')

def cab(m,spin):
    # Keep the Kenney chassis and add a taxi light, trim, lamps, bumpers and glass.
    kit('taxi',m,spin)
    box(m@T(0,.538,1.391),1.39,.34,.075,'efa613')
    box(m@T(0,.578,1.435),.748,.224,.017,'302f32')
    for i in range(7): box(m@T((i-3)*.095,.57,1.45),.021,.174,.018,'b3bdbd')
    box(m@T(0,.361,1.442),1.443,.066,.082,'b0b7b3')
    lit_sign(m@T(0,.405,1.502),.334,.092,'NY 305','ec9927','241917')
    for s in (-1,1):
        box(m@T(.522*s,.57,1.446),.259,.135,.047,'fff9d8','',1)
        box(m@T(s*.756,.842,.555),.188,.115,.117,'464043')
        for i in range(17):
            box(m@T(s*.66,.639,-.68+i*.082),.014,.091,.082,'192635' if i%2 else 'fff2c2')
    box(m@T(0,1.055,.558)@X(-23),1.18,.605,.052,'465c68',windows(1),0)
    for k in (-1,1):
        box(m@T(k*.612,1.043,.544)@X(-23),.039,.592,.071,'eea817')
    box(m@T(0,.737,.823),1.334,.062,.264,'df9011')
    box(m@T(0,1.327,.023),1.238,.059,.807,'d99621')
    lit_sign(m@T(0,1.481,.147),.634,.224,'TAXI','ffcb43','182433')

def city_cars(f):
    for j in range(7):
        z=4.57-1.447*j-(.095 if j%2==0 else .076)*f
        x=-.572 if j%2==0 else -1.41
        m=T(x,.005,z)@Y(180)@S(.273)
        kit(('sedan-sports','van','police','van','police','sedan-sports','van')[j],m,f*61)
        box(m@T(0,.431,-1.329),1.229,.213,.071,'232634')
        for s in (-1,1):box(m@T(.479*s,.586,-1.362),.297,.121,.051,'fa2b27','',1,False)
        box(m@T(0,.477,-1.373),.362,.142,.043,'ffbf3d')
        ball(T(x,.003,z),.526,.019,.852,'252333')
    for j in range(5):
        z=-6.73-2.475*j+min(f,55)*.065
        kit(('van','sedan-sports','police')[j%3],T(.391 if j%2 else 1.339,.005,z)@S(.294),f*47)
    ball(T(.616,.003,car_z(f)),.565,.02,1.03,'191a27')
    cab(T(.616,.006,car_z(f))@S(.341),f*65)


def commuters(f):
    # The left pavement remains clear of the shoe. Stagger strides and a glance up.
    for i,(code,z,walkdir,x) in enumerate([('fan4',1.03,1,-2.236),('fan1',-1.8,-1,-2.24),
                                          ('fan3',-2.82,1,-2.132),('fan8',-5.99,1,-2.331)]):
        stop=phase(f,37+3*i,51+3*i)
        step=sin(f*.319+i*2.5)*(1-stop)
        travel=.016*min(f,51+i*3)
        m=T(x,.359+abs(step)*.011,z+walkdir*travel)@Y((0 if walkdir==1 else 180)+walkdir*59*stop)@S(.099)
        actor(code,m,'wow' if stop>.5 else 'smile',sit=False,leg=31*step,nod=-31*stop,
              turn=walkdir*24*stop,arms=(13-23*step,12+23*step+53*stop))
