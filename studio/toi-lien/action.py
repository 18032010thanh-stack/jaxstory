"""Tới liền! Acting and framing. Run with jax_donut as the working directory."""
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[2]))
from studio.library.characters.jax.motion import interpolate
from math import sin, cos, pi
import numpy as np
import cv2
import engine as e
import town3 as t
import takes as a
import landmarks
from takes import T,Y,Z,X,S,arm,perform,palm,prop,star,step,duck
from story import SHOTS
import travel
from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw

marks={r['name']:r['start'] for r in SHOTS}
def tongue(face,frame,speak):
    if speak and 3 <= frame%14 < 8:
        return 'laugh' if face in ('smile','happy','cool','wink') else 'wow'
    return face

def phone(name,x,z,yaw,f,face='smile',item='',call=1,speak=True,tilt=0,look=0,base=0,nod=0):
    # Rigid arm joints. The handset and the thing brought along both follow palms.
    # Vocal emphasis leads to shoulder rotation and a following nod.
    accent=sin(f*.17) if speak else sin(f*.11)*.45
    m=T(x,3.02+base+.055*sin(f*.19),z)@Y(yaw+9*accent)@Z(tilt+3*accent)@X(5*accent)
    l=arm(m,-1, (81+19*sin(f*.17) if item else 19+14*sin(f*.14)+47*max(0,accent)), 28 if item else 2)
    r=arm(m,1,36+104*call+2*sin(f*.23),-12-7*call)
    perform(name,m,f,tongue(face,f,speak),look+9*sin(f*.17),nod+7*sin(f*.27),
            (l,r),-5*call,blinks=(27,83,164))
    prop(T(*palm(r))@Y(yaw)@T(.03,.05,.46)@Y(-26*call)@Z(8)@S(.82),'phone')
    if item:
        held=T(*palm(l))@Y(yaw)@T(.17,.18,.43)@Z(-9+3*sin(f*.16))
        if item=='duck':duck(held@S(1.31))
        else:prop(held,item)

def frame(row,f):
    q=row['name'];n=f-row['start'];length=row['end']-row['start']
    u=n/(length-1);p=step(u,0,1); pulse=sin(pi*u)
    day='day'
    def cam(x,y,z,w,yaw=0,el=5,roll=0,travel=.08,lens=.76):
        e.camera((x,y,z),w*(1-travel*p),yaw+2.3*(p-.5),el,roll,lens=lens)
    def talk(who,x,z,angle,mood,**kw):
        kw.setdefault('chat',row['who']=={'jax':'Jax','mom':'Má','dad':'Ba','tu':'Chú Tư','ben':'Ben'}.get(who))
        return star(who,x,z,angle,mood,(f+7*x)/30,u,**kw)
    def popin():
        return 1.65*(1-step(n,0,6))+.22*sin(pi*step(n,6,13))
    if q in ('ring','answer','bag'):
        place='study'; t.bed_set()
        t.backpack(T(1.48,2.53,-.62)@Y(-15))
        if q=='bag':
            cam(1.53,2.53,-.55,3.56,-15,15,-4,.17)
        else:
            phone('jax',-.84,-.74,6,f,'shut' if f<18 else 'wow' if f<30 else 'happy',
                  'duck',step(f,3,26),q=='answer',-7+7*step(f,0,30),-7,0,15-17*step(f,9,30))
            if q=='ring':cam(-.48,3.68,-.44,6.07,14,7,-6*(1-p),.28)
            else:cam(-.45,4.32,-.43,3.49,11,1,0,.13)
    elif q in ('pop','rule','duck','duckface','ben','schoolbag','record'):
        place='campus';t.campus(True)
        k=f-marks['pop']
        talk('rosa',-5.1,-3.03,44,'smile cool',held='book',look=12)
        phone('ben',-2.05-.67*step(k,4,15)*(1-step(k,25,48)),-.12,25,k,'wow' if k<40 else 'laugh' if q=='record' else 'smile',
              call=1-step(k,24,59),speak=q in ('ben','schoolbag'),look=26*step(k,1,10))
        recoil=step(k,2,14)*(1-step(k,16,39))
        phone('jax',1.95+.35*recoil,.2-.68*recoil,-21+23*recoil,k,'panic' if k<36 else 'wow' if k<92 else 'sad',
              'duck',1-step(k,19,43),False,tilt=-6*sin(k*.28)*(1-step(k,10,30)),
              look=interpolate(k,[(0,-19),(55,-19),(77,16),(170,16),(191,-17)]),base=popin() if q=='pop' else 0,
              nod=21*step(k,60,88)-17*step(k,140,161))
        if q=='pop':cam(0,3.63,.3,10,-4,2,8*(1-p),.18)
        if q=='rule':cam(-.25,3.65,.3,8.94,10,4,0,.12)
        if q=='duck':cam(1.34,3.34,1.38,4.1,-21,12,0,.18)
        if q=='duckface':cam(.76,3.73,1.78,2.25,15,6,-6,.10)
        if q=='ben':cam(-2,4.13,.15,4.42,26,3)
        if q=='schoolbag':cam(1.83,4.27,.28,3.1,-24,4,0,.18)
        if q=='record':cam(.03,3.65,.3,7.86,6,5,0,-.17)
    elif q in ('bread','sauce','ok','wait','collect','back','ticket','return'):
        place='shop';t.outlet('bread');t.counter()
        k=f-marks['bread']
        chasing=q in ('wait','collect','back','ticket','return')
        if chasing:
            h=f-marks['wait']
            phone('tu',-2.05,.07,14,h,'wow' if h<33 else 'cool' if q!='return' else 'laugh',
                  call=step(h,18,52)-step(h,165,193),speak=q=='collect',look=24-24*step(h,21,49)+26*step(h,139,155))
        else:
            talk('tu',-2.05,.04,25,'happy wow',look=22,gesture=.4+.65*pulse)
        if q=='bread':
            travel.route('dad',k,0,51,(6.84,-2.59),(2.11,.3),'happy',look=-16,turn=40*step(k,36,55))
        elif q not in ('wait','collect'):
            h=f-marks['back'] if chasing else k
            high=1-step(h,14,47) if chasing else step(k,73,101)
            phone('dad',2.11,.3,-17,h,'panic' if q=='back' else 'sad' if chasing else 'happy',
                  'bread',high,q in ('sauce','ok'),look=-18+25*high,base=popin() if q=='back' else 0)
        if q=='bread':travel.fixed(1.48,4.07,.26,13.26,8,8)
        if q=='sauce':cam(1.69,3.87,1.04,4.22,-15,7)
        if q=='ok':cam(2.13,4.28,.31,3.98,8,2,0,.17)
        if q=='wait':cam(-.87,3.86,.71,8.57,-7,4,0,.17)
        if q=='collect':cam(-1.92,4.32,.39,3.67,11,1,0,.15)
        if q=='back':cam(-.1,3.64,.58,9.78,0,3,-8*(1-p),.14)
        if q=='ticket':cam(1.73,4,.61,4.7,-19,7,0,.21)
        if q=='return':cam(.18,3.7,.14,7.95,0,6,0,-.15)
    elif q in ('momcall','dinner','chew','oops','flash','normal','where'):
        place='dining';t.home('dine');t.meal(45,False)
        if q=='where':
            day='night'
            phone('dad',0,0,5,n,'wow',call=1,speak=True)
            cam(.1,3.76,.75,6.05,7,7,0,.23)
        elif q in ('flash','normal'):
            talk('mom',-3.47,0,32,'smile',seat=True,gesture=.46,look=24)
            talk('jax',0,0,-8,'cool shut',seat=True,held='phone',down=11,look=7)
            if q=='flash':cam(-1.59,3.45,.11,7.93,10,11,0,.18)
            else:cam(.12,3.74,.17,3.66,-4,1,0,.09)
        else:
            h=f-marks['dinner']
            phone('mom',-3.46,0,22,f,'happy' if q=='momcall' else 'wow' if q!='oops' else 'sad',
                  call=1-step(h,2,19),speak=q=='momcall',look=22)
            if q=='momcall':cam(-3.19,3.91,.25,4.7,19,6)
            else:
                phone('dad',.1,0,-12,h,'wow' if q=='dinner' else 'yum' if q=='chew' else 'panic',
                      'bread',1-step(h,3,22)+step(h,68,91),q!='chew',look=-18+25*step(h,25,51),
                      base=popin() if q=='dinner' else 0)
                if q=='dinner':cam(-1.5,3.69,.33,9.08,1,5,8*(1-p),.2)
                if q=='chew':cam(-.38,3.68,1.02,4.78,-16,6,0,.2)
                if q=='oops':cam(.24,4.27,.32,3.96,12,6,0,.21)
    elif q in ('gate','momwait','why','walkwhy','excuse','come'):
        place='campus'
        travel.gate(q,f,u,talk,cam)
    elif q in ('home','ask','done','what','listen','talk','recess','soft','reveal'):
        place,day=travel.doorway(q,f,u,cam)
    elif q in ('along','shop','stall','pass','gossip','lie','which','laugh','reverse','steps','psst','debt','paid','credit','cont'):
        place,day=travel.walk(q,f,u,cam,talk)
    else:
        place,day=pair(q,f,u,cam,talk)
    landmarks.light_set(place,day)
    assert all(tex.startswith('face') for _,_,_,tex,kind,_ in e.queue if kind==3)
    rgb=e.render(water_height=-1.225 if any(r[4]==-4 for r in e.queue) else None)
    return captions(rgb,row,n)

def pair(q,f,u,cam,talk):
    evening=f>=marks['tomorrow']
    day='night' if evening else 'day'
    n=f-marks[q]; p=step(u,0,1); pulse=sin(u*pi)
    who=next(r['who'] for r in SHOTS if r['name']==q)
    # The shared walk uses an absolute clock so strides survive a cut.
    place='town'; walk=1.; z=0.; gap=1.96
    if q in ('tomorrow','close','pickup','fetch'):
        t.outlet('veg');place='shop'
        k=f-marks['tomorrow']
        talk('sau',-4.17,-2.51,14,'cool happy',gesture=.55)
        turn=step(k,53,77)
        talk('mom',-1.89,-1+turn,104-84*turn,'smile wow' if k<66 else 'wow happy',
             look=-26+56*step(k,41,66),down=12*(1-turn),gesture=.4+.33*pulse)
        if k>50:
            travel.route('jax',k,51,112,(6.9,1.86),(1.97,.75),'happy',turn=72*step(k,83,114),
                         wave=step(k,62,74)*(1-step(k,96,114)),look=-22,gesture=pulse if q=='fetch' else .1)
        if q=='tomorrow':cam(-2.1,4.41,-1,7.95,-18,3,0,.15)
        if q=='close':travel.fixed(2.18,3.43,1.39,11.6,5,4)
        if q=='pickup':cam(-1.89,4.37,.3,3.77,22,3)
        if q=='fetch':cam(1.98,4.26,.91,3.96,-23,5,0,.17)
        return place,day
    t.street()
    landmarks.street_background(1,True)
    if q in ('tag','half','same'):
        k=f-marks['tag'] if q!='same' else n
        z=-2.5+.10*k
        for name,x in [('mom',-1.98),('jax',1.98)]:
            left=name=='mom'
            travel.actor(name,k,x,z,0,z+3+left*.59,1,'laugh' if q=='half' and (left or n>23) else 'cool' if left else 'wow',
                         look=33 if left else -33,gesture=pulse if left else 0,
                         bounce=.31*abs(sin(3*pi*u)) if not left and q=='half' and n>21 else 0)
        if q=='half':cam(0,3.65,z+.4,8.48,1,0,0,-.23)
        else:cam(-1.86,4.32,z+.25,3.89,27,3)
    else:
        h=f-marks['phone']
        z=4.5+1.6*step(h,0,28)
        talk('mom',-1.93,z,25,'smile wow',look=21,gesture=.54*pulse)
        ph=step(h,6,32)-step(h,158,206)
        face={'phone':'wow','almost':'smile','stop':'panic','slow':'happy'}[q]
        phone('jax',1.92,z,-8,h,face,call=ph,speak=who=='Jax',tilt=6 if q=='stop' else 0,
              look=-32*step(h,105,125),nod=10*(1-ph),base=.43*sin(pi*u) if q=='stop' else 0)
        if q=='stop':cam(1.92,4.68,z+.17,3.1,0,1,-6*(1-p),.15)
        elif q=='slow':cam(0,3.74,z+.3,8.6,4,3)
        else:cam(1.81,4.18,z+.26,4.26,-12,3)
    return 'town','night'

@lru_cache(256)
def text_layer(w,h,line,who):
    lines=line.split('|')
    size=round(w*.064)
    while True:
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
        if max(font.getlength(s) for s in lines)<.883*w:break
        size-=1
    thickness=max(1,round(w*.0058))
    patch=Image.new('RGBA',(w,round(h*.22)))
    d=ImageDraw.Draw(patch)
    ink={'Má':'#9DFFDC','Ben':'#83EEFF','Ba':'#FFBC85','Jax':'#FFDC67','Chú Tư':'#FFBC85'}.get(who,'#FFFEF8')
    for j,s in enumerate(lines):
        y=patch.height*.48+(j-(len(lines)-1)*.5)*size*1.32
        for off,col,stroke in [(max(1,w//220),'#101726',thickness+1),(0,ink,thickness)]:
            d.text((w//2,y+off),s,font=font,stroke_width=stroke,stroke_fill='#101726',anchor='mm',fill=col)
    return patch

def captions(rgb,row,n):
    h,w=rgb.shape[:2]
    pic=Image.fromarray(rgb)
    cap=text_layer(w,h,row['line'],row['who'])
    pic.paste(cap,(0,round(.66*h)),cap)
    if row['name'] in ('pop','dinner','back') and n<14:
        d=ImageDraw.Draw(pic)
        for j in range(13):
            ang=j*2*pi/13+.09
            x,y=sin(ang),cos(ang)
            i=.19+.016*n;r=i+.13*(1-n/14)
            d.line(((.68+x*i)*w,.445*h+y*w*i,(.68+x*r)*w,.445*h+y*w*r),
                   '#FFF397',max(1,round(.012*w*(1-n/14))))
        if n<4:
            pic=Image.blend(pic,Image.new('RGB',(w,h),'#fff9c5'),.39*(1-n/4))
    return pic
