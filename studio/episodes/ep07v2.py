"""Your Turn. The missing piece lives in a third recording."""
from library.shorts import *
from episodes.ep07v2_clock import *
from math import degrees,atan2,acos,asin

DESK=2.38
W,H,D,STEP=.235,1.14,.62,.79
GAP=degrees(asin((STEP-W)/H))
LEAN=degrees(acos(W/STEP))
RED,BLUE,GOLD,PURPLE,MINT='ed3456','1186ed','ffd134','8639e0','13ca95'
INK='192544'
# Different owners, same recording height.
ROOMS=[('ffab70','ffe8bb','86bfce','29426d'),('7bc7ba','dcf8e6','235985','0d405e'),
       ('c0adff','e3c4ff','774594','3f356b'),('eb7a92','ffd0b6','b24767','602548')]

def desk_piece(a,b,owner,depth=1.13,x0=0,behind=False):
    edge,top,wall,trim=ROOMS[owner]
    x=(a+b)*.5
    length=b-a
    box(T(x,-.12,0),length,.22,42,trim)
    box(T(x,5.7,-9),length,15,.22,wall)
    box(T(x,1.45,-8.76),length,3,.26,trim)
    box(T(x,3,-8.58),length,.14,.35,edge)
    for i in range(round(a/2),round(b/2)+1):
        if a<i*2<b:box(T(i*2,1.45,-8.59),.085,2.76,.18,wall)
    shift=-5.95 if behind else 0
    z=(3.06-depth)*.5+shift
    box(T(x,DESK-.19,z),length,.36,3.06+depth,edge)
    box(T(x,DESK-.029,z),length,.058,3.06+depth,top)
    box(T(x,DESK-.305,3.07+shift),length,.087,.06,trim)
    for t in (-1,1):
        box(T(x+t*length*.38,1.02,1.39+shift),.34,2.04,1.3,trim)
    for dx in (-4.9,4.9):
        c=x0+dx
        if not a+1.52<c<b-1.52:continue
        box(T(c,4.25,-8.2),3.05,.164,1.75,top)
        for j,h in enumerate([1.05,1.21,1.0,.86]):
            col=[RED,INK,MINT,GOLD][(j+owner)%4]
            m=T(c-.94+.29*j,4.33+.5*h,-7.96)
            box(m,.264,h,.72,col)
            box(m@T(0,.29,.37),.267,.07,.018,top)
        cyl(T(c+.9,4.65,-7.83),.68,.64,.68,edge)
        for i in [-1,0,1]:ball(T(c+.9+i*.26,5.24,-7.83)@Z(-i*33),.38,.94,.4,'35ae79')
    if b-a>5:
        m=T(max(a+1.9,min(b-1.9,x0)),6.52,-8.64)
        box(m,3.19,1.9,.11,trim)
        box(m@T(0,0,.065),2.98,1.72,.033,'fff6da')
        for j in range(3):
            box(m@T(-.85+j*.77,.0,.12)@Z(-j*23),.42,1.1,.08,[RED,GOLD,BLUE][j])
    for d in range(int(a)+1,int(b)):
        box(T(d,DESK+.006,2.72+shift),.043,.012,.26 if d%5==0 else .48,edge)

def maker_desk(owner=0):
    desk_piece(-17,17,owner)

@lru_cache(None)
def dots(index,black):
    name='domino7_'+str(index)+'_'+str(black)
    back=Image.new('RGB',(224,414),'#fff5cf' if black else '#182140')
    draw=ImageDraw.Draw(back)
    color='#1e263b' if black else '#fff8e7'
    draw.line((18,207,206,207),color,width=6)
    for k,count in enumerate((1+index%5,1+(index+3)%5)):
        p=[] if not count%2 else [(112,103)]
        if count>=2:p+=[(62,53),(162,153)]
        if count>=4:p+=[(162,53),(62,153)]
        for x,y in p:
            y+=207*k
            draw.ellipse((x-20,y-20,x+20,y+20),fill=color)
    texture(name,back)
    return name

def domino(m,color,index=0):
    box(m,W,H,D,color)
    ink=INK if color==GOLD else 'fff8de'
    box(m@T(0,0,D*.5),W*.85,.03,.012,ink)
    for s in (-1,1):
        cyl(m@T(0,s*.272,D*.5+.005)@X(90),.097,.015,.097,ink)
        flat(m@T(s*(W/2+.002),0,0)@Y(s*90),D*.8,H*.907,dots(index%5,color==GOLD))

def angle(age,step=5,last=False):
    # The top edge travels the clear distance to the next tile in one interval.
    if age<=0:return 0
    t=age/step
    if t<1:return GAP*t**1.4
    if last:
        return GAP+(90-GAP)*min(1,(t-1)/1.19)**1.05
    return GAP+(LEAN-GAP)*(1-max(0,1-(t-1)/2.75)**2.35)

def pivot(x,z,direction,a):
    return T(x,DESK,z)@Y(direction)@T(W/2,0,0)@Z(-a)@T(-W/2,H/2,0)

def row(f,left=33,right=10000,mid=None,low=-9,high=9):
    for i in range(low,high+1):
        if not i and mid is None:continue
        start=left+5*i if i<0 else right+5*(i-1) if i else mid
        a=angle(f-start,last=(i==-1 and mid is None) or i==high)
        domino(pivot(i*STEP,0,0,a),RED if i<0 else BLUE if i else GOLD,i)

def steal(f):
    down=phase(f,4,19)
    lift=phase(f,20,35)
    away=phase(f,79,121)
    m=T(1.5+5.9*away,3.04+.112*away*abs(sin(.37*f)),-1.62-2.1*away)@Y(104*away)
    hand=arm(m,-1,111-22*down+46*lift-56*away,12*lift)
    grab=arm(T(1.5,3.04,-1.62),-1,89)
    tile=hand@np.linalg.inv(grab)@pivot(0,0,0,0) if f>=20 else pivot(0,0,0,0)
    return m,hand,tile@Y(40*lift)@Z(-11*lift)

def opening(f):
    maker_desk()
    row(f)
    m,h,tile=steal(f)
    actor('b',m,'cool' if f<55 else 'smile',sit=False,nod=15-11*phase(f,22,42),turn=-16,arm_pose={0:h},leg=28*phase(f,77,91)*sin(.37*f))
    domino(tile,GOLD)
    if f>=79:
        v=phase(f,82,114)
        actor('a',T(-4.81-4.5*v,3.06+.12*abs(sin(f*.29)),-3.6-1.5*v)@Y(24-v*131),
              'cool',sit=False,leg=35*sin(f*.29),arms=(10,59-48*v))
    u=phase(f,89,120)
    actor('j',T(-2.66+2.66*u,3.06+.06*sin(f*.31)*u,-1.72)@Y(19*(1-u)),'smile' if f<17 else 'wow' if f<51 else 'sad',
          sit=False,turn=19+14*phase(f,41,64),nod=16+4*sin(f*.17),leg=23*sin(f*.31)*u)
    if f<48:
        u=phase(f,0,41)
        camera((-1.4+1.38*u,3.44-.34*u,0),5.6-2.36*u,-23+10*u,19-7*u,0,.56)
    elif f<79:
        u=phase(f,48,79)
        camera((.53+.51*u,4.11+.34*u,-.68),3.64-.81*u,4-10*u,6,0,.55)
    else:
        u=phase(f,87,124)
        camera((-.91+.81*u,3.82-.4*u,-.72),9.68-5.48*u,-7+9*u,12-6*u,0,.69)

def jax_at_gap(f):
    maker_desk()
    row(100)
    u=phase(f,124,166)
    actor('j',T(0,3.07-.17*u+.025*sin(f*.2),-1.69)@X(u*10),'sad' if f<156 else 'shut',sit=False,
          nod=13+6*sin(.16*f),turn=24-23*u,arms=(23,21))
    camera((.25*(1-u),3.03+1.39*u,-.21-1.23*u),3.51-1.08*u,-22+30*u,13-8*u,0,.61)

def hold(f,smile=False):
    maker_desk()
    row(354,right=282 if smile else 10000)
    u=phase(f,235,264) if not smile else phase(f,985,1012)
    m=T(0,3.05+.052*sin(f*.18),-1.73)
    hand=arm(m,-1,92+12*(1-u)+3*sin(f*.134),47)
    p=T(*point(hand,-.44,-.97,.33))@T(.14,.11,.17)@Y(174+6*u)@X(-7)
    viewer_phone(p,1.03,screen_frame(Image.new('RGB',(54,103),'#eeac74'),'reflect7'))
    face=('wow' if f<990 else 'smile' if f<1004 else 'happy') if smile else ('sad' if f<241 else 'wow' if f<261 else 'smile')
    actor('j',m,face,arm_pose={0:hand},sit=False,turn=-13+26*u*(not smile),nod=17-15*u+2*sin(.24*f))
    camera((-.39+.36*u,4.18+.39*u,-1.13),3.52-.94*u,18+5*u,6,0,.58)

def filmed(f):
    maker_desk()
    row(f,right=282)
    u=phase(f,271,284)
    back=phase(f,284,303)
    m=T(-.92,3.05+.026*sin(f*.2),-1.72)
    h=arm(m,1,111-33*u+28*back,11-5*u)
    actor('j',m,'smile',sit=False,nod=18,turn=18,arm_pose={1:h})
    # The first blue tile is already inside the left edge of this crop.
    t=phase(f,280,335)
    camera((1.42+4.81*t,3.19,0),3.71+.59*t,-11-10*t,12+18*t,0,.61)

def timeline_icon(d,x,y,color,side=0,scale=1):
    def p(dx,dy):return (round(x+scale*dx),round(y+scale*dy))
    d.rounded_rectangle([p(-58,-100),p(58,100)],int(14*scale),fill=color)
    ink='white' if color!='#ffd134' else '#251838'
    d.line([p(-48,0),p(48,0)],fill=ink,width=max(2,int(4*scale)))
    for a,b in ((0,-49),(-23,27),(23,74)):
        d.ellipse([p(a-12,b-12),p(a+12,b+12)],ink)

def arrow(d,x,y,c):
    d.polygon([(x-45,y-8),(x+9,y-8),(x+9,y-30),(x+48,y),(x+9,y+30),(x+9,y+8),(x-45,y+8)],c)

def page7(f):
    if f<232:
        # Inside a tight recording the last red block extends through the edge.
        pos=phase(f,171,195)
        tick=phase(f,199,230)
        k=46-34*pos+34*tick
        maker_desk()
        row(k,high=-1)
        camera((-2.06+.09*tick,2.98,0),3.53,-4,10,0,.49)
        im=Image.fromarray(render()).resize((518,918),Image.Resampling.LANCZOS)
        page=Image.new('RGB',(540,1030),'#191b2c')
        page.paste(im,(11,15))
        d=ImageDraw.Draw(page)
        d.rounded_rectangle((24,43,247,112),20,fill='#df173d')
        d.text((135,77),'REPLAY',font=font(40),anchor='mm',fill='white')
        d.line((45,978,495,978),fill='#68819b',width=10)
        x=int(45+450*k/48)
        d.line((45,978,x,978),fill='#ff3856',width=12)
        d.ellipse((x-20,958,x+20,998),'white')
        return page
    page=Image.new('RGB',(540,1030),'#161834')
    d=ImageDraw.Draw(page)
    d.rounded_rectangle((38,35,126,95),17,'#fb2643')
    d.polygon([(73,47),(73,83),(101,65)],'white')
    d.text((143,68),'Jax',font=font(52),anchor='lm',fill='white')
    if f>=690:
        d.text((270,181),'REPLIES',font=font(70),anchor='mm',fill='#ffe082')
        for i,(name,col) in enumerate(zip(('Ben','Theo','Lily','Milo','Eli'),(MINT,PURPLE,RED,BLUE,'e6862e'))):
            x=int(501*(1-phase(f,690+7*i,700+7*i)))
            y=250+130*i
            d.rounded_rectangle((x+24,y,x+516,y+116),24,'#313762')
            timeline_icon(d,x+92,y+59,'#'+col,scale=.46)
            d.text((x+161,y+55),name,anchor='lm',font=font(46),fill='white')
            arrow(d,x+438,y+58,'#97ead8')
        d.text((270,956),str(42+29*(f-690))+' clips',font=font(48),anchor='mm',fill='white')
    else:
        sent=f>=421
        d.text((270,215),'YOUR TURN' if f>=389 else 'EDIT',font=font(75),anchor='mm',fill='#ffe082')
        for i in (0,1,2):
            y=330+round((1-phase(f,341+11*i,355+11*i))*275)
            x=103+i*167
            d.rounded_rectangle((x-77,y-23,x+77,y+340),21,'#2d3258',outline='#fff2ae' if i==1 else '#555885',width=6)
            if i==1:d.text((x,y+141),'?',font=font(145),anchor='mm',fill='white')
            else:timeline_icon(d,x,y+151,'#'+(RED if not i else BLUE))
        arrow(d,258+round(19*sin(f*.21)),750,'#ffce4d')
        d.rounded_rectangle((32,843,508,988),69,'#15a87f' if sent else '#f1264d')
        d.text((270,915),'POSTED' if sent else 'POST',font=font(67),anchor='mm',fill='white')
    return page

def editor(f):
    page=page7(f)
    maker_desk()
    m,left,tap=share_pose(802+f-421 if 388<f<450 else 780)
    actor('j',m,'sad' if f<232 else 'smile' if f<690 else 'wow',sit=False,
          nod=13+4*sin(.19*f),arm_pose={0:left,1:tap})
    p=share_phone()
    viewer_phone(p,1.13,screen_frame(page,'edit7'))
    if f<232:
        k=phase(f,174,231)
        camera(point(p,0,.08,0),1.68-.76*k,-9+9*k,2,0,.66)
    elif f<450:
        u=phase(f,338,405)
        v=phase(f,422,450)
        camera(point(p,0,.08-.16*u+.2*v,0),1.89-.48*u-.65*v,-8+8*u,3-3*u,0,.6)
    else:camera(point(p,0,.08,0),1.93-.69*phase(f,690,740),6,-3,0,.61)

def bend(i):
    # Sample a circularly bent chain in arclength units and preserve the exit heading.
    x,z=i*STEP,0
    if i<=12:return x,z
    x=12*STEP
    for j in range(12,min(i,32)):
        a=.45*sin(2*pi*(j+.5-12)/20)
        x+=STEP*cos(a)
        z+=STEP*sin(a)
    return x+STEP*max(i-32,0),z

def chain(f):
    t=(f-480)/5
    i=int(math.floor(t))
    u=t-i
    b=12*STEP
    c=bend(32)[0]
    for lo,hi,owner,center in [(-22,-STEP/2,0,-3.3),(-STEP/2,b-STEP/2,1,4.45),
                              (b-STEP/2,c-STEP/2,2,(b+c)/2),(c-STEP/2,c+23,0,c+3.2)]:
        if not (lo-9<bend(i)[0]<hi+9):continue
        desk_piece(lo,hi,owner,x0=center)
    for j in range(max(-11,i-10),min(i+11,47)):
        x,z=bend(j)
        nx,nz=bend(j+1)
        d=degrees(atan2(z-nz,nx-x))
        col=RED if j<0 else MINT if j<12 else PURPLE if j<32 else BLUE
        domino(pivot(x,z,d,angle(f-480-j*5,last=j==46)),col,j)
    for who,idx in [('j',-4),('k',5),('n',22),('j',36)]:
        if abs(idx-t)>13:continue
        x=bend(idx)[0]
        actor(who,T(x,3.02+.112*sin(f*.17),-1.98), 'wow' if t<idx else 'happy',sit=False,
              nod=16+5*sin(.21*f),turn=35*math.tanh((t-idx)*.4),arms=(19,19+100*phase(t,idx,idx+4)))
    x,z=(1-u)*np.array(bend(i))+u*np.array(bend(i+1))
    rise=phase(f,546,579)-phase(f,599,635)
    camera((x-.28,3.46-.84*rise,z),4.83+4.82*rise,0,10+54*rise,0,.54)

def returning(f):
    maker_desk(3)
    u=phase(f,870,899)
    down=phase(f,908,930)
    domino(pivot(0,0,31-22*down,0),GOLD)
    m=T(.08,3.02+.024*sin(f*.29),-1.36)
    hand=arm(m,-1,41+24*down,27*down)
    actor('b',m,'sad',nod=17+14*phase(f,891,906)-9*down,turn=-5,arm_pose={0:hand},sit=False)
    camera((0,3.012+1.37*u-1.12*down,-1.28*u+1.21*down),1.29+1.38*u-.27*down,-11+11*u,5,0,.52)

def push(f):
    touch=phase(f,930,946)
    release=phase(f,946,962)
    m=T(.08,3.04,-1.36)
    return m,arm(m,-1,65+2*touch+34*release,27+9*touch-20*release)

def splice(f):
    # Three panes. Only the narrow pink insert belongs to Ziggy.
    for lo,hi,owner in [(-15,-.395,0),(-.395,.395,3),(.395,15,0)]:desk_piece(lo,hi,owner)
    m,hand=push(f)
    actor('b',m,'sad' if f<954 else 'smile',nod=14+3*sin(.17*f),sit=False,arm_pose={0:hand})
    row(f,left=946,right=951,mid=946)
    camera((0,3.26+.037*sin(.12*f),0),3.6+1.83*phase(f,930,980),0,12+10*phase(f,956,982),0,.48)

def frame(f):
    if f<120:opening(f)
    elif f<171:jax_at_gap(f)
    elif f<232:editor(f)
    elif f<270:hold(f)
    elif f<338:filmed(f)
    elif f<450:editor(f)
    elif f<690:chain(f)
    elif f<738:editor(f)
    elif f<870:
        desk_piece(-17,17,0,behind=True)
        camera(*stats(f,LOAD,REVEAL,screens(f)))
    elif f<930:returning(f)
    elif f<982:splice(f)
    else:hold(f,True)
    return render()
