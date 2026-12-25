"""Only the live camera carries the channel bug. Give Ben a single readable line."""
from episodes.ep07 import *
from library.subscribe import bottom_prompt

def finish(im,f):
    if LOAD<=f<REVEAL:
        return bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    x=Image.fromarray(im)
    p=ImageDraw.Draw(x)
    def pill(y,label,size=59,bg='#fffaec',ink='#192332',center=540):
        w=p.textlength(label,font=font(size))*.5+42
        p.rounded_rectangle((center-w,y-size,center+w,y+size),size*.67,bg)
        p.text((center,y-3),label,font=font(size),anchor='mm',fill=ink)
    if 320<=f<365 or 420<=f<560 or 655<=f<750 or f>=910:
        pill(165,'LIVE',48,'#f22246','white',151)
        p.text((283,158),'JAX   /   LUNCH',font=font(48),fill='white',anchor='lm',stroke_width=3,stroke_fill='#23263d')
    if 78<=f<120:pill(1498,'0 subs? No seat!',67,'#d81938','white')
    if 270<=f<297:pill(1470,'Ben  •  At home',53)
    if 320<=f<365:
        pill(1470,'Ben    I eat alone too.',65)
    if 438<=f<519:pill(1470,'Ben, sit with me!',64,'#0f547b','white')
    if 655<=f<702:
        pill(1460,'Ben    I’m back!',68)
        pill(298,'TUESDAY',42)
    if 702<=f<750:
        pill(1340,'Lily    Room for me?',60)
        pill(1490,'Kai    Me too!',60)
        pill(298,'WEDNESDAY',42)
    if 856<=f<910:pill(1492,'You can sit here!',66,'#0f547b','white')
    if f>=910:
        pill(1390,'We saved you a seat.',66)
        pill(1550,format(screens(f)[0],',')+' subscribers',47,'#152440','white')
    return np.asarray(x)
