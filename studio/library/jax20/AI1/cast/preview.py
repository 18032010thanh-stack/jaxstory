"""One portrait camera per pair. The right riser opens the sleeve silhouettes."""
from engine import T,Y,Z,box,camera,cyl
from library.jax20 import actor
from ..common.stagecraft import label as sign

def compose(label, *, clean=False):
    label_id=label
    if label_id not in ('CAST1','CAST2'):raise ValueError(label_id)
    first=label_id=='CAST1'
    box(T(0,-.11,0),26,.22,24,'d0e1e4')
    box(T(0,5,-4.1),26,26,.3,'263753')
    for i in range(9):
        box(T(-6+i*1.5,5,-3.91),.03,23,.02,'384c66')
    for i in range(15):
        box(T(0,i,-3.9),22,.022,.02,'384c66')
    for s,code in zip((-1,1),('a','b') if first else ('lead_m','lead_f')):
        top=.92 if s<0 else 4.54
        x=s*2.26
        accent={'a':'41d896','b':'ffc44f','lead_m':'ff8359','lead_f':'bc9aff'}[code]
        if clean:
            # Three stacked layers. No coplanar caps or concentric walls.
            lower=top-.328
            cyl(T(x,lower/2,0),4.42,lower,4.42,'41536c')
            cyl(T(x,top-.31,0),4.42,.036,4.42,accent)
            cyl(T(x,top-.205,0),4.42,.174,4.42,'41536c')
            cyl(T(x,top-.059,0),4.42,.118,4.42,accent)
        else:
            cyl(T(x,top/2,0),4.42,top,4.42,'41536c')
            cyl(T(x,top-.059,0),4.43,.118,4.43,accent)
            cyl(T(x,top-.31,0),4.428,.036,4.428,accent)
        name={'a':'MIMI','b':'ZIGGY','lead_m':'LEAD M','lead_f':'LEAD F'}[code]
        sign(T(x,top-.68,2.19),name,2.12,.51,'263753',accent)
        root=T(x,top+3,0)@Y(-32*s)
        actor(code,root,'wow' if s>0 else 'smile',turn=15*s,nod=3,roll=4*s,
              arms=(11,23) if first else ((10,51) if s<0 else (44,12)),out=(5,4),sit=False)
    camera([0,5.42,0],10.17,0,4,lens=.64)
