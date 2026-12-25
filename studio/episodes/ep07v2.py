"""Lunch live. World +Z is the shared camera axis at both lunch tables."""
from bisect import bisect_right
from library.actions import *
from episodes.ep07 import (limb,palm,can,sandwich,tray,between,room07,guest_seat,
                           carry,stand,toast,lunch,prop)
from episodes.ep07v2_clock import *

def push(f):
    hit=between(f,0,8)
    settle=between(f,12,36)
    return -2.62-1.11*hit+.23*settle, 21*hit-25*settle+4*between(f,36,44)

def chair_center(f):
    t=between(f,49,75)
    return .06+2.23*t,-.27-1.06*t

def held_meal(base,t):
    box(base@T(0,.05,0),2.98,.1,1.47,'187d97')
    box(base@T(0,.11,0),2.92,.029,1.42,'94ead9')
    for side in (-1,1):
        box(base@T(1.47*side,.157,0),.05,.13,1.45,'1694a6')
    sandwich(base@T(-.42-.12*t,.126,.06))
    sandwich(base@T(.72-.16*t,.126,.04))
    prop('orange',base@T(-1.09-.14*t,.126,.32+.14*t)@S(2.55))
    can(base@T(-1.13,.126,-.27)@Z(9*t))

def lunch_line(f,u):
    room07()
    desk(.06,1.79)
    tray(T(1.18,2.52,1.92))
    x,z=chair_center(f)
    chair(x,z)
    # The hand travels with the chair back after contact.
    a=T(x-1.26,3,z-2.01)
    pull=between(f,39,49)
    actor('a',a,'laugh' if f>52 else 'smile',turn=-28+36*pull-43*between(f,67,79),
          nod=11+6*sin(.3*f),sit=False,arm_pose={1:limb(a,1,21+49*pull,10)},leg=18*sin(f*.32)*sin(pi*between(f,49,75)))
    withdraw=between(f,8,29)
    b=T(1.34-1.10*between(f,0,8)+3.35*withdraw,3,1.57-1.47*withdraw)@Y(-70+31*withdraw)
    arm=limb(b,0,88-56*withdraw,-15+12*withdraw)
    actor('b',b,'laugh' if f>5 else 'smile',turn=32-27*withdraw,nod=6*sin(.38*f),sit=False,
          arm_pose={0:arm},arms=(0,19+37*withdraw),leg=13*sin(f*.31)*(1-withdraw))
    jx,roll=push(f)
    j=T(jx,3-.18*sin(pi*between(f,0,27)),.38)@Z(roll)
    wobble=between(f,3,15)*(1-between(f,25,40))
    actor('j',j,'panic' if 2<=f<29 else 'wow' if f<51 else 'sad',
          turn=14+19*between(f,33,60),nod=26*wobble,roll=-roll*.39,sit=False,
          arm_pose={i:limb(j,i,71,8) for i in range(2)},leg=-26*sin(pi*between(f,0,27)))
    base=j@T(0,.4,1.33)
    held_meal(base,wobble)
    if f<23:
        camera((-.74-.69*u,3.76,.7),7.94+.86*u,-9,12,-3*sin(pi*u),.8)
    elif f<44:
        camera((jx,3.72,1.71),4.34-.45*u,-6,21,1.2*sin(pi*u),.73)
    else:
        camera((-.41,3.06,-.26),9.27-.32*u,-24,35,0,.85)

def compare(f,u):
    room07()
    who='b' if f<110 else 'a' if f<140 else 'j'
    n={'b':100000,'a':50000,'j':0}[who]
    if f<140:
        sign=1 if who=='b' else -1
        p=raise_phone(who,T(0,3,0),f/30,n,pop(u*3.4),'laugh',mode='stats',twist=sign*4*(1-u))
        t=between(f,86 if f<110 else 116,99 if f<110 else 129)
        camera((0,3.76-.71*t,.85+.79*t),3.21-1.84*t-.06*u,sign*5*(1-t),6,sign*2*(1-u))
    else:
        # Set the lunch down before checking the channel.
        desk(0,2)
        tray(T(0,2.52,1.89))
        p=raise_phone('j',T(0,3.44,0),f/30,0,1,'sad',mode='stats')
        camera(p[:3,3]+np.array([0,.25,0]),1.26-.12*u,1,14,0,.68)

def solo(f,u):
    lunch()
    tray(T(0,2.52,1.79))
    if f<202:
        actor('j',T(0,2.59,0),'cry',turn=8,nod=7+15*u,tear=u,arms=(74,77))
        camera((0,4.06,.11),2.87-.44*u,18,8)
    else:
        guest_seat()
        phone(stand(),mode='off')
        read=between(f,301,317)
        glance=between(f,384,406)
        actor('j',T(0,2.59,0),'sad' if f<310 else 'wow' if f<402 else 'smile',
              turn=-19*(1-read)+3*glance,nod=18-10*read-10*glance+2*sin(.18*f),arms=(76,77))
        if f<234:camera((0,2.9,1.88),7.3-.76*u,48,28,0,.8)
        elif f<325:camera((.03,3.94,.87),3.94-.31*u,34,10,0,.83)
        else:camera((0,3.48,1.71),5.78+.95*u,49,19,0,.79)

def meal_feed(f):
    """Render Jax at the actual viewer axis, without a second camera prop."""
    lunch()
    day=2 if f>=697 else 1 if f>=644 else 0
    share=between(f,450,471)
    cheers=483<=f<644
    tray(T(0,2.52,1.78),day,share,not cheers)
    m=T(0,2.59,0)
    if cheers:
        toast('j',m,f,488)
    else:
        reach=between(f,431,450)-between(f,471,482)
        wave=between(f,700,722)*(1-between(f,746,762))
        snack=between(f,746,775)*(1-between(f,803,825))
        a=limb(m,1,76+7*reach+47*wave,32*reach,.05+1.12*share*reach)
        b=limb(m,0,77+44*snack,47*snack)
        actor('j',m,'sad' if f<320 else 'wow' if f<392 else 'happy' if f>451 else 'smile',
              nod=7+5*sin(.125*f)+7*reach,turn=8*reach,roll=3*sin(.09*f),
              arm_pose={0:b,1:a},out=(0,12*wave))
    if 418<=f<483:
        camera((0,3.49-.22*share,1.12),4.14-.29*share+.07*sin(.08*f),0,17)
    elif cheers:camera((0,3.83,.6),4.23-.52*between(f,483,518)+.062*sin(.082*f),0,9)
    else:camera((0,3.65,1),4.39+.14*sin(.085*f),0,14)
    return render()

def avatar(pic,name,x,y,r):
    thumb=headshots[name].resize((2*r,2*r),Image.Resampling.LANCZOS)
    mask=Image.new('L',thumb.size)
    ImageDraw.Draw(mask).ellipse((0,0,2*r-1,2*r-1),fill=255)
    pic.paste(thumb,(x-r,y-r),mask)

def chip(d,x,y,w,h,color,label,size,ink='white'):
    d.rounded_rectangle((x,y,x+w,y+h),h//2,color)
    d.text((x+w/2,y+h/2-2),label,anchor='mm',font=font(size),fill=ink)

def live(f):
    """540 by 1040 live player with separate sender, host and viewer states."""
    src=Image.fromarray(meal_feed(f))
    pic=Image.new('RGB',(540,1040),'#101622')
    d=ImageDraw.Draw(pic)
    def txt(x,y,s,size,ink='white',bold=True,where='lm'):
        d.text((x,y),s,anchor=where,font=font(size,bold),fill=ink)
    txt(30,27,'12:15',19)
    txt(508,27,'5G    86%',18,where='rm')
    pic.paste(src.crop((0,427,1080,1479)).resize((540,526)),(0,54))
    chip(d,18,69,108,45,'#ea2046','LIVE',25)
    count='1' if f<644 else '148' if f<697 else '12.8K' if f<750 else '281K'
    chip(d,134,69,160,45,'#1b2435',count+' watching',17)
    avatar(pic,'Jax',56,640,38)
    txt(110,624,'Jax',30)
    txt(110,660,'Lunch together' if f>=418 else 'Lunch alone',19,'#c0cddd',False)
    host=325<=f<418
    ok=621<=f<644 or 682<=f<697 or f>=734
    if f>=750:
        chip(d,312,609,209,62,'#273750','Live stats',24)
    elif host:
        chip(d,318,611,194,58,'#303847','End stream',22)
    else:
        chip(d,312,609,209,62,'#185d56' if ok else '#f12848','Subscribed' if ok else 'Subscribe',24)
    d.line((0,694,540,694),'#343f50',2)
    txt(25,732,'Live chat' if f<750 else 'Channel',28)
    txt(491,732,'×',37)
    if f<LOAD:
        if f>=331:
            y=811+int(68*(1-between(f,331,339)))
            name,comment=('Ben','I eat alone too.') if f<644 else ('Ben','Back for lunch!') if f<697 else ('Theo','Can we join you?')
            d.rounded_rectangle((14,y-42,526,y+97),19,'#202c40')
            avatar(pic,name,77,y+18,43)
            txt(144,y-7,name,25,'#6addff')
            txt(144,y+46,comment,37 if len(comment)<16 else 34)
        elif 293<=f<300:
            avatar(pic,'Ben',72,849,39)
            txt(135,818,'Ben',24,'#79ddeb')
            txt(135,865,'I eat alone too.',37)
        else:txt(28,833,'Welcome to live chat!',26,'#a9b8ce',False)
        line='Chat...' if f<266 or f>=293 else 'I eat alone too.'[:max(1,int((f-264)*.85))]
        if 720<=f<750:
            avatar(pic,'Jax',52,976,27)
            txt(95,976,'Everyone’s welcome!',30,'#80ffe1')
            return pic
        d.rounded_rectangle((18,948,458,1020),34,'#263246')
        txt(42,982,line,26,'#eff5ff',False)
        d.polygon(((476,957),(526,982),(476,1008),(485,982)),'#57c7ff')
    else:
        n,pct=screens(f)
        if f<REVEAL:
            avatar(pic,'Ben',62,864,35)
            avatar(pic,'Theo',116,864,35)
            avatar(pic,'Jax',170,864,35)
            txt(239,864,'Lunch club',31,'#80ffe1')
            for rad in range(172,132,-4):
                glow=int((172-rad)*3.8)
                d.ellipse((270-rad,390-rad,270+rad,390+rad),outline=(glow//3,glow,85+glow),width=5)
            d.ellipse((132,252,408,528),fill='#142442',outline='#78e6ff',width=6)
            d.arc((147,267,393,513),-90,-90+pct*3.6,fill='#ff385b',width=13)
            txt(270,391,f'{pct}%',69,where='mm')
        else:
            d.rounded_rectangle((12,696,528,984),36,'#1d354e',outline='#55def0',width=4)
            txt(270,789,format(n,','),76,where='mm')
            txt(270,896,'Subscribers',44,'#92f4ff',where='mm')
    return pic

def player(f,u):
    pic=live(f)
    # Move in from a real handset to the live view. Keep the host and sender distinct.
    scale=1.03+.08*u if f<300 else 1.02+.075*u
    if f>=LOAD:scale=1.04+.04*between(f,750,882)+.003*sin(f*.09)
    if 325<=f<384:scale=1.02+.11*u
    w=int(880*scale)
    h=round(w*1040/540)
    dx=(1080-w)//2
    dy=(1920-h)//2-int(90*u if 325<=f<384 else 0)
    bg=Image.new('RGB',(1080,1920),'#985337' if f<300 or 556<=f<644 else '#dca675')
    d=ImageDraw.Draw(bg)
    for i in range(18):
        d.line((0,158*i,1080,158*i-180),'#86442d' if f<300 or 556<=f<644 else '#c18b56',6)
    d.rounded_rectangle((dx-29,dy-33,1080-dx+29,dy+h+33),68,'#171727',outline='#484756',width=11)
    bg.paste(pic.resize((w,h)),(dx,dy))
    return np.array(bg)

def contact_phone(f,u):
    key='screen07v2'
    pic=live(f)
    if key in texs:texs.pop(key).release()
    texture(key,pic)
    kitchen()
    m=T(0,2.59,0)
    tray(T(0,2.52,1.52),drink=False)
    p=stand(.14,3.07)
    phone(p,mode='off')
    flat(p@T(0,0,.045),.918,1.768,key)
    if f<600:
        t=between(f,556,572)-between(f,574,594)
        a=limb(m,1,117,12+6*t,.32+1.18*t)
        center=palm(a)+np.array([-.59,.19,.11])
        can(T(*center)@Z(6)@T(0,-.45,0))
        actor('k',m,'happy',nod=6,arm_pose={1:a},arms=(74,0))
        camera((.24,3.86,3.07),2.04-.47*u,200,7,0,.93)
    else:
        t=between(f,605,621)-between(f,622,632)
        a=limb(m,0,95,47*t,.12+1.45*t)
        actor('k',m,'smile',nod=8,arm_pose={0:a},arms=(0,75))
        camera((.14,3.6,3.07),1.48-.23*u,172,8,0,.83)

def ben(f,u):
    kitchen()
    m=T(0,2.59,0)
    tray(T(0,2.52,1.78)@Y(180),drink=f<524)
    phone(stand(.14,3.07),mode='off')
    if f<266:
        actor('k',m,'sad' if u<.6 else 'wow',turn=9,nod=13+3*sin(.21*f),arms=(79,78))
        camera((0,3.59,.98),5.73-.91*u,-28,14,0,.76)
    else:
        t=between(f,524,544)
        a=limb(m,1,90+27*t,14-2*t,.32*t)
        can(T(*(palm(a)+np.array([-.59*t,-.53+.27*t,.62-.51*t])))@Z(6*t))
        actor('k',m,'wow' if f<533 else 'laugh',turn=6,nod=8-13*t+4*sin(.32*f),arms=(74+54*t,0),arm_pose={1:a})
        camera((0,3.86,.75),4.76-.44*u,-13,12,0,.7)

# The centre pair stay fixed. Each new desk joins on the short edge.
def gap(f,i):
    start=946 if abs(i)==1 else 997
    return (3.65 if abs(i)==1 else 4.89)*(1-between(f,start,start+37+(6 if i<0 else 0))) if i else 0.

def table_z(f,i):
    return 5.5+i*2.79+np.sign(i)*gap(f,i)

def hall():
    # Long hall with a continuous floor, side windows and a single lunch sign.
    for i in range(15):
        box(T(0,-.095,-18+i*3.6),38,.19,3.61,'e8c7a4','wood',2,False)
    box(T(0,5,-10),35,12,.32,'fff2d8')
    box(T(0,1.57,-9.7),34,3.23,.24,'43b0ac')
    from library.street import sign
    flat(T(0,5.86,-9.72),11,2.36,sign('LUNCH TOGETHER','156477','fff1c7'))
    for s in (-1,1):
        for i in range(7):
            box(T(s*12.4,4.41,-7.8+i*4.55),.28,9.25,4.56,'fff3d9')
            box(T(s*12.21,5.41,-7.8+i*4.55),.12,4.72,3.73,'a6e3ff','',1,False)
            box(T(s*12.1,5.41,-7.8+i*4.55),.12,4.72,.17,'fffff9')

def patch(m,h):
    box(m@T(0,.08,.512),.85,.68,.03,'fffae9')
    box(m@T(0,.08,.54)@Z(45),.36,.36,.05,'de4257')

for i,col in enumerate(['e26247','8255c3','159584','ee5683','597ca8','f8b332','27aecc','db5241']):
    guest_cast['p'+str(i)]=(col,'393955',['remy','rosa','mom','dad'][i%4],patch)

def sidechair(x,z,side):
    m=T(x,0,z)@Y(-side*90)
    box(m@T(0,1.35,0),2.26,.21,1.64,'2778ca')
    box(m@T(0,2.37,-.72),2.26,1.92,.2,'1861b1')
    for xx in (-1,1):
        for zz in (-.57,.57):box(m@T(xx,.68,zz),.127,1.34,.15,'334863')

def welcome(f,u):
    room07()
    for s in (-1,1):
        desk(s*2.42,2)
        chair(s*2.14,0)
    k=between(f,893,923)
    down=between(f,915,928)
    actor('j',T(-2.14,2.59,0),'happy',turn=42,nod=6*sin(.16*f),arms=(78,48+40*k),out=(0,55*k))
    tray(T(-2.14,2.52,1.78))
    carry('n',T(5.29-3.15*k,3-.41*down,0)@Y(-24+24*k),'smile' if k<.36 else 'happy',
          9-8*k,leg=19*sin(.39*f)*(1-k),turn=-26,lower=down)
    phone(stand(0,3.23),mode='off')
    camera((1.15-.98*k,3.38,.58),10.35-1.8*u,3,13,0,.78)

def banquet(f,u):
    hall()
    for i in range(-2,3):
        if abs(i)==2 and f<996:continue
        z=table_z(f,i)
        for s in (-1,1):
            x=s*2.415
            desk(x,z)
            # A runner and a coordinated line of individual place settings.
            box(T(s*.62,2.54,z),1.26,.035,2.79,'f46c53' if i%2 else 'ffbd45')
            tray(T(s*3.59,2.56,z)@Y(-s*90)@S(.76),day=abs(i)%2,drink=f<1050)
            prop('orange',T(s*1.77,2.52,z+.53)@S(2.53))
            if i==0:
                who='j' if s<0 else 'n'
            else:
                who='p'+str(2*[-2,-1,1,2].index(i)+int(s>0))
            down=between(f,1043,1055)
            if not i or down>0 or (abs(i)==1 and f>=996):
                sidechair(s*5.38,z,s)
                m=T(s*5.38,2.59,z)@Y(-s*75)@S(.8)
                if f<1050:
                    actor(who,m,'happy',turn=s*13,nod=6*sin(f*.2),arms=(84,89+16*sin(.18*f)))
                else:
                    toast(who,m,f,1055+abs(i)*4,side=int(s>0))
            else:
                # Pupil walks behind the moving edge with their two hands against it.
                back=1 if i>0 else -1
                stride=sin(.31*f)*20*sin(pi*between(f,946 if abs(i)==1 else 997,991 if abs(i)==1 else 1042))
                m=T(x,2.49,z+back*2.71)@Y(180 if back==1 else 0)@S(.83)
                actor(who,m,'smile' if gap(f,i)>.09 else 'happy',sit=False,leg=stride,nod=10+4*sin(f*.18),arms=(70,70))
            if s==1:
                cyl(T(0,2.89,z),.59,.72,.59,'fff6e1')
                for j in (-1,0,1):
                    ball(T(.28*j,3.5+.22*(j==0),z),.48,.65,.54,['ff594f','ffbb2d','f36991'][j+1])
    if f<996:
        camera((-.46,2.53,8.68),12.98-1.17*u,16,44,0,.9)
    elif f<1050:
        camera((0,2.03,5.52),17.39-.66*u,1,67,0,.87)
    else:
        camera((-.45+.45*u,3.18,5.5),12.86+5.27*between(f,1056,1136)+.14*u,3,27+34*between(f,1053,1135),0,.88)

def frame(f):
    i=bisect_right(CUTS,f)-1
    u=(f-CUTS[i])/(CUTS[i+1]-CUTS[i]-1)
    if f<80:lunch_line(f,u)
    elif f<171:compare(f,u)
    elif 234<=f<266 or 524<=f<556:ben(f,u)
    elif 266<=f<300 or 325<=f<384 or 644<=f<885:return player(f,u)
    elif f<418:solo(f,u)
    elif f<524:return meal_feed(f)
    elif f<644:contact_phone(f,u)
    elif f<945:welcome(f,u)
    else:banquet(f,u)
    return render()
