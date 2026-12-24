"""Three stills for the owner. Deliberately incomplete episode adapter."""
from episodes.ep06 import sparrow,knee,sky,kit
from episodes.ep06v2_clock import *
from library.backlot import *
from episodes.sinkhole06 import bake,E,H,EXTENT
from math import atan2,degrees

def plaza():
    bake()
    sky()
    for i in range(-2,3):
        for j in range(-2,3):
            draw('plane',T(i*EXTENT,0,j*EXTENT)@X(-90)@T(0,0,-.5)@S(EXTENT,EXTENT,1),
                 'ffffff','paving' if i or j else 'sinkhole',0,False)

    for i in range(-3,4):
        x=i*6.9
        kit('building-a',T(-18,0,-x)@Y(90)@S(6.8,7+i%3,6.8))
        a=T(-13,0,-x)@Y(90)
        box(a@T(0,3,0),6.84,6,2,['ffc092','f69a76','f9d98c'][i%3])
        for j in (-1,0,1):
            box(a@T(j*2,2,1),1.85,3.64,.08,'1c3651')
            box(a@T(j*2,2.5,1.05),1.7,2.35,.03,'3e7589')
            box(a@T(j*2,1.94,1.09),1.7,.08,.03,'fff8d9')
        for j in range(12):
            c='fff7dc' if j%2 else ['ed474a','159d87','fc922e'][i%3]
            box(a@T((j-5.5)*.55,4.1,1.67)@X(22),.552,.18,1.6,c)
            box(a@T((j-5.5)*.55,3.68,2.38),.552,.34,.12,c)
        lit_sign(a@T(0,5.17,1.05),3.5,.87,['BLOOM','STUDIO','CAFE'][i%3],'25344c')
    for side in (1,):
        for j in range(-2,3):
            if j==0:continue
            x,z=side*(8.4+abs(j)*.72),j*5.5
            kit('tree_blocks',T(x,0,z)@S(4.25))
            box(T(x,.32,z),2.2,.64,2.2,'bd6d46')
            box(T(x,.72,z),2.36,.17,2.36,'ffd293')
            box(T(x,.86,z),2.03,.18,1.98,'589048')
            kit('building-a',T(18*side,0,z)@Y(-90*side)@S(6.5))
    for x in (-5.7,5.7):
        box(T(x,.34,-8.7),3.8,.68,1.7,'ffc798')
        for j in range(6):ball(T(x-1.45+.58*j,1,-8.7),1,1.3+.36*cos(j*6),1.3,'4bac56')
def sight(target,width):
    dist=math.hypot(H,E-target)
    camera((0,0,target),width,0,degrees(atan2(H,E-target)),0,width/dist)
    assert np.linalg.norm(engine.eye-[0,H,E])<.0001

def frame(f):
    assert f in (682,709,736),'Still tests only'
    plaza()
    if f==682:
        sight(1.11,6.65)
    elif f==709:
        m=knee(-1.56,-3.44,56,7)
        h=arm(m,-1,45,16)
        actor('j',m,'smile',sit=False,nod=4,turn=-4,arm_pose={0:h},arms=(0,20),kneel=T(-1.56,0,-3.44)@Y(56))
        cyl(h@T(-.08,-.77,.37)@Z(-37),.182,1.49,.162,'fffce1')
        kit('tree_blocks',T(-8,0,3.4)@S(4.65))
        box(T(-8,.36,3.4),2.55,.73,2.55,'e18954')
        for foot in (-.19,.19):
            ball(T(.15,.0,.14)@Y(-45)@T(.12,.001,foot),.24,.006,.104,'251a16')
        sparrow(T(.15,-.002,.14)@Y(-45),.15)
        for j,c in enumerate(['ffeebd','ff876a','8ad8ff','fffefa']):
            cyl(T(.78+j*.23,.053,-3.85+.095*sin(j*7))@Y(18+j*5)@X(90),.103,.63,.103,c)
        camera((0,1.04,-.67),8.93,85,13,0,.72)
    else:
        # Original Ziggy left leg, raised forward just before the second stomp.
        q=T(.94,2.,4.26)@Y(205)@X(-27)@T(0,-2,0)
        box(q@T(0,2.42,0),.989,4.04,.99,'ea3b4d')
        box(q@T(0,.2,.03),.995,.4,1.08,'fff8ee')
        # The second camera moves slightly to the outside to clear the pant cuff.
        box(q@T(0,.245,.397),1.002,.452,.827,'fffaf0')
        box(q@T(0,.049,.158),1.024,.102,1.346,'d9d6d3')
        for i in range(3):
            box(q@T(0,.485,.488+.098*i),.59,.032,.033,'d2c9bd')
        camera((-.05,.07,1.28),4.98,-14,55,0,.91)
    return render()
