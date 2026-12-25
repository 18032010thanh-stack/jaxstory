"""Camera inserts, tracking view counter and lower prompt."""
from episodes.ep06 import *
from library.subscribe import bottom_prompt

def finish(im,f):
    if 247<=f<282:
        t=(f-247)/35
        # Face appears inverted in the dark wet surface.
        mask=cv2.inRange(im,np.array((0,0,0)),np.array((56,50,76)))
        # A single reflected close-up of the sad face, feathered into the pool.
        if 'reflection' not in globals():
            actor('j',T(0,3,0),'sad',sit=False,nod=4,tear=.5)
            camera((0,4.52,0),2.08,0,3)
            globals()['reflection']=cv2.resize(render()[420:1500],(580,580))[::-1]
        face=globals()['reflection']
        yy,xx=np.ogrid[-290:290,-290:290]
        blend=np.clip((285-np.hypot(yy,xx))/70,0,1)*.52
        blend *= mask[700:1280,250:830]/255
        blend=blend[:,:,None]
        patch=im[700:1280,250:830]
        patch[:]=face*blend+patch*(1-blend)
        if f<263:
            cv2.circle(im,(513,50+int(906*((f-247)/16)**2)),28,(98,206,241),-1,cv2.LINE_AA)
        else:
            for n in range(2):
                a=1+int(25*(f-263)-98*n)
                if a>0:cv2.ellipse(im,(513,956),(a,int(.76*a)),0,0,360,(130,183,220),5,cv2.LINE_AA)
    if 678<=f<758 or 827<=f<927:
        if f<758:
            # Tighten on the pit, then let the reaction reclaim the upper frame.
            r=phase(f,678,704)-phase(f,706,735)
            scale=1+.28*r
            im=cv2.warpAffine(im,cv2.getRotationMatrix2D((540,1180),0,scale),(1080,1920))
        x=Image.fromarray(im)
        p=ImageDraw.Draw(x)
        if f<882:
            p.rounded_rectangle((51,68,236,144),18,'#ef183a')
            p.text((143,106),'● REC',font=font(41,False),anchor='mm',fill='white')
            p.text((1018,108),'4K   30',font=font(42),anchor='rm',fill='white',stroke_width=3,stroke_fill='#171829')
            for a in (66,1014):
                for b in (196,1764):
                    p.line([(a+(57 if a<500 else -57),b),(a,b),(a,b+(57 if b<500 else -57))],'#fffaf3',7)
        else:
            t=(f-882)/45
            p.rounded_rectangle((48,1445,1032,1810),48,'#fff9eb')
            p.ellipse((95,1512,298,1715),'#ffbb31')
            x.paste(headshots['Jax'].resize((177,177)),(108,1525))
            p.text((345,1512),'Jax   •   NEW SHORT',font=font(48),fill='#29233f')
            p.text((342,1607),format(4038+int(4893317*t*t),',')+' views',font=font(56),fill='#d91b46')
            p.rounded_rectangle((345,1729,345+int(600*t),1747),8,'#fc284f')
        return np.array(x)
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    return im
