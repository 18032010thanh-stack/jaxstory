"""Static location atlas. One entry per standalone, vertical still."""
from benmay import *
from diem_assets import kit,sofa,rug
import json
shots=[]
def floor(m,x,y,z,w,d,c):
    box(m@T(x,y-.1,z),w,.2,d,c,'',-1,False)
def panel(m,w,h,c):
    box(m,w,h,.4,c,'',-5)
def table(m,w=4,h=2.5,d=2.5):
    b(m,0,h-.1,0,w,.2,d,'fff1df','oak')
    for x in (-1,1):
        for z in (-1,1):b(m,x*(w/2-.2),h/2-.12,z*(d/2-.2),.18,h-.19,.18,dark)
def lamp(x,z):
    cyl(T(x,8.25,z),.065,2.5,.065,dark)
    cyl(T(x,7,z),1.72,.7,1.72,'e47e27')
    cyl(T(x,6.62,z),1.55,.11,1.55,'fff6b5')
def window(q):
    b(q,0,0,0,4.3,4.8,.27,'fdf1cf')
    b(q,0,0,.16,4,4.5,.1,'77c9ed')
    b(q,0,-1.61,.23,4,.96,.08,'4da788')
    for x in (-1.75,0,1.75):b(q,x,0,.29,.12,4.53,.11,white)
    b(q,0,.67,.29,4,.13,.16,white)
    b(q,0,-2.38,.42,4.6,.22,.92,white)
def room(wall,trim,wood=False):
    if wood:
        for i in range(15):b(I,0,-.11,-5+i*1.5,24,.22,1.49,'fce2bb','oak')
    else: floor(I,0,0,5,24,23,'ecd3b6')
    panel(T(0,5,-5),24,10,wall)
    for s in (-1,1):
        q=T(s*11,0,0)@Y(-s*90)
        panel(q@T(0,5,0),27,10,wall)
        b(q,0,1,.27,26,2,.25,trim)
        b(q,0,2.08,.4,26,.18,.26,white)
        for z in (0,6):window(q@T(z*s,5,.33))
    b(I,0,1,-4.68,22,2,.28,trim)
    b(I,0,2,-4.47,22,.17,.24,white)
    box(T(0,10,3),24,.23,20,'fff4de','',0,False)
    for x in (-7,0,7):b(I,x,9.6,3,.32,.44,18,'894b37')
    for x in (-3.9,3.9):lamp(x,1.4)
def shelves(x,books=True):
    q=T(x,0,-3.62)
    for s in (-1,1):b(q,s*2,3,0,.17,6,1.45,'b57649')
    for k in range(5):
        b(q,0,.45+1.36*k,0,4.15,.14,1.47,'ffd19c','oak')
        if k==4:break
        if books:
            for j in range(12):
                h=rng.uniform(.72,1.2)
                b(q,(j-5.5)*.30,.52+1.36*k+h/2,0,.26,h,.86,rng.choice(['de5342','fff6d5','eb9a20','44739a','338d73']))
        else:
            for j in range(4):kit('bowl',q@T(j-1.5,.53+1.36*k,0)@S(1.6))
