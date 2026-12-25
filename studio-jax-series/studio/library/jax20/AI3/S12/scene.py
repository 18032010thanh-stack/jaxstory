"""A horizontal pinhole with a separate forward-tilted monitor."""
from ..common.stagecraft import *

def signal(f):
    blink=any(a<=f<a+5 for a in (128,146,164,182))
    feed=('eye' if 103<=f<198 else 'nose' if 410<=f<482 else
          'dark' if 849<=f<869 else 'paw' if f>=869 else 'hall')
    return feed,blink

def pads(g,m):
    g.orb(m,.78,.58,.17,'fa88a5')
    for i in range(4):
        g.orb(m@T((i-1.5)*.29,.33+.16*sin(pi*i/3),.04),.219,.27,.15,'ffabc1')

def display(g,m,feed,blink):
    g.box(m,2.75,1.77,.18,INK,'monitor.back')
    q=m@T(0,0,.104)
    g.box(q,2.54,1.52,.035,{'eye':'ffcfb1','hall':'9cd8ee','nose':'ffba9c','paw':'fff6dd','dark':'181626'}[feed])
    if feed=='eye':
        g.box(q@T(0,0,.03),2.39,1.43,.019,'ee5964')
        if blink:g.box(q@T(0,0,.053),1.6,.09,.018,INK)
        else:
            g.orb(q@T(0,0,.06),1.84,1.19,.048,MILK)
            g.orb(q@T(.04,0,.095),.94,1.09,.05,'432339')
            g.orb(q@T(-.12,.21,.127),.26,.26,.025,'ffffff')
            g.orb(q@T(.2,-.23,.126),.1,.1,.023,SKY)
    if feed=='hall':
        for s in (-1,1):
            for a in (-1,1):g.rod(pos(q,s*1.18,a*.69,.04),pos(q,s*.31,a*.25,.04),.019,MILK)
            g.box(q@T(.79*s,-.1,.04),.27,.82,.018,TEAL)
        g.box(q@T(0,0,.04),.62,.5,.023,INK)
    if feed=='nose':
        g.orb(q@T(0,0,.057),2.29,1.43,.076,'ff9c80')
        for s in (-1,1):g.orb(q@T(s*.44,-.31,.104),.39,.24,.022,'893f4b')
    if feed=='paw':pads(g,q@T(0,-.21-.44*phase(g.f,934,959),.06)@S(1.61))
    g.mark('image',pos(q,0,0,.16))

def gift(g,m,feed,blink):
    f=g.f
    c='36bfb2'
    g.box(m@T(0,.08,0),2.86,.16,2.06,c)
    g.box(m@T(0,1,-.98),2.86,2,.1,TEAL)
    g.box(m@T(1.38,1,0),.1,2,2,c)
    for s in (-1,1):
        g.box(m@T(-1.38,1,.68*s),.1,2,.65,c)
    for y,h in ((.46,.92),(1.79,.42)):g.box(m@T(-1.38,y,0),.1,h,.72,c)
    eye=m@T(-1.448,1.25,0)@Y(-90)
    g.ring(eye@X(90),.392,.094,GOLD)
    g.drum(eye@X(90),.64,.04,.64,INK)
    g.orb(eye@T(0,.04,.021),.31,.29,.06,'4268b2')
    g.orb(eye@T(-.09,.115,.052),.083,.083,.028,MILK)
    g.box(m@T(-.78,1.25,0),.55,.64,.72,INK)
    g.drum(m@T(-1.21,1.25,0)@Z(90),.49,.44,.49,'495473')
    for a,b in zip([(-.51,1.25,0),(.47,.49,.45),(1.12,.52,.45),(1.12,2,.07)],
                   [(.47,.49,.45),(1.12,.52,.45),(1.12,2,.07),(.74,2.23,.05)]):
        g.rod(pos(m,*a),pos(m,*b),.055,GOLD)
    opening=phase(f,488,529)-phase(f,593,620)
    door=m@T(1.4,0,1)@Y(101*opening)@T(-1.4,1,0)
    g.box(door,2.81,2,.094,c,'flap')
    g.box(door@T(.57,0,.054),.22,2,.04,GOLD)
    g.text(door@T(-.28,.01,.067),1.51,.63,'BEN',MILK,INK)
    g.box(m@T(0,2,0),2.91,.13,2.14,TEAL)
    if f<67:
        for s in [-1,1]:g.orb(m@T(.57+.23*s,2.15,.68)@Z(s*24),.58,.24,.27,GOLD)
    else:
        for s in [-1,1]:g.box(m@T(1.65,.05,.46*s)@Y(s*45),.65,.058,.2,GOLD)
    # Bottom hinge is fixed on the front edge. Normal points up and toward Mimi.
    screen=m@T(0,2.1,.78)@Y(15)@X(-39)@T(0,.885,0)
    display(g,screen,feed,blink)
    g.state.update(lens=pos(eye),door=opening,handle=pos(door,-1.26,0,.074),screen=pos(screen))
    g.mark('port_rim',pos(eye,.375,0,.05))
    g.mark('name',pos(door,-.28,0,.09))

def build(f):
    g=Set(f)
    feed,blink=signal(f)
    g.state.update(feed=feed,blink=blink)
    home=f>=810
    if home:
        room(g,'ffe5ca','be725d')
        g.asset('chairDesk',T(-4,0,-3)@S(5))
        g.asset('pottedPlant',T(2,0,-4)@S(4))
        g.drum((0,.022,0),8,.04,6,'f4be75')
    else:
        workshop(g)
        bench(g,.96,2.7,0,5.94,2.9,TEAL)
        g.box((5.77,1.44,1),2.36,2.88,3,TEAL,'cabinet')
        g.box((5.77,2.98,1),2.46,.2,3.1,MILK)
        for i in range(3):g.drum((2.31+i*.43,2.92,.5),.36,.44,.36,[RED,TEAL,GOLD][i])
    base=T(1.1*(1-phase(f,46,92)),.05+1.38*(1-phase(f,810,842)) if home else 2.7,0)
    gift(g,base,feed,blink)
    lens=g.state['lens']
    if home:
        g.person('ben','k',(2.96,-.62),-66,'wow' if f>863 else 'smile',lens,{-1:pos(base,1,1,0)} if f<842 else {},lean=11)
        g.orb((-3.26,.79,.1),2.28,1.52,1.31,'d88344')
        g.orb((-2.38,1.26,.06),1.38,1.27,1.17,'f7af63')
        for s in (-1,1):
            g.box(T(-2.51,1.79,s*.34)@X(45),.38,.54,.54,'ef9b60')
            g.orb((-1.82,1.37,s*.29),.135,.17,.12,INK)
        paw=track(f,(810,(-2.3,.3,.53)),(848,(-1.8,1.26,.03)),(869,(-1.62,1.3,0)),(933,(-1.62,1.3,0)),(959,(-1.93,.76,.24)))
        g.rod((-2.73,.54,.55),paw,.28,'ffbf79')
        g.orb(paw,.34,1.06,.94,MILK)
        pads(g,T(*paw)@Y(90)@T(0,-.1,.15)@S(.73))
        return g
    if f<70:
        push(g,'a',2.23,-1.93,(3.24,-1.59),-29,lens,load=22,lean=6,brace=35)
    else:
        feet=track(f,(70,(3.24,-1.59)),(270,(3.3,-2.36)),(367,(1.83,-2.33)),
                   (480,(1.83,-2.33)),(519,(3.18,1.86)),(621,(2.82,1.98)))
        if 495<=f<=594:
            feet=mix(feet,stand(g.state['handle'],-107),phase(f,495,516)-phase(f,581,594))
        g.person('jax','j',feet,-30 if f<486 else -107,'sad' if f<428 else 'laugh' if f<477 else 'smile',
                 g.state['handle'] if 480<=f<610 else g.state['screen'],{1:g.state['handle']} if 485<=f<590 else {},step=walk(f,480,519))
    if f<306:
        bend=phase(f,61,103)-phase(f,198,225)
        # The red spectacle centre, not the nose, meets the port.
        feet=(-3.16-1.49*bend,-.294)
        if f<84:feet=stand(pos(base,-1.4,.88,.6),90,-1,along=.48) if f<48 else mix(stand(pos(base,-1.4,.88,.6),90,-1,along=.48),feet,phase(f,48,84))
        g.person('ziggy','b',feet,90,'shut' if blink else 'wow' if f>100 else 'cool',
                 (lens[0],lens[1],-.294) if f<223 else (1.9,4.6,2.7),{-1:pos(base,-1.4,.88,.6)} if f<101 else {},
                 lean=30.8*bend,nod=-30.8*bend if f<212 else None)
        g.mark('reader',pos(g.people['ziggy']['h'],.294,.12,.62))
        g.state['red_lens']=pos(g.people['ziggy']['h'],-.294,-.043,.72)

        if f>=70:
            feet=track(f,(70,(2.24,-4)),(118,(2.71,2.19)),(173,(3.11,3.06)),(212,(-2.51,2.22)),(270,(-1.88,2.61)))
            if 198<=f<=215:
                shoulder=pos(g.people['ziggy']['m'],-1.5,.58,0)
                feet=mix(feet,stand(shoulder,-156),phase(f,198,202)-phase(f,212,215))
            g.person('mimi','a',feet,-112 if f<188 else -156,'panic' if 145<f<232 else 'wow',
                     g.state['screen'] if f<186 or 224<f<266 else (-4,3.8,0),
                     {1:pos(g.people['ziggy']['m'],-1.5,.58,0)} if 191<=f<218 else {},step=walk(f,175,212))
            g.mark('mimi',pos(g.people['mimi']['h'],0,0,.73))
    elif f<810:
        bend=phase(f,370,410)-phase(f,482,509)
        feet=track(f,(306,(-8,-3)),(359,(-3.08,0)),(410,(-4.55,0)),(481,(-4.55,0)),(531,(-2.94,2.45)))
        g.person('ben','k',feet,90 if f<495 else 123,'smile' if f<434 else 'happy',lens if f>=379 else g.state['screen'],
                 {-1:(-2.36,4.52,.15)} if 350<=f<376 else {},lean=30.8*bend,step=walk(f,306,359))
        if 350<=f<376:
            tip=pos(g.people['ben']['h'],0,-.04,.79)
            g.rod(g.people['ben']['tips'][0],tip,.084,'ffd1ac')
        if 350<=f<484:g.orb(g.people['ben']['h']@T(0,-.04,.71),.24,.19,.21,'ffa186')
    if 600<=f<694:
        g.box((.25,3.93,2.58),1.52,2.55,.14,INK)
        g.text(T(.25,3.94,2.66),1.33,.51,'GUESS + DIY',TEAL)
        g.rod((.25,2.71,2.58),(.25,0,2.58),.086,INK)
    if 694<=f<810:
        insert(g,'GUESS 02',780,'viewer','fan2')
        if f<763:
            z=8.26+.25*(1-phase(f,697,743))
            for s in (-1,1):g.ring(T(s*.32,4.16,z)@X(90),.28,.06,INK,18)
            g.box((0,4.16,z),.19,.05,.05,INK)
    return g

def compose(frame,camera_id):
    finish(build(frame),__file__,camera_id)
