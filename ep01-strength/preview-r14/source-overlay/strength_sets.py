"""Source-native set coordinates, physically drawn rather than a full donor map."""
from strength_core import *
def room(n,xy,walls,palette):
    x,y=xy
    g=E(n,(x,y,0))
    B(n+' floor',(0,0,-.12),(28,30,.24),palette[0],g)
    B(n+' far wall',(0,13,6),(28,.24,12),walls,g)
    for sign in (-1,1):
        B(n+' side return '+str(sign),(sign*13.8,4.2,6),(.24,17.5,12),walls,g)
    B(n+' skirting',(0,12.83,.31),(27.9,.15,.49),'fffae7',g)
    B(n+' crown',(0,12.77,11.44),(27.8,.21,.25),'fff5df',g)
    for z in (-10,-8,-6,-4,-2,0,2,4,6,8,10,12):
        B(n+' floor soft grain seam '+str(z),(0,z,.001),(27.5,.018,.007),palette[1],g,0)
    light(n+' key',(-5,-6,14),g,(1,1,3),5100,8,(1,.92,.79))
    light(n+' fill',(8,5,10),g,(0,0,5),2300,7,(.80,.91,1))
    return g
def window(g,n,x,z,w,h,y=12.75):
    B(n+' frame',(x,y,z),(w,.22,h),'fff4df',g)
    for i in (-1,1):
        for j in (-1,1):
            B(n+' pane',(x+i*(w/4-.10),y-.125,z+j*(h/4-.10)),(w/2-.22,.08,h/2-.21),'a5d9e9',g)
    B(n+' deep sill',(x,y-.24,z-h/2),(w+.38,.55,.17),'faf0de',g)
def clock(g,x,z):
    n='Family red kitchen clock'
    p=(x,12.65,z)
    rod(n+' metal outer lip',p,(x,12.43,z),.75,'be3538',g,28)
    rod(n+' porcelain face',(x,12.42,z),(x,12.39,z),.66,'fff9e8',g,28)
    B(n+' hour',(x-.13,12.33,z+.11),(.34,.038,.075),'55484b',g).rotation_euler.y=-.46
    B(n+' minute',(x+.034,12.32,z+.19),(.05,.045,.45),'3d3941',g).rotation_euler.y=.14
def kitchen():
    K=room('Morning kitchen', (0,0),'ead996',('efebd6','e0d9ba'))
    # Actual painted ceiling replaces out-of-set gray; all production key/fill
    # in this set are below it so the house remains credible, not an open stage.
    B('Morning kitchen real matte ceiling',(0,0,11.91),(27.87,30.0,.18),'dbe3da',K,.02)
    key=b.data.objects['Morning kitchen key'];fill=b.data.objects['Morning kitchen fill']
    key.location=(1.4,-8.6,10.80);aim(key,(-2.05,-.55,4.2))
    key.data.energy=1550;key.data.size=8.0;key.data.color=(1.0,.94,.85)
    fill.location=(7.4,-1.6,9.1);aim(fill,(-2.1,.05,4.8))
    fill.data.energy=840;fill.data.size=6.5;fill.data.color=(.87,.92,1.0)
    for x in (-10,-6,-2,2,6,10):
        B('Kitchen blue shaker cabinet',(x,11.3,1.45),(3.8,2.9,2.9),'6fa6ba',K)
        B('Kitchen inset frame',(x,9.79,1.48),(3.37,.19,2.5),'83becf',K)
        B('Kitchen pull',(x+1.06,9.64,1.7),(.14,.16,.54),'465a64',K)
    B('Kitchen stone service counter',(0,11.06,3),(24.4,3.09,.24),'526b79',K)
    window(K,'Kitchen sunlight window',-6,7.0,7.0,4.0)
    clock(K,5.2,9.2)
    f=E('Actual two-door refrigerator',(2.592,.55,0),K)
    # Physically hollow larder facing -X, not opaque fake interior cube.
    B('Fridge ivory rear structural panel',(1.80,0,4.23),(.32,4.85,8.46),'e4edf1',f,.095)
    for y in (-2.31,2.31):
        B('Fridge ivory continuous side',(0,y,4.23),(3.92,.23,8.46),'e4edf1',f,.09)
    for z in (.16,8.28):
        B('Fridge ivory structural cap',(0,0,z),(3.92,4.66,.32),'e4edf1',f,.09)
    B('Fridge deeply shaded rear liner',(1.62,0,4.31),(.10,4.26,7.22),'acbbc1',f)
    for y in (-2.20,2.20):
        B('Fridge stiff jamb facing door',(-2.34,y,4.12),(1.03,.19,7.80),'edf5f3',f)
    for z in (1.1,2.9,4.1):
        B('Fridge empty blue glass shelf',(-.29,0,z),(3.57,4.10,.11),'86b1ba',f)
    B('Fridge real divider at freezer floor',(-.39,0,5.22),(3.81,4.20,.18),'e3edf1',f)
    dr=E('Fridge lower authentic hinge',(-2.79,2.20,0),f)
    B('Fridge lower heavy steel door',(0,-2.19,2.65),(.46,4.43,4.88),'fffbed',dr,.12)
    h=B('Fridge lower functional pull',(-1.30,-3.409,4.225),(.53,.25,1.25),'83969b',dr,.14)
    for z in (3.70,4.75):
        B('Fridge projecting grip attachment',(-.82,-3.409,z),(.55,.18,.17),'83969b',dr,.055)
    B('Fridge top freezer',(-2.80,0,6.75),(.45,4.45,3.19),'f9fbec',f,.12)
    B('Freezer brushed pull',(-3.51,-1.49,6.55),(.33,.28,1.03),'83969b',f,.13)
    t=text('Tiny family fridge magnet','♥',(-3.06,.5,4.17),.33,'b84544',f,rot=(pi/2,0,-pi/2))
    return K, f, dr, h
def close_upper_room(group,paint,underside=11.82,wall_paint=None):
    # True ceiling volume meeting the original 12m wall shell. No camera matte,
    # screen element or sky repaint. Place the original emitter inside the room.
    n=group.name
    B(n+' actual enclosing ceiling',(0,0,underside+.09),(27.88,30.0,.18),paint,group,.023)
    if underside>12:
        # Joined cavity band, not an unseen gap between base wall and roof.
        base=11.965;height=underside+.035-base;z=base+height*.5
        B(n+' joining upper far wall',(0,13,z),(28,.24,height),wall_paint,group,.015)
        for side in (-1,1):
            B(n+' joining upper side wall '+str(side),(side*13.8,4.2,z),(.24,17.5,height),wall_paint,group,.015)
    key=b.data.objects[n+' key']
    key.location.z=10.82
    aim(key,(1.0,1.0,3.9))
    key.data.energy=1880;key.data.size=7.3
    fill=b.data.objects[n+' fill']
    fill.data.energy=1010
    # Supports real cavity light while keeping the warmer original key.
def bath():
    G=room('Upstairs mint bathroom',(90,0),'a9d9bf',('eeeee4','d9e2db'))
    close_upper_room(G,'dce7df')
    for x in range(-12,13,2):
        for y in range(-10,13,2):
            if (x+y)//2%2==0:B('Bathroom porcelain check',(x,y,.012),(1.97,1.97,.021),'dce6df',G,.015)
    # The former full-height pedestal hid the interior pan INSIDE its solid
    # top. Expose the real authored pan under the four rim walls; no makeup,
    # dummy shadow or fake flat texture. Faucet/scale remain identical.
    B('Mint sink pedestal',(3.25,1.0,1.52),(4.18,4.13,3.04),'f8f7e9',G)
    for y in (-.82,2.82):B('Basin side strong lip',(3.25,y,3.42),(4.60,.70,.28),'fff8ef',G)
    for x in (1.25,5.20):B('Basin end stone lip',(x,1.0,3.42),(.62,3.19,.3),'fff8ef',G)
    B('Basin hollow actual pan',(3.25,1.0,3.12),(3.95,3.05,.20),'c3d3d2',G)
    for p,q in [((4.86,1,3.56),(4.86,1,4.20)),((4.86,1,4.20),(4.25,1,4.29)),((4.25,1,4.29),(4.05,1,4.13))]:
        rod('Tap chrome three-piece',p,q,.10,mat('b6ccca',.82,.35),G)
    B('Bathroom mirror silver back',(5.39,1.0,6.32),(.15,4.75,3.23),'c2ccd5',G)
    B('Bathroom mirror tinted face',(5.29,1.0,6.32),(.035,4.45,2.96),'a4c7c7',G,.012)
    B('Porcelain cistern',(8.6,5.3,1.92),(2.3,1.6,3.60),'fbf9ed',G)
    ell('Porcelain toilet foot',(8.6,4.1,.60),(.75,1.14,.58),'f2f0e6',G)
    ell('Porcelain bowl ring',(8.6,3.90,1.18),(1.23,1.4,.36),'fcf8f2',G)
    ell('Bowl top porcelain lowering',(8.6,3.90,1.46),(1.13,1.29,.12),'edf3f3',G)
    window(G,'Bath frosted sage window',-4,7.2,5.8,3.8)
    return G
def living():
    G=room('Family mint living room',(180,0),'b4d7bc',('ae6e46','a56742'))
    close_upper_room(G,'e8e5d6',13.14,'b4d7bc')
    window(G,'Living quartered airy window',-4.3,7.3,7,4.0)
    B('Living television oak credenza',(6,9.8,1.18),(7,2.4,2.35),'7e4f37',G)
    B('Living screen black edge',(6,9.85,3.85),(6.45,.28,3.74),'252932',G)
    B('Living television blue landscape',(6,9.66,3.83),(6.18,.03,3.44),'608dba',G)
    B('Tv landscape hill',(6,9.63,2.6),(6.05,.03,1.0),'58884b',G)
    B('Living rug cyan',(0,2.5,.038),(9,6.5,.057),'80b6bd',G)
    B('Living coffee table top',(-5.5,7.15,1.37),(4,2.0,.23),'a36e40',G)
    for x in (-7.10,-3.9):
        for y in (6.4,7.9):B('Living wooden leg',(x,y,.64),(.24,.24,1.28),'835032',G)
    B('Living pink sofa cushion',(-8,10.70,1.60),(5.45,2.45,.65),'d99ca8',G,.19)
    B('Living pink sofa back',(-8,11.65,2.43),(5.48,.65,1.8),'d88f9e',G,.19)
    return G
def park(art=1):
    G=E('Sunny Park frame-built entrance, pitch and pond',(275,0,0))
    B('Continuous physical clover ground',(0,0,-.20),(88,71,.4),'79a05f',G)
    for i in range(-4,5):
        B('Paved walk poured slab',(0,4*i,.013),(7.30,3.965,.025),'e6d9b5',G,.03)
    B('Road extension behind entrance',(0,19,-.025),(71,8,.05),'64717c',G)
    B('Road pale curb',(0,14.94,.16),(62,.36,.30),'ddd9bc',G)
    for x in (-7.5,7.5):
        B('Sunny park mortar column',(x,10,4.1),(3.04,2.58,8.2),'b68470',G)
        for r in range(15):
            for j in (-1,0,1):
                n=x+j*.97+(r%2)*.13
                B('Cut brick '+str(r),(n,8.68,.26+r*.54),(.91,.12,.49),('964b39','a85642','b36345')[(r+j)%3],G,.026)
        B('Pillar white coping',(x,10,8.32),(3.26,2.89,.28),'efe6ce',G)
    B('Sunny Park letterboard',(0,9.18,9.1),(13.5,.82,1.7),'254f43',G,.16)
    text('Physical Sunny Park type','SUNNY PARK',(0,8.74,9.08),1.04,'fff0aa',G)
    for x in range(-27,28):
        if -9<=x<=9:continue
        B('Pale picket',(x,10.77,1.02),(.17,.14,2.17),'f2f0da',G,.035)
    for x in (-19.3,19.3):
        for z in (.55,1.55):B('Fence continuous back rail',(x,10.86,z),(18.95,.17,.13),'e4dfc7',G)
    B('Playground warm depth bed',(9,-1,.02),(10.12,12.7,.11),'d88952',G)
    for x in (7,11):
        rod('Slide colored upright',(x,1,.13),(x,1,5.10),.18,'4a8db0',G)
    B('Playground red canopy',(9,1.0,5.33),(4.9,3.0,.24),'b94c4b',G)
    B('Yellow slide actual slope',(9,-.8,2.45),(1.88,6.8,.28),'e8b448',G).rotation_euler.x=.68
    for i in range(9):
        rod('Playground rainbow rung',(7,1.15,.47+i*.46),(11,1.15,.47+i*.46),.071,('639bb4','eea955','c66166')[i%3],G)
    for x,y in [(7,-4),(7.4,-4.3),(8.75,-4.8),(8,-5.2),(10,-4.8),(-9,-6),(16,5),(-17,10),(21,8)]:
        ell('Broadleaf shrub',(x,y,.95),(1.48,1.15,1.18),('5b9451' if (int(x+y)%2) else '69a953'),G,8,4)
    for x in (-8,-4):
        rod('Soccer goal upright',(x,5,.12),(x,5,3.55),.10,'eff4ed',G)
    rod('Soccer goal top',(-8,5,3.55),(-4,5,3.55),.107,'edf2ef',G)
    for i in range(9):
        rod('Soccer actual net thread',(-8+.5*i,5,3.55),(-8+.5*i,6.3,0),.018,'d5dfd1',G,6)
    for j in range(7):
        q=j/6
        rod('Soccer horizontal net',(-8,5+1.3*q,3.55*(1-q)),(-4,5+1.3*q,3.55*(1-q)),.018,'d5dfd1',G,6)
    for x,y in [(-18,14),(-13,17),(12,19),(20,15),(-26,8),(20,-8),(-13,-15),(21,-12),(-26,-17),(33,2)]:
        rod('Pony oak trunk',(x,y,0),(x,y,6.1),.31,'6b5440',G,9)
        for i in range(4):
            a=i*tau/4
            ell('Pony uneven tree crown',(x+1.35*cos(a),y+1.35*sin(a),5.5+(i%2)*.9),(2.25,1.94,2.4),('65985a','74a558','83af63','5f935b')[i],G,10,5)
    for x,y,h in [(-16,23,5.1),(15,24,6),(25,21,4.6)]:
        B('Self-built neighborhood facade',(x,y,h/2),(7.2,5.3,h),'829eb0',G)
        B('Neighborhood slate header',(x,y,h),(7.6,5.7,.42),'57677b',G)
        for xx in (x-1.8,x+1.8):
            B('Neighbor inset framed window',(xx,y-2.7,3.05),(1.19,.2,1.56),'f8dc85',G)
    for x in (-3.6,3.6):
        B('Bench dark cast iron foot',(x,-11.0,.55),(.28,1.88,1.11),'364352',G)
        B('Bench dark cast iron vertical',(x,-10.1,1.68),(.26,.28,2.4),'364352',G)
    for i in range(4):
        B('Bench solid cedar seat',(0,-11.92+i*.48,1.17),(8.6,.39,.15),'a87749',G)
        B('Bench cedar back',(0,-10.32,1.51+i*.38),(8.6,.13,.31),'b8814e',G)
    pond=E('Private physical pond',(-14,-7,0),G)
    ell('Pond blue planform',(0,0,.028),(6.05,4.22,.078),'61a5aa',pond,40,8)
    for i in range(25):
        a=tau*i/25
        ell('Pond defined stone coping',(6.03*cos(a),4.24*sin(a),.18),(.55,.50,.29),('6c7b78','89918b','a19c86')[i%3],pond,8,4)
    for i in range(8):
        x=-4+i*1.17;y=.4+sin(i)
        ell('Pond readable highlight',(x,y,.112),(.52,.028,.012),'a9d9d2',pond)
    sun=b.data.lights.new('Soft park daylight','SUN');sun.energy=2.4;sun.angle=rad(14);sun.color=(1,.93,.81)
    o=b.data.objects.new('Soft park daylight',sun);S.collection.objects.link(o);o.rotation_euler=tuple(map(rad,(27,-35,-25)))
    o['park_sun']=True
    light('Park close bounce',(-2,-9,14),G,(0,-3,4),4200,11,(.82,.91,1))
    return G,pond
def placard():
    R=E('One physical reversible family placard')
    B('Pine sign handle',(0,0,1.49),(.20,.22,3.29),'8c5528',R,.06)
    B('Two-sided ivory sign plate',(0,0,3.33),(4.64,.17,1.68),'a4d1db',R)
    text('Visible BACK OFF','BACK OFF!', (0,-.11,3.33),.73,'a6222b',R)
    text('Reverse help','HELP!', (0,.11,3.33),.94,'9e1c26',R,rot=(pi/2,0,pi))
    return R
def truck(g,banana_filepath):
    T=E('Banana vendor truck',(0,0,0),g)
    B('Vehicle chassis',(0,0,1.5),(5.20,10.5,.53),'48555a',T)
    B('Truck vendor yellow cargo box',(0,.80,3.58),(5.1,6.6,3.5),'efbb4a',T,.24)
    B('Truck vintage deep yellow cab',(0,-3.56,2.69),(4.73,3.09,2.36),'e8a63e',T,.30)
    B('Lift-up vendor front headboard',(0,-3.4,5.8),(4.65,.46,.82),'f7cf60',T,.16)
    B('Truck muted blue front windshield',(0,-5.14,3.47),(3.73,.07,1.03),'719cac',T,.14)
    B('Truck trim and bumper at nose',(0,-5.41,1.91),(4.78,.37,.49),'718588',T,.12)
    for x in (-1.68,1.68):
        B('Truck paired pale lens',(x,-5.25,2.49),(.52,.14,.32),'fbf5c8',T)
    for x in (-2.35,2.35):
        for y in (-3.31,3.29):
            sg=1 if x>0 else -1
            rod('Dark tire',(x-sg*.20,y,1.10),(x+sg*.41,y,1.10),1.10,'2b3036',T,24)
            rod('Metal wheel hub',(x+sg*.42,y,1.10),(x+sg*.49,y,1.10),.54,'8e9da1',T,20)
    B('Vendor open amber awning',(-2.7,.25,5.06),(1.23,4.90,.14),'f7d97b',T)
    B('Vendor window cavity',(-2.60,.28,3.90),(.105,4.75,1.67),'96704a',T)
    text('Physical banana truck livery', 'BANANA TRUCK',(-2.66,.6,4.52),.46,'fff1b3',T,rot=(pi/2,0,-pi/2))
    decal=import_model(banana_filepath,'Banana roof topper asset',T,2.63,'efc84e')
    decal.location=(0,.38,6.13);decal.rotation_euler.z=pi/2
    return T
