"""Zero Budget. Real street photography and the small film-club floor set."""
from episodes.ep05_clock import *
from library.backlot import *

def downtown(f):
    skyline(I,True)
    wreck(I,f)
    traffic(I,f)
    if f>=10:
        b=boot(f)
        shoe(b)
        box(b@T(0,1.2,0),.992,1.64,.99,'212036')
    r=sin((f-45)*2.4)*max(0,1-abs(f-45)/12)
    camera((.15,1.33+.27*phase(f,0,36)+.12*r,-.3),6.26-.51*phase(f,0,56),0,-9.8,1.6*r,.797)
    return render()

def mimi(f):
    s=phase(f,57,91)
    k=sin(f*.43)*phase(f,72,109)
    m=T(CENTER*RATIO+.5,BASE+3.15-.12*(1-s)+.05*k,-.66*RATIO)
    actor('a',m,'laugh',sit=False,turn=-19*s,nod=24-11*s+4*k,arms=(65+45*s,56+25*k),out=(26,29))
    shoe(T(CENTER*RATIO,BASE+.051,-.66*RATIO))
    shoe(T(CENTER*RATIO+1,BASE+.051,-.66*RATIO))

def frame(f):
    if f<58:return downtown(f)
    u=phase(f,58,100)
    workshop()
    model(f)
    recorder()
    mimi(f)
    actor('j',T(-2.09,3.02,-3.79),'panic',sit=False,turn=23,nod=14-11*u,arms=(49,65))
    actor('b',T(3.08,3.03,-3.76),'laugh',sit=False,turn=-28,nod=12,arms=(95,39))
    camera((.42,.84+1.79*u,.09),3.56+6.33*u,-21,24-6*u,0,.84)
    return render()
