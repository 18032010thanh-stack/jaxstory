"""Geometry-only neighborhood, shops, home and evening school."""
from diem_assets import *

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
    for x in (-4,4):
        cyl(T(x,6.3,-3.9),.76,1.22,.76,'ee4e22')
        cyl(T(x,5.6,-3.9),.09,.42,.09,'ffb72a')
    block(0,3.5,-5.72,12.42,7,.6,'ffe7bd')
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
                    m=b@T(.77*(l-2),.12,0)
                    if style=='veg':kit('orange' if j!=1 else 'pepper',m@S(3.83))
                    elif style=='pho':kit('bowl',m@S(1.4))
                    else:ball(m@T(0,.35,0)@Z(26),.6,1.08,.66,'fcba43')
        if style=='pho':kit('pot',T(-1.3,0,-3.6)@S(4.5))

def home(style):
    room(True)
    for side in (-1,1):
        block(9.6*side,4.82,-5.11,.34,9.64,.48,'8a5135')
        block(side*10.53,2.01,0,.38,.18,22,'f1ce93')
        bm.plant(T(side*8.8,0,-3.6),1.64)
    block(0,9.01,-5.18,22,.32,.52,'aa6438')
    if style in ('rest','dine'):
        bm.printboard(T(-6.93,5.97,-4.87),3.3,1.24,['BẾN MÂY'],'186863','ffefbb')
    schoolday=style=='class'
    if schoolday:
        block(0,2,-5.19,21,4,.28,'71caaa',False)
        block(0,4.48,-5,12.9,4.65,.26,'9f623e')
        block(0,4.5,-4.83,12.52,4.3,.17,'1a6654')
        label(T(0,5.77,-4.73),12,1.5,'LỚP BỔ TÚC BAN ĐÊM','1a6654','faf5cc')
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
        sign(T(0,6.5,-5),6.6,1.32,'NHÀ HÀNG CƠM NGON','1b5148','ffde68')
        return
    if style=='hair':
        block(0,4.7,-5,22,9.4,.36,'ffadc1',False)
        for s in (-1,1):
            block(s*3.8,4.19,-4.66,6.8,5,.28,'352443')
            block(s*3.8,4.19,-4.48,6.5,4.7,.16,'76c8ed')
            for j in range(8):cyl(T(8*s,2+j*.47,-4.48),.8,.47,.8,['f34947','fef8ee','397ce2','fef8ee'][j%4])
        sign(T(0,7.97,-4.23),8.4,1,'HỚT TÓC BÌNH DÂN','214183')
        return
    if style=='dine':
        ground('f3dcb7')
        for j in range(2):
            kit('bookcaseOpen',T(2.19+j*3.28,.05,-3.36)@S(8))
            for k in range(3):
                kit('bowl',T(2.75+j*3.28+k,4.56,-3.53)@S(1.62))
        cyl(T(-4.6,6.4,-5.11)@X(90),2,.18,2,'563126')
        cyl(T(-4.6,6.4,-4.98)@X(90),1.82,.12,1.82,'fffbea')
        for a in [10,110]:box(T(-4.6,6.4,-4.89)@Z(a)@T(0,.38,0),.09,.75,.07,'282334')
        sign(T(-1.55,5.67,-5.15),1.8,2.2,'15','fff6e2','c43121')
        block(-1.55,6.67,-5,1.82,.53,.09,'d93c33')
        return
    if style=='study':
        for i in (-1,0,1):
            kit('bookcaseOpen',T(i*4-1.58,0,-3.1)@S(7.8))
            for j in range(3):kit('books',T(i*4-1.3,2.15+j*1.64,-3.43)@S(7))
        kit('desk',T(-2.66,0,2.87)@S(7.36,6.65,6))
        kit('books',T(-2.55,2.55,2.41)@S(6))
        kit('lampRoundTable',T(1.63,2.55,2.23)@S(5))
        kit('chairDesk',T(-1.11,0,.84)@S(7))
        return
    for s in (-1,1):
        kit('pottedPlant',T(s*6.2,0,-3.08)@S(10))
        for j in range(2):
            sign(T(s*(1.54+3.13*j),5.84,-5.16),2.66,1.93,'BẰNG KHEN','fff6de','c22a22')
    sofa(T(0,0,-2.62)@S(1.22,1,1))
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
        tree(s*9,-3,1.25 if day else .79)
        block(s*7.2,2.52,-3.4,1.46,5,1.42,'edc26b')
        for j in range(8):block(s*(7+j*.71),2.22,-3.4,.13,4.5,.16,'155869')
