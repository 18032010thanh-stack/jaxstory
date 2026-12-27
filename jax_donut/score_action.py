from score_sets import *
from cast_profile import actor as play
import stage, friends

# Extra roles wear the existing avatar meshes with color and wardrobe changes.
def suit(m,h):
    box(m@T(0,.12,.55),.47,1.68,.08,'fffbe3')
    box(m@T(0,.13,.62),.2,1.42,.05,'da2738')
    for s in (-1,1):box(h@T(.27*s,0,.651),.53,.26,.078,'1b2034')
def apron(m,h):
    box(m@T(0,-.26,.544),1.68,1.45,.097,'84432e')
    for s in (-1,1):box(m@T(.52*s,.65,.55),.17,.68,.11,'874832')
    box(m@T(0,-.48,.612),1,.47,.04,'ffd586')
def uncle(m,h):
    cyl(h@T(0,.59,0),1.76,.22,1.72,'fff4dc')
    box(h@T(0,-.196,.661),.61,.1,.044,'3d2a1e')
def clips(m,h):
    for s in [-1,1]:ball(h@T(.63*s,.56,.35),.35,.4,.3,'f34578')
for code,info in {'boss':('26263d','1c2332','dad',suit),'tu':('ef8438','594143','dad',uncle),'sau':('de3f7a','5d2346','mom',clips),'shop':('55a6d1','623d34','rosa',apron)}.items():
    guest_cast[code]=info

@lru_cache(None)
def paper(name):
    key='paper'+name
    bg='fffcec'
    a=Image.new('RGB',(640,792),'#'+bg);p=ImageDraw.Draw(a)
    p.rounded_rectangle((14,14,626,778),10,outline='#b3b6bd',width=3)
    for i in range(217,750,63):p.line((35,i,604,i),'#94c5ee',2)
    p.line((65,166,65,752),'#eda396',2)
    def txt(x,y,s,k,c='#234487'):
        p.text((x,y),s,font=font(k),fill=c,anchor='mm')
    if name=='bill':
        txt(320,105,'HÓA ĐƠN',77)
        txt(320,286,'1.800.000 đ',86,'#e2262d')
        txt(320,490,'SỐ DƯ HỌC BẠ',55)
        txt(320,620,'4,5 ĐIỂM',99,'#e2262d')
    elif name=='review':
        for j,s in enumerate(['Bài viết chân thật,','nhưng kể tật xấu','người thân nhiều quá!','Trừ 4 điểm.']):
            txt(322,229+j*93,s,45 if j<3 else 65,'#d92336')
    else:
        mark=name.split()[0]
        txt(237,91,'KIỂM TRA '+name.split()[1],39,'#192b60')
        p.ellipse((446,23,614,163),outline='#dc1b27',width=8)
        txt(530,87,mark,55 if len(mark)>2 else 94,'#db2222')
        ls={'essay':['Tả người em','yêu thương nhất','trong gia đình.','','Jax đã 15 tuổi mà','ngủ vẫn ôm vịt bông.'],
            'bro':['Tả anh trai','của em.','','Anh Hai em rất quý','con vịt bông...'],
            'dad':['Tả ba em.','','Ba em rất yêu','thiên nhiên...']}.get(name.split()[-1],[])
        for j,s in enumerate(ls):txt(335,250+63*j,s,42)
        if not ls:
            for j in range(6):
                for l in range(3):
                    x=82+164*l
                    p.line((x,245+j*63,x+120+(j*l)%4*10,245+j*63),'#4262ab',6)
    texture(key,a)
    return key

def sheet(m,name,stain=0):
    box(m,1.54,1.91,.042,'f4e5cd')
    flat(m@T(0,0,.026),1.54,1.91,paper(name))
    if stain:
        ball(m@T(.029,.197,.047)@S(stain,stain,1),1.27,.205,.025,'b83817')
        ball(m@T(.37,.144,.048)@S(stain),.26,.16,.04,'c63b18')

def duck(m):
    ball(m,1.02,.75,.82,'ffcb36')
    ball(m@T(0,.48,.14),.71,.68,.7,'ffdc49')
    for s in (-1,1):ball(m@T(s*.149,.54,.45),.071,.082,.053,'37232b')
    ball(m@T(0,.393,.516),.37,.12,.23,'ff7623')
    for s in (-1,1):ball(m@T(s*.224,-.29,.26),.25,.11,.38,'ff7623')

def prop(m,k):
    if k=='tea':tea(m)
    elif k=='pen':
        cyl(m@Z(-17),.09,1.37,.09,'1e3cb2')
        cyl(m@Z(-17)@T(0,-.69,0),.052,.16,.052,'ffce96')
    elif k=='phone':
        box(m,.8,1.4,.15,'151c2b')
        box(m@T(-.19,.47,.084),.29,.29,.03,'486285')
        ball(m@T(-.19,.48,.11),.16,.16,.06,'233449')
    elif k=='duck':duck(m)
    elif k=='bread':
        ball(m@Z(33),.71,1.66,.69,'ffbb51')
        for i in range(3):box(m@Z(33)@T(0,.36*i-.36,.329)@Z(11),.41,.095,.07,'ffe09a')
    elif k=='pepper':
        for i in [-1,0,1]:kit('pepper',m@T(.31*i,0,0)@X(82)@Y(20*i)@S(3.42))
    elif k=='soap':soap(m)
    elif k=='ink':
        for j in range(5):ball(m@T(.23*sin(8*j),.26*cos(9*j),0),.105,.125,.06,'223acd')
    elif k=='notebook':
        box(m,1.49,1.79,.15,'19739a')
        label(m@T(0,.21,.086),1.28,.55,'TẬP VĂN')
    elif k=='book':
        box(m,1.53,1.92,.18,'8a2324')
        label(m@T(0,.23,.097),1.42,.51,'HỌC BẠ','8a2324','ffe477')
    elif k=='essay':sheet(m,'6 VĂN essay',1)
    else:sheet(m,k)

def star(name,x,z,angle,moods,t,u,*,held='',side=1,raiseby=1,walk=0,spin=0,look=0,scale=1,seat=False,base=0,chat=False,gesture=0,down=0,tilt=0,fold=False,pat=False):
    # m is torso center. Keep rigid limbs rotating at shoulders, attach items at palms.
    if name=='remy':scale*=.82
    osc=sin(t*5+x)
    stride=walk*sin(10*t)
    a=angle+spin
    m=T(x,base+(2.46 if seat else 3.02)*scale+.113*abs(stride),z)@Y(a)@S(scale)@Z(tilt+1.4*stride+.88*osc)
    arms={}; palms={}
    for i,s in enumerate((-1,1)):
        active=held and s==side
        ang=(19+74*raiseby+4*osc if active else 9+gesture*(52+14*osc)+s*29*stride+6*sin(t*4+s))
        inward=(18 if name!='remy' else 10) if active else 7
        q=m@T(s*1.5,.58,0)@Y(-s*inward)@X(-ang)@T(0,-.58,0)
        if pat and i==1:
            q=m@T(1.5,.58,0)@Y(14)@X(-128+5*sin(t*9))@T(0,-.58,0)
        if fold:q=m@T(s*.49,-.12+s*.18,1.03)@Z(s*86)
        arms[i]=q
        p=q@T(0,-1.42,0)
        hand=T(*p[:3,3])@Y(a*.52)@S(scale)
        palms[s]=hand
        if active:
            close=held in ('ink','pen','soap','tea','duck','bread','phone')
            offset=.05 if close else -.39
            if held=='ink':offset=.04
            prop(hand@T(0 if close else .18*s,offset,(.115 if held=='ink' else .47) if close else .49)@Z(s*6+2*osc)@S(1 if close else .83),held)
    mood=moods.split()[min(int(u*len(moods.split())),len(moods.split())-1)]
    if chat and sin(t*19)>.36:mood='wow' if mood in ('sad','panic','shut') else 'laugh'
    if .065>(t+.33*x+1)%2.17:mood='shut'
    opts=dict(turn=look+4*osc,nod=down+3*cos(t*5)+chat*3*sin(t*13),roll=3*sin(t*3.2),sit=seat,leg=29*stride,arm_pose=arms)
    head=stage.actor(name,m,mood,**opts) if name in guest_cast else play(name,m,mood,**opts)
    return head,palms
