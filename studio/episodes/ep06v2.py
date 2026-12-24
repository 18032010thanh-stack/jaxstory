"""Three stills for the owner. Deliberately incomplete episode adapter."""
from episodes.ep06 import sparrow,work,sky,kit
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
        kit('building-a',T(i*6.9,0,-18)@S(6.8,7+i%3,6.8))
        kit('building-a',T(-16,0,6.9*i)@Y(90)@S(6.8,7+i%3,6.8))
        if i%2:
            kit('tree_blocks',T(-10,0,i*4.7)@S(4.25))

def sight(target,width):
    dist=math.hypot(H,E-target)
    camera((0,0,target),width,0,degrees(atan2(H,E-target)),0,width/dist)
    assert np.linalg.norm(engine.eye-[0,H,E])<.0001

def frame(f):
    assert f in (682,709,736),'Still tests only'
    plaza()
    if f==682:
        sight(.27,6.73)
    elif f==709:
        work(360,-1.23,-3.89,62,12,'smile','draw')
        sparrow(T(.15,.0,.14)@Y(-45),.15)
        for j,c in enumerate(['ffeebd','ff876a','8ad8ff','fffefa']):
            cyl(T(.78+j*.23,.053,-3.85+.095*sin(j*7))@Y(18+j*5)@X(90),.103,.63,.103,c)
        camera((0,1.19,-.06),8.62,76,18,0,.68)
    else:
        # Original Ziggy left leg, raised forward just before the second stomp.
        q=T(.51,2.,4.11)@Y(180)@X(-34)@T(0,-2,0)
        box(q@T(0,1.22,0),.989,1.64,.99,'ea3b4d')
        box(q@T(0,.2,.03),.995,.4,1.08,'fff8ee')
        sight(1.38,4.21)
    return render()
