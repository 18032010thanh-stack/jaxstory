"""Creator club access gate. Anchor the hinge and both supports as a unit."""
from library.street import sign
from stage import *
POST=-3.68

def barrier(m,degrees,press=0,opened=False,button_only=False,goal=100):
    pole=m@T(POST,1.82,2.68)
    light='16ba79' if opened else 'd62c3c'
    for s in [-1,1]:
        q=m@T(s*3.68,0,2.68)
        box(q@T(0,1.23,0),.64,2.46,.78,'202943')
        box(q@T(0,.16,0),1,.32,1.02,'14223b')
        for y in [.57,2.26]:box(q@T(0,y,0),.66,.14,.81,light,'',1)
    box(m@T(POST,1.22,3.78),.84,2.44,1.13,'2d3e58')
    cyl(m@T(POST,2.48,3.78),.89,.16,.89,'ffbc47')
    cyl(m@T(POST,2.62-.084*press,3.78),.72,.33,.72,light)
    if button_only:return  # Button insert, shoot from immediately inside the gate
    mech=pole@Z(degrees)
    bar=mech@T(3.68,0,0)
    box(bar,7.36,.46,.31,'fdf4dd')
    for s in (-1,1):
        for x in (-3.28,-2.54,2.54,3.28):
            box(bar@T(x,0,s*.16)@Z(25),.42,.492,.018,light)
        plate=bar@T(0,0,.18*s)@Y(90-90*s)
        box(plate,4.62,1.18,.115,'fff7e1')
        flat(plate@T(0,0,.061),4.49,1.04,sign('WELCOME!' if opened else f'{goal:,}+ SUBS ONLY',light,'ffffff'))
    cyl(pole@X(90),.85,.98,.85,'ffce41')
