"""School POV performances. Fixed wrist and elbow links and floor-constrained soles."""
from episodes.pov import *
from math import sqrt,atan2,degrees
from stage import family_arm
from library.jax20.AI1.cast.actors import SKINS
from stage import guest_cast

def face(look=0, lift=0, smile=0, blink=0, surprise=0, mouth=0):
    x,b,g,bl,o,m=[round(v*10) for v in (look,lift,smile,blink,surprise,mouth)]
    name='pupil'+'_'.join(map(str,(x,b,g,bl,o,m)))
    if 'face'+name in texs:return name
    im=Image.new('RGBA',(512,512))
    pen=ImageDraw.Draw(im)
    ink='#2b1724'
    for s in (-1,1):
        a=256+s*87
        y=278+bl*.5
        h=max(3,(34+o*1.22-g*.57)*(1-bl*.097))
        if bl<9:
            pen.ellipse((a-22+x*1.6,y-h,a+22+x*1.6,y+h),ink)
            if bl<6:pen.ellipse((a-13+x*1.6,y-.62*h,a+x*1.6,y-.62*h+12),'white')
        else:pen.arc((a-28,265,a+28,302),4,176,ink,9)
        v=b if s>0 else -.21*b
        pts=[(a+s*(i-37),221-1.7*o+.15*g*(.6-i/7)-v*(2.96+2.5*sin(i*pi/74))-6*sin(i*pi/74)) for i in range(75)]
        pen.line(pts,ink,14)
        if g>5:pen.ellipse((a+s*27-27,324,a+s*27+27,342),'#f6a291')
    if o>5:pen.ellipse((233,348,279,365+o*3),ink)
    else:
        line=[(201+i,365+(6+2*g)*sin(i*pi/110)-g*1.28*(i/110)**3) for i in range(111)]
        pen.line(line,ink,11)
        if m>0:
            pen.polygon(line+[(201+i,365+(6+2*g+4*m)*sin(i*pi/110)-g*1.28*(i/110)**3) for i in reversed(range(111))],ink)
            if m>5:pen.line([(201+i,371+(6+2*g)*sin(i*pi/110)-g*1.28*(i/110)**3) for i in range(13,97)],'white',9)
    texture('face'+name,im)
    return name

def blink(f,*keys):
    return max([pulse(f,k-2,k,k+1,k+4) for k in keys] or [0])

def joint(base,end):
    n=engine.unit(base-end)
    x=engine.unit(np.cross(n,(0,0,1) if abs(n[2])<.93 else (1,0,0)))
    q=T(*((base+end)*.5))
    q[:3,:3]=np.column_stack((x,n,np.cross(x,n)))
    return q

def flex(start,w,m,i,upper,bend,splay):
    s=2*i-1
    a=m@T(1.5*s,.58,0)@Z(s*splay)@X(-upper)
    elbow=a@T(0,-.74,0)
    hand=elbow@X(-bend)
    # Split the two-unit R6 sleeve at the fold. Each piece has constant dimensions.
    top=a@T(0,-.16,0)
    fore=hand@T(0,-.42,0)
    record_limb(top)
    record_limb(fore)
    if w=='n':
        ix=start+3+5*i
        replace_part(ix,top@S(.99,1.16,.99))
        replace_part(ix+1,hand@T(0,-.629,0)@S(.98,.422,.98))
        replace_part(ix+2,hand@T(0,-.377,0)@S(1.005,.116,1.005))
        box(hand@T(0,-.15,0),.985,.41,.985,'262742')
        ball(elbow,.971,.89,.964,'262742')
    else:
        side='Left' if not i else 'Right'
        key='hoodie' if w=='j' else 'ai1_'+SKINS[w]
        replace_part(start+2+i*2,top@S(1,.58,1))
        draw(side+' Arm',fore@S(.99,.42,.99),'ffffff',key)
        ball(elbow,.953,.89,.956,{'j':'1767cc','a':'09a768','b':'ffbd16'}[w])
    return pt(hand,0,-.84,0)

def student(w,m,e,*,bends=None,feet=None,**kw):
    start=len(engine.queue)
    h=person(w,m,e,**kw)
    for i,v in (bends or {}).items():flex(start,w,m,i,*v)
    if feet is not None:
        for i,leg in enumerate(feet):
            record_limb(leg)
            if w=='n':
                replace_part(start+1+5*i,leg@T(0,.18,0)@S(.989,1.64,.99))
                replace_part(start+2+5*i,leg@T(0,-.8,.03)@S(.995,.4,1.08))
            else:replace_part(start+1+2*i,leg)
    return h

def walk(x,z,yaw,phase,amount=1,lean=0,floor=0):
    # Pendulum swing and side weight shift, heel rolls before toe-off.
    swing=sin(phase)*amount
    q=T(x,0,z)@Y(yaw)@T(.108*cos(phase)*amount,0,0)@X(lean)
    feet=[q@T(s*.5,-1,0)@X(-s*24*swing-lean)@T(0,-1,0) for s in (-1,1)]
    off=T(0,floor+.021-min(low(k) for k in feet),0)
    return off@q,[off@k for k in feet],24*swing

def title(im,lines,alpha=1):
    strip=words(lines)
    h=strip.shape[0]
    a=strip[:,:,3:].astype('f')*(alpha/255)
    im[:h]=im[:h]*(1-a)+strip[:,:,:3]*a
    return im

@lru_cache(None)
def words(lines):
    im=Image.new('RGBA',(1080,360))
    d=ImageDraw.Draw(im)
    for i,line in enumerate(lines):
        size=78 if i else 64
        while d.textlength(line,font(size))>946:size-=1
        for dy,col in [(7,'#181225'),(0,'#fff9eb' if not i else '#ffda60')]:
            d.text((540,161+dy+i*87),line,anchor='mm',font=font(size),fill=col,stroke_width=8,stroke_fill='#181225')
    return np.asarray(im)
