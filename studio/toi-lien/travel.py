"""Full-body blocking, in world units. V1 faces on the original rigid R6 rig."""
from math import sin,cos,pi,hypot,atan2,degrees
import numpy as np
import engine as e
import art
from shorts import r6
from takes import T,Y,Z,X,S,step,prop
from story import SHOTS

poses={}
starts={s['name']:s['start'] for s in SHOTS}
def actor(name,f,x,z,heading,distance,effort,mood,look=0,gesture=0,bag=False,nod=0,bounce=0,wave=0):
    from feature_stage import backpack
    dad=name!='jax'
    legs,h,lift,swing,plant=r6.stride(distance,0,1.35 if effort>1 else 1.12,min(effort,1),dad)
    if name=='mom':
        # Keep the original mother's shoes on the same ground plane.
        h=r6.extent(legs[0])+.24*max(0,(h-r6.extent(legs[0],2,.54))/.24)
    beat=sin(f*.21)
    sway=swing*effort
    arms=(8+35*sway+gesture*79,8-35*sway+wave*118)
    p=r6.Pose(z,h+bounce,5*effort+3*beat+5*gesture,heading,
              (look+3*beat,nod+3*cos(.2*f)-4*effort,-4*sway-7*wave),arms,legs,
              4+7*effort+15*wave,x,lift,8*sway-11*gesture)
    m=r6.ground_limit(p.matrices(dad))
    poses[name]=(m,plant if bounce==0 else None)
    if wave:
        m['arm1']=m['arm1']@T(0,.58,0)@Z(20*wave*sin(f*.43))@T(0,-.58,0)
    if bag:backpack(m['body']@T(0,.04,-.91)@Y(180)@S(.94))
    tex=art.face('shut' if (f+13*dad)%86 in (42,43) else mood)
    for group,va,local,c,skin,kind,cast in r6.template(name):
        a=m[group]@local
        e.queue.append((va,a.astype('f').T.tobytes(),c,tex if kind==3 else skin,kind,cast))
    return m

def fixed(x,y,z,w,az=0,el=6):
    e.camera((x,y,z),w,az,el,0,lens=.78)

def route(name,f,a,b,start,end,face,**options):
    x,z=start; dx=end[0]-x;dz=end[1]-z
    h=hypot(dx,dz)
    # Cruise at constant speed between short acceleration and braking ramps.
    t=min(1,max(0,(f-a)/(b-a)))
    r=.14
    d=(t*t/(2*r) if t<r else 1-r-(1-t)**2/(2*r) if t>1-r else t-r/2)/(1-r)
    weight=min(1,t/r,(1-t)/r)
    heading=degrees(atan2(dx,dz))
    heading+=options.pop('turn',0)
    return actor(name,f,x+d*dx,z+d*dz,heading,h*d,weight,face,**options)

def gate(q,f,u,talk,cam):
    import town3 as t
    t.campus(True)
    k=f-starts['gate']
    talk('rosa',-5.5,-3.22,22,'smile',held='book')
    talk('ben',4.7,-3.5,-18,'happy',gesture=.55)
    leave=step(k,266,293)
    call=step(k,8,25)*(1-step(k,80,97))
    actor('mom',k,-2.18+leave*1.9,1+leave*2.4,45-24*leave,3.06*leave,
          sin(leave*pi),'laugh' if q in ('come','excuse') else 'happy',look=21, wave=call,
          gesture=.88*sin(pi*u) if q in ('come','excuse') else 0)
    if k<96:
        route('jax',k,0,89,(4.1,-5.3),(1.72,1.32),'happy',look=-24,bag=True,
              turn=-21*step(k,69,91),wave=.78*step(k,13,25)*(1-step(k,35,54)))
    else:
        actor('jax',k,1.72,1.32,-41,0,0,'wow' if q=='walkwhy' else 'smile',look=-22,
              gesture=.97*sin(pi*u) if q in ('why','walkwhy') else 0,bag=True,nod=8*sin(2*pi*u))
    if q=='gate':fixed(.46,3.92,-.54,11.83,12,1)
    elif q=='momwait':fixed(-.65,3.56,.75,9.92,-19,6)
    elif q=='why':cam(-.19,3.64,1.2,8.37,11,5)
    elif q=='walkwhy':cam(1.72,4.25,1.54,3.67,-32,5)
    elif q=='excuse':cam(-2.16,4.38,1.24,3.72,33,3)
    else:fixed(-.31,3.55,2.2,8.7,12,4)

def walk(q,f,u,cam,talk):
    import town3 as t
    import landmarks
    night=f>=starts['reverse']
    mood='night' if night else 'day'
    if q in ('shop','stall','pass'):
        veg=q=='shop'
        t.outlet('veg' if veg else 'bread')
        talk('sau' if veg else 'tu',.1,-1.45,-3,'smile wow',gesture=.89)
        k=f-starts['shop' if veg else 'stall']
        for name,delay,z in [('mom',0,1.75),('jax',15,3.35)]:
            route(name,k-delay,-20,56,(-8.7,z),(8.7,z),'happy',look=-16,bag=name=='jax')
        if veg:fixed(-.35,3.7,1.6,13.6,2,4)
        elif q=='stall':fixed(-1.55,3.83,1.2,12.36,-9,3)
        else:fixed(4.15,3.1,3,8.54,19,6)
        return 'shop',mood
    t.street();landmarks.street_background(1,night)
    if q in ('along','reverse','steps','cont'):
        # Let them travel through the frame. Feet, street markings and shop
        # fronts stay in view at both ends of the move.
        k=f-starts[q]
        a,b={'along':(-7,69),'reverse':(-7,57),'steps':(-5,46),'cont':(-6,66)}[q]
        for name,delay in [('mom',0),('jax',5)]:
            left=name=='mom'
            x=-2 if left else 2
            if q=='steps':
                src=(-5.2 if left else -1.2,-4.5 if left else -3.2)
                dst=(src[0]+6,src[1]+2.0)
            else:
                offset=-2.1 if q in ('along','cont') else 2.1
                src=(x+offset,-8.5+(not left)*.9)
                dst=(x-offset*.55,2+(not left)*.7)
            route(name,k-delay,a,b,src,dst,'happy' if q!='steps' else 'cool',
                  look=(26 if left else -26)*step(u,.26,.57),bag=not night and not left,
                  gesture=.71*sin(pi*u) if not left and q in ('cont','reverse') else 0)
        if q=='steps':fixed(.17,2.28,-2.8,10.89,8,9)
        else:fixed(0,3.36,1.9,9.94,9 if q!='reverse' else -11,4)
        return 'town',mood
    # Dialogue while walking. Alternating wide and side views, with the
    # camera covering only part of the distance between each pair of marks.
    k=f-starts['psst' if night else 'gossip']
    speed=.114
    z=-13.2+speed*k
    if z>5:z=5+(z-5)*.49
    aim=step(u,.04,.4)
    speaking=next(s['who'] for s in SHOTS if s['name']==q)
    for name,x,lead in [('mom',-1.88,0),('jax',1.88,.68)]:
        left=name=='mom'
        speaks=speaking==('Má' if left else 'Jax')
        face='laugh' if q in ('laugh','half') else 'wow' if q in ('which','paid','credit') else 'smile'
        if speaks and f%12<5:face='happy' if face=='laugh' else 'wow'
        actor(name,f,x,z+lead,4 if left else -4,z+13.2+lead,1,face,
              look=(1 if left else -1)*(14+27*aim),gesture=.92*sin(pi*u) if speaks else 0,
              bag=not night and not left,nod=9*sin(pi*u*2) if speaks else 0,
              bounce=.24*abs(sin(pi*u*3)) if q=='laugh' else 0)
    if q in ('laugh','debt'):
        cam(0,3.61,z+.5,9.42,15-26*u,5)
    elif q in ('which','psst','credit'):
        cam(-1.86,4.1,z+.25,4.4,31,3)
    else:cam(1.83,3.98,z+.79,4.92 if q=='gossip' else 3.95,-33,4)
    return 'town',mood

def doorway(q,f,u,cam):
    import town3 as t
    t.doorway()
    k=f-starts['home']
    for left,name in [(True,'mom'),(False,'jax')]:
        x=-2.05 if left else 2.05
        if q=='home':
            route(name,k,0 if left else 6,38 if left else 49,
                  (x*.63,-1.25),(x,4.08),'happy',bag=not left,
                  turn=(63 if left else -63)*step(k,28,50),look=16 if left else -16)
        else:
            speaks=next(s['who'] for s in SHOTS if s['name']==q)==('Má' if left else 'Jax')
            hand=sin(pi*u)
            face='smile' if left else 'wow'
            if q in ('soft','reveal') and not left:face='shut' if u<.44 else 'wink' if q=='reveal' else 'smile'
            elif speaks and f%13<6:face='laugh' if left else 'happy'
            actor(name,f,x,4.08,42 if left else -42,0,0,face,
                  look=(26+9*hand)*(1 if left else -1),gesture=hand*(1 if speaks else .15),
                  nod=19*hand if not left and q=='soft' else 7*sin(u*2*pi),
                  wave=.85*hand if q=='what' and not left else 0,bag=not left)
    if q=='home':fixed(.1,3.79,3.53,9.56,6,8)
    elif q in ('ask','what','soft','reveal'):cam(1.94,4.23,4.2,4.56 if q!='soft' else 3.1,-39,4)
    elif q in ('done','listen','recess'):cam(-1.93,4.28,4.24,4.35,38,3,0,.14)
    else:cam(0,3.56,4.07,8.48,8,6)
    return 'living','day'
