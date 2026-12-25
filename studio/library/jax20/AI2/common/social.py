"""Inset portrait display. Its surface at z=0 is the contact plane."""
from .core import *

PHONE=cam((0,3.9,0),4.65,0,1,'Portrait insert. Keep the bezel, identity and footer.',.38)

def layout(f,hit,who,shift=0):
    # Local -Z face of the hand maps to world -Z. Move to the actual control.
    u=246+shift*phase(f,hit-18,hit-9)
    v=84+20*phase(f,hit-18,hit-9)
    x,y=(u-180)/100,3.9+(320-v)/100
    gap=.86*(1-phase(f,hit-8,hit)+phase(f,hit+2,hit+11))
    # Phone insert uses viewer-relative coordinates. Only the approaching arm enters.
    body=pose(who,x+1.36,1.99+gap,-90,'happy',(90,0),y=y-.58)
    body['m'][0,3]+=2.8*gap**2
    tip=palm(body,0,-.49,-.78,0)
    return dict(actor=body,button=(u,v,102,46),tip=tip,
                pixels=[180+100*tip[0],320-100*(tip[1]-3.9)],following=f>hit+1)

def touch(g,ui):
    # Tight phone POV. Only the finger and its trailing forearm enter the shot.
    tip=ui['tip']
    if tip[2]<.855:
        g.ball(T(*tip)@T(0,0,.11),.22,.24,.22,'ffd1ac')
        g.bar(tip+[0,0,.11],tip+[1.67,-1.16,.8],.206,'ffd1ac')

def phone(g,title,caption,f,ui=None,live='',reaction=False,group=(),alert='',icon='J',heart=None):
    # No nested media. Layer programmatic screen graphics on a single plane.
    g.box(T(0,3.9,-.16),3.85,6.68,.27,'101521')
    g.box(T(0,3.9,-.046),3.6,6.4,.055,'164056')
    g.box(T(0,1.35,-.32),.36,2.7,.22,ink)
    g.cyl(T(0,.08,-.4),2,.16,2,ink)
    def panel(x,y,w,h,s,b=ink,c=cream):
        g.plaque(T(x,y,-.008),w,h,s,b,c)
    panel(-1.47,6.22,.48,.48,icon,gold,ink)
    panel(-.61,6.2,1.16,.4,title)
    if live:
        panel(-1.2,6.83,1,.37,'LIVE',red)
        panel(.65,6.83,1.94,.36,'Host tools' if live=='host' else 'Watching')
    if ui is not None and live!='host':
        u,v,w,h=ui['button']
        g.plaque(T((u-180)/100,3.9+(320-v)/100,0),w/100,h/100,
                 'Following' if ui['following'] else '+ Follow',mint if ui['following'] else red)
        touch(g,ui)
    panel(0,5.48,3.54,.52,caption,'16655f')
    # Poster strip based on the participating roles, never the match screen.
    for i,(name,c) in enumerate(group):
        x=(i-(len(group)-1)/2)*min(1.3,3.28/max(1,len(group)))
        panel(x,4.47,.65,.61,name,c,'ffffff')
        dy=.36 if reaction or (i==0 and live) else 0
        panel(x,3.75-dy,.76,.3,'===',gold,ink)
    if heart:
        for branch in heart:
            for a,b in zip(branch,branch[1:]):
                g.bar(a,b,.078,ink)
    if live:
        panel(-.33,2.84,2.82,.4,alert or 'Jax   Scarves up!')
        panel(-.38,2.3,2.7,.43,'Liv   We are here!' if reaction else 'Team   Fan room')
        panel(-.62,1.27,2.18,.44,'Reply...' if live=='host' else 'Comment...')
        g.plaque(T(.54,1.27,0),.68,.44,'<3',red)
        panel(1.37,1.27,.79,.44,'Gift',red)
        if reaction:
            for i in range(3):
                panel(1.42,2.12+((f+i*15)%48)*.053,.52,.32,'<3' if i%2==0 else '===',red if i%2==0 else gold)
    else:
        panel(0,2.42,3.38,.5,alert or 'Watch again')
        panel(0,1.38,3.38,.39,'Save       Share       +')
