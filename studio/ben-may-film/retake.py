"""Bến Mây V1 acting and camera revisions. Only applied in the review renderer."""
import engine as e, cv2, numpy as np
import town3 as t, takes as a, feature_stage as v, landmarks as lights, episode52
from takes import T,Y,X,Z,S,V,step,arm,palm,aim,perform,star,sin,pi,block,label,box,ball
from cuts_v2 import CAM,spans,base
from timing import TIMES
from contextlib import contextmanager

@contextmanager
def stage_cue(module, name, replacement):
    old=getattr(module,name)
    setattr(module,name,replacement)
    try:
        yield
    finally:
        setattr(module,name,old)

def table_reaction(i,n):
    def seated(name,x,z,angle,moods,time,u,**kw):
        if name=='jax':
            if i==21:
                kw['down']=9-14*step(n,71,89)
                kw['look']=20*step(n,78,98)
                moods='happy' if n<51 else 'wow' if n<85 else 'sad'
            else:
                kw['down']=11-19*step(n,79,96)
                kw['look']=17*step(n,77,100)
                moods='smile' if n<88 else 'happy'
        return star(name,x,z,angle,moods,time,u,**kw)
    with stage_cue(v,'star',seated):
        v.story(i,n/30,n/(124 if i==21 else 108),51/124 if i==21 else 40/108)

def drink(n):
    # Withdraw the cup by moving the arm, keeping both grip and straw on it.
    beat=np.interp(n,[0,19,36,42,59],[122,143,163,174,199])
    def withdraw(m,s,ang,swivel=0):
        if s==1 and m[0,3]>0:
            swivel+=28*step(beat,166,180)
            ang-=12*step(beat,167,185)
        return arm(m,s,ang,swivel)
    def straw(center,lip,drink_level,f):
        if f<=169:
            return milk(center,lip,drink_level,f)
        # The hand tips the straw away from the nose as the rim falls.
        end=a.mix(lip,center+V(.22,1.28,.07),step(f,169,179))
        return milk(center,end,1.,f)
    milk=a.milk
    with stage_cue(a,'arm',withdraw),stage_cue(a,'milk',straw):
        a.boba(beat)


def point_to_kitchen(n):
    t.home('rest');t.meal(6,False)
    block(2.11,3.24,-3.4,4.63,6.49,.58,'932527')
    block(2.11,3.14,-3.07,4.23,6.09,.24,'9bbcca')
    label(T(2.11,7.05,-3.05),3.1,1.1,'BẾP','a22c2e','ffd453')
    for j in range(14):a.cyl(T(2.3,1.51+.17*j,-2.3),2.1,.14,2.21,'fafafa')
    p=step(n,46,63)
    m=T(-1.92,3.03,-.3)@Y(12+26*p)
    perform('shop',m,n,'cool' if n<60 else 'shut' if n<63 else 'cool',
            -33+61*step(n,43,54),3-14*p,(arm(m,-1,14),arm(m,1,15+96*p,67+18*p)),2)

def time_passes(n):
    t.street()
    # Rotate just the existing two hands about the market clock pivot.
    if 79<=n<104:
        for k,(va,raw,c,tex,kind,shadow) in enumerate(e.queue):
            pos=np.frombuffer(raw,np.float32).reshape(4,4).T
            if abs(pos[2,3]+46.56)<.003 and abs(pos[0,3])<1 and abs(pos[1,3]-19)<1:
                speed=60 if pos[0,3]>0 else 720
                turn=T(0,19,0)@Z(-speed*step(n,79,103))@T(0,-19,0)
                e.queue[k]=(va,(turn@pos).T.tobytes(),c,tex,kind,shadow)
        return
    time=n/30
    stop=step(n,61,78)
    m=T(-2.32,3.03,-.38+.38*stop)@Y(9+31*stop)@Z(2*sin(time*6))
    grip=arm(m,-1,8+8*sin(n*.32)*(1-stop),5)
    perform('dad',m,n,'smile' if n<105 else 'laugh',13+12*stop,2,
            (grip,arm(m,1,18+38*stop+12*sin(n*.34))),3)
    knot=palm(grip)+V(0,-.56,.04)
    ball(T(*knot),.41,.43,.36,'343348')
    ball(T(*(knot+V(.12*sin(n*.33)*(1-stop),-.93,0))),1.64,1.82,1.64,'363449')
    star('tu',2.26,.06,-42,'smile laugh',time,n/150,look=-17,gesture=.71,chat=True)
    star('mom',-5.88,-1,38,'wow sad panic',time,n/150,gesture=.94,look=24)

def pen(n):
    t.street()
    u=step(n,14,34)
    star('jax',-1.87,-1.28+1.84*step(n,0,100),16,'smile cool wink',n/30,n/109,
         held='pen',raiseby=.22+.93*u,look=13+16*u,walk=.25*(1-u))
    for j,(name,x,z) in enumerate([('sau',1.86,-1.85),('tu',-4.85,-3.88)]):
        sign=1-2*j
        dodge=step(n,49+9*j,78+8*j)
        mood='smile' if n<39+4*j else 'wow' if dodge<.13 else 'panic'
        star(name,x+sign*(5.65-abs(x))*dodge,z-2.58*dodge,sign*(151*step(dodge,0,.55)-26),
             mood,n/30,n/109,walk=sin(pi*dodge)*1.16,look=-sign*(17+14*u),gesture=.32+.55*u)
        block(sign*5.81,2.79,z-.21,3.99,5.6,.53,'945332')
        for k in range(6):block(sign*(4.11+k*.67),2.83,z+.12,.61,5.32,.15,'c37642' if k%2 else 'd49647')
        label(T(5.84*sign,4.72,z+.24),3.71,.95,'ĐÓNG CỬA' if dodge>.77 else 'MỞ CỬA','b21d33' if dodge>.77 else '12765a','fff5d5')

def suspect(n):
    if 16<=n<36:
        v.story(22,1.62+(n-16)/30,.73,.52)
        return 'living','night'
    if 55<=n<70:
        v.story(32,.28+(n-55)/30,.12+.012*(n-55),.45)
        return 'study','night'
    if 36<=n<55:
        v.report('6 VĂN essay',.37+.24*step(n,36,69),True)
        return 'study','day'
    t.street()
    star('jax',0,0,-14,'cool' if n<16 else 'wow' if n<84 else 'panic',n/30,n/99,
         held='essay',side=-1,raiseby=.84,look=-21+31*step(n,72,90),down=18-21*step(n,74,91))
    return 'town','day'

def corner(n):
    t.home('class')
    block(4.72,4.64,-1.12,.4,9.25,8.3,'ebdfae')
    label(T(2.77,4.53,-4.45),4.47,2.18,'NỘI QUY|GIỮ TRẬT TỰ','fff4c9','204c73',103)
    peek=step(n,35,60)-step(n,78,98)
    star('dad',2.25,-2.47,150+117*peek,'sad panic',n/30,n/100,look=52*peek,down=12-9*peek,fold=True)
    m=T(-2.23,3.02,-1.32)@Y(32)
    perform('rosa',m,n,'cool' if n<78 else 'wow',24,3,
            (arm(m,-1,13),arm(m,1,49+48*step(n,1,18)-32*step(n,68,80)+34*step(n,80,90),69)),2)

def reveal(n):
    t.street()
    turn=step(n,1,17)
    star('remy',0,.54-2.04*turn,172-165*turn,'happy wink laugh',n/30,n/35,
         held='10 VĂN bro',side=-1,raiseby=.4+.74*step(n,7,18),chat=n>=17,
         gesture=.6*turn,look=-28*(1-turn),walk=1-turn)

def last(n):
    t.outlet('tea');t.counter()
    u=n/120
    for x,name in [(-4.66,'sau'),(-.04,'tu'),(4.37,'theo')]:
        star(name,x,0,-x*9,'smile happy laugh',n/30+x,u,gesture=.87,tilt=7*sin(n*.41+x)*step(n,55,79))
    star('ben',-2.51,3.82,17,'smile laugh',n/30,u,held='10 VĂN bro',look=24,
         down=21*(1-step(n,18,36)),tilt=4*sin(n*.38),chat=33<n<72)
    turn=step(n,68,95)
    star('jax',1.17,5.1,-48+52*turn,'wow' if n<75 else 'panic' if n<110 else 'sad',
         n/30,u,look=-19+21*step(n,59,86),down=9*(1-turn)+5*step(n,105,119),
         gesture=1.44*step(n,74,101),tilt=3*sin(.5*n)*(1-step(n,88,98)))
    a.duck(T(1.05,3.82,1.56)@Z(15*sin(.3*n)))

def draw(i,n,f):
    place,mode=episode52.setting(f)
    if i==2:a.pho(np.interp(n,[0,45,80,107,124],[0,44,78,104,110]))
    elif i==7:t.dinner(np.interp(n,[0,17,42,63,72,82],[792,817,855,867,910,947]))
    elif i==8:
        if n<43:t.dinner(f)
        else:point_to_kitchen(n)
    elif i==10:a.wash(np.interp(n,[0,30,31,58,88,112],[66,97,109,145,180,219]))
    elif i==13 and n>=61:
        time_passes(n);place='town'
    elif i==18:pen(n);place='town'
    elif i in (21,45):table_reaction(i,n)
    elif i==24:a.boba(np.interp(n,[0,24,49,81,111,112,141],[0,22,46,79,110,201,252]))
    elif i==25 and n<60:drink(n)
    elif i==29:place,mode=suspect(n)
    elif i==33:corner(n)
    elif i==50 and n<35:reveal(n)
    elif i==52:last(n)
    else:
        t.scene(f)
        return
    if place=='town':lights.street_background(i,mode=='night')
    lights.light_set(place,mode)

def materials(i):
    # Only change the existing fish's material, never replace the geometry.
    if i in (45,46,47):
        fish={id(pair) for name,pair in e.meshes.items() if name.startswith('kit05fish')}
        for k,(va,m,c,tex,kind,sh) in enumerate(e.queue):
            if id(va) in fish:
                e.queue[k]=(va,m,(1.28,.72,.22),tex,kind,sh)

def focus(im,distance,active):
    depth=.100033/(2.00067-2*np.frombuffer(e.zbuf.read(),np.float32).reshape(e.H,e.W)[::-1])
    far=np.clip((depth-distance-1.05)/2.7,0,1)
    far=cv2.GaussianBlur(far,(5,5),.82)*active
    defocus=cv2.GaussianBlur(im,(0,0),e.W/172)
    blend=far[:,:,None]
    return np.clip(im*(1.035*(1-blend))+defocus*(.82*blend),0,255).astype('uint8')

def frame(i,out):
    n=out-base['scenes'][i-1]['start']
    rows=CAM[i]
    j=max(k for k,r in enumerate(rows) if r[0]<=n)
    start,end=spans(i)[j]
    u=step(out,start,end-1)
    draw(i,n,TIMES[out])
    materials(i)
    _,x,y,z,w,yaw,el=rows[j]
    if i==18 and j==1:
        x=-.39+.23*u;z=.82+.9*u;y=3.33+1.13*step(n,14,34)
    if i==25 and j==3:x-=.45*u
    if i==29 and j==2:y-=.25*u
    if i==50 and j==0:z=.54-2.04*step(n,1,17)
    if i==50 and j==3:z=3*(TIMES[out]-5145)/90
    lens=.59 if w<4.5 else .78
    if i==13 and j==3:lens=.75
    if i!=21:w*=1-.064*u
    e.camera((x,y,z),w,yaw,el,0,lens)
    assert np.isfinite(e.VP).all()
    assert all(tex.startswith('face') for _,_,_,tex,k,_ in e.queue if k==3)
    im=e.render(water_height=-1.225 if any(r[4]==-4 for r in e.queue) else None)
    return focus(im,w/lens,.91 if w<5.6 else .43)
