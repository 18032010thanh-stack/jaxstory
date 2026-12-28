"""Named JAX placements. World coordinates in studs, +Z faces the camera."""
from engine import T,Y,lighting


class Anchors:
    def __init__(self, **points):
        self.points={}
        for name,p in points.items():self.add(name,*p)
    def add(self,name,x,y,z,yaw=0):
        if name in self.points:raise ValueError(name)
        self.points[name]=(x,y,z,yaw)
    def at(self,name):
        x,y,z,a=self.points[name]
        return T(x,y,z)@Y(a)
    def actor(self,mark,name,mood,**kw):
        x,y,z,a=self.points[mark]
        from score_action import star
        return star(name,x,z,a,mood,.71,0,base=y,**kw)
    def prop(self,mark,asset,**options):
        from props_cc import place
        place(asset,self.at(mark),**options)
    def lamp(self,name,radius,energy):
        return self.points[name][:3],radius,energy

town=Anchors(kiosk=(7.2,.225,-8.8,-72),vendor=(8.81,.225,-9.33,-62),
    shopper=(3.99,0,-7.74,103),buyer=(4.74,0,-4.61,132),
    neighbour=(-6.0,0,-16.2,49),crossing=(-.74,0,-13.08,-74),
    shopfront=(8.74,.225,2.1,-60),walker=(-8.57,.225,-1.72,123),
    taxi=(-4.23,0,-6.84,12),van=(3.11,0,-26,175),
    pier=(1.4,.30,16,-25),pier_friend=(-1.52,.44,16.77,61),
    gate_left=(-4.7,7.1,15.8),gate_right=(4.7,7.1,15.8),fruit_light=(6,5,-8.8))
home=Anchors(reading_lamp=(5.25,2.19,1.16,-90),study_lamp=(1.4,2.55,2.5,-90),sofa=(0,0,-2.59),bed=(0,1.75,-1.95),desk=(0,2.55,2.48),
    left=(-2.42,.055,1.37,38),right=(2.21,.055,.93,-41),
    dining_left=(-3.4,0,-.24,35),dining_right=(3.4,0,-.24,-31),
    dining_middle=(0,0,-.24,0),table=(0,2.55,2.32),door=(-2.86,3.86,-1.91,-82),
    pendant_l=(-5.5,7.58,-2.7),pendant_r=(5.5,7.58,-2.7),
    window=(-10,5,3),bounce=(0,6.9,3.72),reading=(5.25,3.8,1.16))
for side in [-1,1]:
    for z in (-35,-15,5):town.add(f'post{side}/{z}',side*7.24,9.47,z)
    for z in (-43,-26,-10,6):town.add(f'shop{side}/{z}',side*9.6,4.1,z)
    for z in (23,32,41):town.add(f'bridge{side}/{z}',side*3.64,3.7,z)

def light_set(place,mode):
    night=mode=='night'
    if place not in ('town','living','dining','study'):raise ValueError(place)
    if place=='town':
        lamps=[]
        if night:
            for name in town.points:
                if name.startswith('post'):lamps.append(town.lamp(name,16,(274,158,64)))
                elif name.startswith('shop') and "/" in name:lamps.append(town.lamp(name,11,(99,53,22)))
                elif name.startswith('bridge'):lamps.append(town.lamp(name,7,(32,14,4)))
            lamps.extend(town.lamp(k,13,(205,87,28)) for k in ('gate_left','gate_right','fruit_light'))
    else:
        lamps=[home.lamp(k,14,(76,42,18) if night else (25,16,9)) for k in ('pendant_l','pendant_r')]
        if night:
            lamps.append(home.lamp('bounce',13,(40,27,20) if place=='living' else (54,37,26)))
            if place=='living':lamps.append(home.lamp('reading',9,(37,20,9)))
        else:lamps.append(home.lamp('window',22,(100,117,136)))
    if place=='town' and night:assert len(lamps)==23
    lighting(mode,lamps)
    return len(lamps)

def vehicle(q,paint):
    from engine import box,cyl,Z
    def part(x,y,z,w,h,d,c):
        box(q@T(x,y,z),w,h,d,c)
    part(0,1.17,0,3.9,1.14,7.14,paint)
    part(0,2.15,-.38,3.5,1.41,4.64,'244461')
    part(0,2.93,-.38,3.66,.21,4.77,'fff1d1')
    for s in (-1,1):
        for z in (-2.56,-.34,1.81):part(s*1.75,2.23,z,.15,1.37,.15,paint)
        for z in (-2.24,2.24):
            wheel=q@T(1.86*s,.67,z)@Z(90)
            cyl(wheel,1.34,.44,1.34,'212636')
            cyl(wheel,.74,.47,.74,'a7b2bb')
        part(1.21*s,1.31,3.58,.91,.42,.12,'fff4b0')
        part(1.44*s,1.21,-3.59,.61,.39,.12,'ff482a')
        part(2*s,2.07,1.36,.49,.28,.34,paint)
    part(0,.72,3.6,3.77,.22,.18,'35424a')
    part(0,1.2,3.59,1.32,.39,.12,'243240')

def populate():
    vehicle(town.at('taxi'),'ffaf22')
    vehicle(town.at('van'),'168e94')
    for mark,name,mood,opts in [
        ('vendor','mom','happy',dict(gesture=.62)),('shopper','sau','smile',dict(held='tea')),
        ('buyer','tu','wow',dict(look=-20)),('neighbour','dad','smile',dict(walk=.75)),
        ('crossing','theo','cool',dict(walk=.6)),('walker','rosa','smile',dict(held='book')),
        ('shopfront','remy','happy',dict(held='bread')),('pier','jax','happy',dict(look=-27)),
        ('pier_friend','ben','smile',dict(gesture=.51))]:
        town.actor(mark,name,mood,scale=.78,**opts)
