"""Opt-in alternate R6 skins. No stage replacement or guest registration."""
from pathlib import Path
from art import T,S,X,Y,Z,draw,box,ball,cyl,texture,texs,Image,face
from stage import clamp

ROOT=Path(__file__).resolve().parent
SKINS={'a':'mimi','b':'ziggy','lead_m':'lead_m','lead_f':'lead_f','father_new':'father_new'}

def hair(who,h):
    if who=='a':
        draw('mom',h@T(0,.073,0)@S(1.08),'ffffff','mom')
        ball(h@T(0,.658,-.075),1.73,1.08,1.68,'ef2435')
        cyl(h@T(0,.61,-.7),1.64,.105,1.12,'bc1d2c')
        ball(h@T(0,1.196,-.105),.176,.12,.176,'9e1022')
    elif who=='b':
        draw('remy',h@T(0,.12,0)@S(1.02),'ffffff','remy')
        for s in (-1,1):
            q=h@T(s*.294,-.043,.681)@Y(10*s)
            box(q,.605,.347,.076,'fff7ec')
            box(q@T(0,0,.045),.493,.237,.036,'f42a41' if s<0 else '177cff')
            box(q@T(-.129,.025,.067)@Z(-26),.042,.171,.012,'ffe4dc')
        box(h@T(0,-.04,.704),.125,.041,.057,'fff7ec')
    elif who=='father_new':
        # Receding temples, parted front and tapered short nape.
        ball(h@T(0,.24,-.36),1.47,1.34,.96,'392323')
        cyl(h@T(0,.606,-.03),1.421,.275,1.41,'432726')
        for s in (-1,1):
            ball(h@T(.626*s,.312,-.07)@X(-14),.23,.88,.82,'422524')
            for i in range(3):
                box(h@T(s*(.646+.017*i),.124+.05*i,.224-.065*i)@X(-19),.096,.34,.08,['aca29a','77635d','695452'][i])
        for i in range(4):
            ball(h@T(-.176+.045*i,.61+.067*i,.43-.125*i)@Z(14)@Y(-13),1.14,.34,.55,['482827','60362a','543026','492722'][i])
        ball(h@T(.475,.58,.365)@Z(-34),.52,.32,.46,'563024')
    elif who=='lead_m':
        # Close fade, high forward rolled curls and a shaved notch.
        cyl(h@T(0,.48,-.03),1.398,.38,1.39,'1c2237')
        ball(h@T(0,.22,-.45),1.37,1.17,.72,'222137')
        for j in range(3):
            for i in range(4):
                ball(h@T((i-1.5)*.363,.79+.085*i-.09*j,.46-.426*j)@Z(18),.61,.6,.65,['352945','261d38','443451'][(i+j)%3])
        for i in range(2):box(h@T(-.681,.38+.092*i,.04)@X(17),.042,.042,.4,'f5b99b')
    else:
        # Blunt plum bob, asymmetric space bun and amber comb.
        ball(h@T(0,.01,-.435),1.61,1.78,1.04,'52223e')
        cyl(h@T(0,.57,0),1.513,.4,1.48,'6c2846')
        for s in (-1,1):
            ball(h@T(s*.64,-.02,.106)@Z(s*6),.38,1.67,.91,'682443')
            ball(h@T(.27*s,.50,.536)@Z(-s*24),.88,.357,.41,'84304e')
        ball(h@T(.56,.923,-.18),.89,.92,.9,'722342')
        cyl(h@T(.56,.776,-.18)@Z(-20),.906,.105,.909,'ffb749')
        for i in range(2):box(h@T(-.55,.31+.109*i,.55)@Z(-21),.29,.057,.073,'ffd259')

def actor(who,m,e='smile',turn=0,nod=0,roll=0,arms=(0,0),out=(0,0),sit=True,
          tear=0,leg=0,fold=0,reach=0,arm_pose=None,kneel=None,*,outfit=None):
    name=outfit or SKINS[who]
    if name not in SKINS.values():raise ValueError(name)
    key='ai1_'+name
    if key not in texs:
        with Image.open(ROOT/(name+'.png')) as im:texture(key,im)
    draw('Torso',m,'ffffff',key)
    for i,s in enumerate((-1,1)):
        side=('Left','Right')[i]
        l=m@T(s*.5,-1,0)@X(-leg*s-87*float(sit))@T(0,-1,0)
        if kneel is not None:l=kneel@T(s*.5,.51,-.92)@X(90)
        if sit:l=l@S(1,1-.42*float(sit),1)@T(0,.63*float(sit),0)
        a=m@T(s*1.5,.58,0)@Z(s*out[i])@X(-arms[i])@T(0,-.58,0)
        if fold:a=m@T(s*(1.5-.15*fold),.58-.35*fold+s*.12*fold,1.04*fold)@Y(-s*fold*76)@X(-arms[i])@T(0,-.58,0)
        if reach and i==1:a=m@T(1.5-.10*reach,.58,.65*reach)@Y(-31*reach)@X(-90-9*reach)@T(0,-.58,0)
        if arm_pose and i in arm_pose:a=arm_pose[i]
        draw(side+' Leg',l,'ffffff',key)
        draw(side+' Arm',a,'ffffff',key)
    h=m@T(0,1.6,0)@Y(turn)@X(nod)@Z(roll)
    draw('head',h,'ffd1ac',face(e),3)
    hair(who,h)
    if who=='father_new':
        badge=m@T(.538,.197,.527)
        box(badge,.57,.415,.05,'e4f7f6')
        box(badge@T(0,.182,.031),.57,.074,.02,'26baba')
        box(badge@T(0,.26,.02),.12,.128,.04,'a9afbe')
        ball(badge@T(-.151,.007,.03),.145,.165,.044,'3e5381')
        for i in range(2):box(badge@T(.09,.041-.083*i,.034),.198,.027,.02,'2f4660')
    if tear:
        for s in (-1,1):
            z=h@Y(s*21.4)@T(0,-.135,.671)
            f=.425*clamp(tear*3)
            ball(z@T(0,-f*.48,.014),.068,f+.02,.054,'4acfff')
            ball(z@T(0,-f-.032-(tear*1.6+(s+1)*.23)%1*.48,.012),.101,.155,.095,'59d8ff')
    return h
