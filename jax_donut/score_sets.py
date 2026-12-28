"""Geometry-only neighborhood, shops, home and evening school."""
from diem_assets import *
from props_cc import place
from landmarks import home as interior

def flowers(x,y,z,h):
    place('ceramic_vase_01',T(x,y,z),h)
    for a,c in [(-29,'ec603c'),(-9,'fff2b6'),(17,'ffbf39'),(35,'f66974')]:
        m=T(x,y+h*.86,z)@Z(a)
        cyl(m@T(0,.38,0),.032,.84,.032,'527446')
        for j in range(5):ball(m@T(0,.84,0)@Z(72*j)@T(0,.115,0),.16,.23,.13,c)
        ball(m@T(0,.84,.08),.16,.16,.13,'ef9826')


@lru_cache(None)
def font(n,b=True):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)

def block(x,y,z,w,h,d,c,cast=True):
    box(T(x,y,z),w,h,d,c,'',0,cast)
TYPE_SCALE=1.5
def original_size(w,h,text):
    n=min(158,round(round(900*h/w)*.69))
    while font(n).getlength(text)>835:n-=2
    return n
def label(m,w,h,text,bg='fff3cd',fg='94342d',size=None):
    key=f'{text}_{bg}{fg}_{w}_{h}_{size}'
    if key not in texs:
        a=Image.new('RGB',(900,round(900*h/w)),'#'+bg)
        p=ImageDraw.Draw(a)
        n=size or original_size(w,h,text)
        lines=text.split('|')
        for j,line in enumerate(lines):
            left,top,right,bottom=p.textbbox((0,0),line,font=font(n))
            assert right-left<=899,(line,n)
            y=a.height*(j+.5)/len(lines)
            p.text((450-(left+right)/2,y-(top+bottom)/2),line,font=font(n),fill='#'+fg)
        texture(key,a)
    flat(m,w,h,key)

def sign(m,w,h,text,bg='ae2639',fg='fff7ce'):
    lines={'TẠP HÓA CÔ SÁU':'TẠP HÓA|CÔ SÁU','NHÀ HÀNG CƠM NGON':'NHÀ HÀNG|CƠM NGON',
           'HỚT TÓC BÌNH DÂN':'HỚT TÓC|BÌNH DÂN','TRUNG TÂM BỔ TÚC':'TRUNG TÂM|BỔ TÚC',
           'TRƯỜNG TRUNG HỌC':'TRƯỜNG|TRUNG HỌC'}
    caption=lines.get(text,text.replace('  •  ','|'))
    n=original_size(w,h,text)
    if text not in ('15','BẰNG KHEN'):
        n=round(n*TYPE_SCALE)
        h=max(h,len(caption.split('|'))*n*w/900*1.14)
    box(m,w+.15,h+.15,.14,'ffc66d')
    label(m@T(0,0,.08),w,h,caption,bg,fg,n)

def sky(night=False):
    name='night' if night else 'day'
    if name not in texs:
        a=Image.new('RGB',(512,512));p=ImageDraw.Draw(a)
        for j,c in enumerate(np.linspace((8,15,55) if night else (3,115,249),(68,94,164) if night else (192,241,255),512)):
            p.line((0,j,512,j),tuple(map(int,c)))
        if night:
            for i in range(105):p.point(((i*137)%512,(i*i*13)%512),'white')
        texture(name,a)
    flat(T(0,31,-62),200,113,name)
    for s in (-1,1):flat(T(59*s,31,0)@Y(-90*s),130,113,name)

import benmay as bm
def tree(x,z,s=1):
    bm.tree(x,z)
def house(m,j):
    bm.house(m,j)
def ground(c):
    block(0,-.143,-2,110,.3,120,c,False)
    for i in range(-7,8):
        block(i*3,.007,0,.035,.015,40,'ae9c94',False)
        block(0,.007,i*3,44,.015,.035,'ae9c94',False)

def lane():
    queue.extend(bm.scene)

def tea(m):
    cyl(m,.73,1.15,.73,'efb972')
    cyl(m@T(0,.6,0),.84,.12,.84,'f2f4e8')
    cyl(m@T(.09,.95,0)@Z(-12),.095,.76,.095,'3b355a')
    for i in range(11):ball(m@Y(i*137)@T(0,-.46+.095*(i%3),.341),.129,.129,.129,'482231')
    cyl(m@T(0,.09,.37)@X(90),.365,.03,.365,'b33155')
def soap(m):
    for i in range(7):ball(m@T(sin(i*6.8)*.73,.1+sin(i)*.1,cos(i*6.8)*.53),.41,.32,.41,'d6f7ff')

def outlet(style):
    queue.extend(bm.scene[:4])
    ground('e4926b')
    for i in (-2,-1,0,1,2):house(T(12*i,0,-8.6),i+1)
    for x in (-7.6,7.6):
        bm.plant(T(x,0,-1.5),2.4)
    for x in (-5.47,5.47):
        cyl(T(x,5.04,-3.09),.76,1.22,.76,'ee4e22')
        cyl(T(x,4.34,-3.09),.09,.42,.09,'ffb72a')
    box(T(0,3.5,-5.72),12.42,7,.6,'ffe7bd','wall',-7)
    for x in (-4.96,4.96):
        box(T(x,6.57,-5.12),1.75,.19,.58,'e5b375','oak',2)
    if style!='tea':
        box(T(0,3.18,-4.87),2.4,.2,1.1,'f2b874','oak',2)
        place('vintage_electric_kettle' if style=='pho' else 'wicker_basket_01',T(0,3.29,-4.78),width=1.67)
    if style=='tea':
        box(T(-4.27,4.27,-4.79),2.56,.18,1.24,'dea46a','oak',2)
        place('vintage_electric_kettle',T(-4.3,4.37,-4.79),1.35)
    else:
        box(T(0,5.48,-4.67),10.99,.19,1.4,'e3aa75','oak',2)
        for j in range(7):
            place('wicker_basket_01' if style!='pho' else 'pot_enamel_01',T(-4.56+j*1.52,5.58,-4.67)@Y(j*23),width=1.36)
        for x in (-5.43,-1.28,1.28,5.43):
            box(T(x,2.79,-4.77),.16,5.57,1.21,'895539','oak',2)
    for s in (-1,1):
        block(5.89*s,3.5,-5.2,.5,7,.5,'fff8e1')
        tree(s*9,-2)
    title,color={'tea':('TRÀ SỮA  •  FULL TOPPING','ac1950'),'pho':('PHỞ BÒ  •  CÔ BA','c72a21'),'veg':('TẠP HÓA CÔ SÁU','1367b1'),'bread':('BÁNH MÌ  •  CHÚ TƯ','cf4d27')}[style]
    sign(T(0,7.59,-3.72),11.5,1.34,title,color)
    for i in range(-6,7):
        box(T(i*.94,9.68,-3.29)@X(12),.94,.27,2.79,color if i%2 else 'fff4d5')
    if style=='tea':
        for i,s in enumerate(['TRÀ SỮA     3 ĐIỂM','FULL TOPPING     4 ĐIỂM','TRÀ ĐÀO     2 ĐIỂM']):
            label(T(1.32,5.46-i*1.04,-5.36),8.7,1.3,s,'174c3e','ffefc8')
        for j in range(5):tea(T(-4+j*.81,2.96,-4.72))
        block(-2.5,2.32,-4.68,4.7,.17,.95,'613631')
    else:
        for s in (-1,1):
            for j in range(3):
                b=T(3.37*s,1.68+1.25*j,-4.64)
                box(b,4.1,.21,1.54,'b46937','wood',2)
                for l in range(5):
                    m=b@T(.77*(l-2),.12,.16*sin(l*14+j))@Y(l*47+j*29)
                    if style=='veg':kit('orange' if (j+l//3)%3!=1 else 'pepper',m@S(3.83))
                    elif style=='pho':kit('bowl',m@S(1.4))
                    else:ball(m@T(0,.35,0)@Z(26),.6,1.08,.66,'fcba43')
        if style=='pho':kit('pot',T(-1.3,0,-3.6)@S(4.5))

def home(style):
    room(True,fan=style not in ('hair','class'))
    for side in (-1,1):
        block(9.6*side,4.82,-5.11,.34,9.64,.48,'8a5135')
        block(side*10.53,2.01,0,.38,.18,22,'f1ce93')
        bm.plant(T(side*8.8,0,-3.6),1.64)
    block(0,9.01,-5.18,22,.32,.52,'aa6438')
    if style=='dine':
        bm.printboard(T(-7.45,6.95,-4.87),3.3,1.24,['BẾN MÂY'],'186863','ffefbb')
    schoolday=style=='class'
    if schoolday:
        block(0,2,-5.19,21,4,.28,'71caaa',False)
        block(0,4.48,-5,12.9,4.65,.26,'9f623e')
        block(0,4.5,-4.83,12.52,4.3,.17,'1a6654')
        label(T(0,5.77,-4.73),12,1.5,'LỚP BỔ TÚC BAN ĐÊM','1a6654','faf5cc')
        place('wall_clock',T(-7.85,5.57,-5.28),1.88)
        label(T(-2.94,4.3,-4.71),5.43,.85,'a² + b² = c²','1a6654','fff8d4')
        label(T(3,4.3,-4.71),5.4,.85,'3² + 4² = 5²','1a6654','ffeba3')
        for x in (-4.8,3.9):
            block(x,2.36,-4.44,2.31,.12,.68,'cd9753')
            block(x,2.51,-4.36,.74,.19,.33,'f3ba44')
        sign(T(0,7.9,-5.07),13.5,1,'TIÊN HỌC LỄ  •  HẬU HỌC VĂN')
        for s in (-1,1):
            desk(s*6,1.57);chair(s*6,-.52)
            desk(s*6,-2.51)
        return
    if style=='rest':
        for s in (-1,1):
            for j in range(9):cyl(T(s*(5+j*.56),4.8,-4.94),.79,9.6,.83,'b22136' if j%2 else 'db3541')
            cyl(T(s*4,5,-4.74),.16,1.7,.2,'f4b435')
            ball(T(s*4,5.86,-4.74),.63,.91,.68,'fff1a7')
        for x in range(-9,10):
            box(T(x*.42,2.49,-5.09),.36,4.91,.18,'cd8650','oak',2)
        block(0,4.97,-5.02,8,.15,.35,'592e29')
        sign(T(0,6.5,-5),6.6,1.32,'NHÀ HÀNG CƠM NGON','1b5148','ffde68')
        return
    if style=='hair':
        block(0,4.7,-5,22,9.4,.36,'ffadc1',False)
        for s in (-1,1):
            block(s*3.8,4.19,-4.66,6.8,5,.28,'352443')
            block(s*3.8,4.19,-4.48,6.5,4.7,.16,'76c8ed')
            for j in range(8):cyl(T(8*s,2+j*.47,-4.48),.8,.47,.8,['f34947','fef8ee','397ce2','fef8ee'][j%4])
        place('wall_clock',T(-7.85,5.57,-5.28),1.88)
        label(T(-2.94,4.3,-4.71),5.43,.85,'a² + b² = c²','1a6654','fff8d4')
        label(T(3,4.3,-4.71),5.4,.85,'3² + 4² = 5²','1a6654','ffeba3')
        for x in (-4.8,3.9):
            block(x,2.36,-4.44,2.31,.12,.68,'cd9753')
            block(x,2.51,-4.36,.74,.19,.33,'f3ba44')
            block(s*3.8,1.79,-4.12,7,.22,1.27,'e2aa76')
            for j,col in enumerate(('197ca3','e2424c','ffba50')):
                x=s*(5.11+j*.54)
                cyl(T(x,2.31,-4.03),.4,.83,.4,col)
                cyl(T(x,2.83,-4.03),.19,.23,.19,'fff1da')
            q=T(5.62*s,0,-1.64)@Y(165*s)
            cyl(q@T(0,.16,0),2.02,.31,2.02,'454454')
            cyl(q@T(0,.93,0),.48,1.35,.48,'9ca3b2')
            box(q@T(0,1.68,0),2.39,.47,2.09,'862b38','linen',-8)
            box(q@T(0,2.68,-.93)@X(-9),2.39,1.96,.43,'b24449','linen',-8)
            for a in (-1,1):
                box(q@T(1.16*a,2.16,0),.21,.83,1.91,'392c34')
            for y in (2.5,3.7,4.9,6.1):
                ball(T(7*s,y,-4.28),.35,.35,.35,'fff6bd')
        sign(T(0,7.97,-4.23),8.4,1,'HỚT TÓC BÌNH DÂN','214183')
        return
    if style=='dine':
        ground('f3dcb7')
        for j in range(2):
            kit('bookcaseOpen',T(2.19+j*3.28,.05,-3.36)@S(8))
            place('pot_enamel_01' if j else 'wicker_basket_01',T(3.78+j*3.28,2.21,-3.47),width=1.85)
            for k in range(3):
                kit('bowl',T(2.75+j*3.28+k,4.56,-3.53)@S(1.62))
        box(T(-4.67,2.1,-4.23),7.5,4.2,1.88,'cf936b','oak',2)
        box(T(-4.67,4.26,-4.23),7.7,.16,2,'fff1cd')
        flowers(-6.62,4.35,-4.01,1.13)
        place('vintage_electric_kettle',T(-3.15,4.35,-4.01),1.28)
        place('wall_clock',T(-4.6,5.64,-5.27),1.93)
        sign(T(-1.55,5.67,-5.15),1.8,2.2,'15','fff6e2','c43121')
        block(-1.55,6.67,-5,1.82,.53,.09,'d93c33')
        return
    if style=='study':
        for i in (-1,0,1):
            kit('bookcaseOpen',T(i*4-1.58,0,-3.1)@S(7.8))
            for j in range(3):kit('books',T(i*4-1.3,2.15+j*1.64,-3.43)@S(7))
        kit('desk',T(-2.66,0,2.87)@S(7.36,6.65,6))
        kit('books',T(-2.55,2.55,2.41)@S(6))
        interior.prop('study_lamp','desk_lamp_arm_01',height=2.61)
        kit('chairDesk',T(-1.11,0,.84)@S(7))
        return
    for s in (-1,1):
        kit('pottedPlant',T(s*6.2,0,-3.08)@S(10))
        sign(T(s*2.74,5.84,-5.16),3.08,2.05,'BẰNG KHEN','fff6de','c22a22')
    place('wall_clock',T(0,5.21,-5.31),1.91)
    from landmarks import living_lamp
    living_lamp()
    interior.prop('sofa','sofa_02',width=9)
    for side in (-1,1):
        box(T(side*2.94,2.34,-2.42)@Z(side*-12)@X(-13),1.35,1.42,.53,'ffad51' if side==1 else 'fbecd2','linen',-8)
    rug(T(0,.02,2)@S(.76,1,.64))

def campus(day):
    sky(not day);ground('cec8bc' if day else '767fa7')
    bm.printboard(T(0,4.84,-7.12),6.3,1.15,['BẾN MÂY'],'1a5365','ffefae')
    for i in range(3):
        q=T(0,6.3*i,-10.5)
        box(q@T(0,3.1,0),38,6.5,2,'ffd459' if day else 'b07942','',0,False)
        for k in range(-2,3):
            a=q@T(k*7.5,3.34,1.05)
            box(a,4.91,3.62,.22,'fff8b9' if not day and (i+k)%3 else '499be1','',1,False)
            for h in range(-3,4):box(a@T(h*.71,0,.2),.11,3.84,.19,'2b5287')
            box(a@T(3.71,-.18,1.67),.45,6.3,.45,'eddfbe')
        box(q@T(0,6.1,2),39,.48,3.96,'fbf1de')
        if i:
            box(q@T(0,1.9,3.62),38,.14,.14,'225579')
            for k in range(-18,19):box(q@T(k,.99,3.62),.14,1.98,.14,'205a7f')
    sign(T(0,8.56,-6.12),12.8,1.52,'TRƯỜNG TRUNG HỌC' if day else 'TRUNG TÂM BỔ TÚC')
    for s in [-1,1]:
        bm.bench(T(s*5.08,0,-5.42))
        tree(s*9,-3,1.25 if day else .79)
        block(s*7.2,2.52,-3.4,1.46,5,1.42,'edc26b')
        for j in range(8):block(s*(7+j*.71),2.22,-3.4,.13,4.5,.16,'155869')
