"""Camera staging and an in-world viewer transition for the original stories."""
import math
import numpy as np
from PIL import Image, ImageDraw
from bisect import bisect_right
import engine as e
from art import font
from engine import T, X, Y, Z, S, box, flat, ball


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def count(clock,f):
    age=f-clock.REVEAL
    return clock.CONFIG['count']+age*(29123+clock.CONFIG['number']*517+age*21)


class Player:
    def __init__(self,clock,scene):
        self.clock=clock
        self.scene=scene
        self.cfg=clock.CONFIG
        self.number=self.cfg['number']
        self.tap=None
        self.key=None
        self.shot=None

    def measure(self,f):
        if self.tap is None or f!=self.tap[0]:
            raise ValueError('No visible phone contact at '+str(f))
        return self.tap[1]

    def channel(self,f):
        """The same screen carries the dated post stack and the creator counter."""
        c=self.clock
        n=f-c.LOAD
        im=Image.new('RGB',(540,960),'#101521')
        d=ImageDraw.Draw(im)
        def word(x,y,s,size,fill='white',anchor='lm'):
            while d.textlength(s,font(size))>475:size-=1
            d.text((x,y),s,font=font(size),fill=fill,anchor=anchor)
        accent=['#62ebcb','#ffcc49','#ff8e92','#82caff'][self.number%4]
        d.ellipse((34,41,112,119),'#ff2241')
        d.polygon([(64,61),(64,99),(93,80)],'white')
        word(133,80,'Jax',48)
        word(32,164,self.cfg['theme'],34,accent)
        d.line((32,202,508,202),'#464b57',3)
        if f<c.REVEAL:
            progress=ease(n/(c.CLICK-c.LOAD-1))
            for j,name in enumerate(self.cfg['dates']):
                y=245+j*84
                shown=n>=j*max(4,(c.CLICK-c.LOAD)//3)
                d.rounded_rectangle((29,y-37,511,y+37),16,'#263448' if shown else '#1a2230')
                if shown:
                    word(48,y,'DAY '+str((1,8,30)[j]),19,accent)
                    word(185,y,name,27)
            d.arc((187,477,353,643),-90,-90+356*progress,accent,12)
            word(270,560,str(round(progress*99))+'%',50,'white','mm')
        else:
            word(270,329,'Subscribers',42,'#cce1ea','mm')
            word(270,438,format(count(c,f),','),76,'white','mm')
            d.line([(45+i*15,666-4*i-30*math.sin(i*.42)-.13*i*i) for i in range(1,min(31,4+f-c.REVEAL))],accent,8)
            for i in range(20):
                x=32+(i*137)%476;y=739-((i*73+7*f)%485)
                if not 268<y<508:d.ellipse((x,y,x+7,y+7),accent)
        word(270,878,'@Jax   /   Studio',23,'#a9c8d8','mm')
        return im

    def phone(self,f,cam):
        c=self.clock
        progress=(f-c.LOAD)/(c.REVEAL+42-c.LOAD)
        m=T(0,3.42,0)@Y(5-5*ease(progress))@X(-6+4*ease(progress))
        box(m,2.63,4.59,.19,'202631')
        key='channel_'+str(self.number)
        if key in e.texs:e.texs.pop(key).release()
        e.texture(key,self.channel(f))
        flat(m@T(0,0,.099),2.5,4.44,key)
        for side in (-1,1):
            box(m@T(side*1.31,.45,0),.06,.39,.1,'98b7c3')
        cam((0,3.43,0),3.06-.33*ease(progress),0,3,0,.46)

    def frame(self,f,camera):
        c=self.clock
        a,b,lo,hi,view,shot=c.SHOTS[bisect_right(c.CUTS,f)-1]
        t=(f-a)/max(1,b-a-1)
        original=lo+round(t*(hi-lo-1))
        self.tap=None
        self.shot=shot
        if view in ('calendar','growth'):
            self.phone(f,camera)
        else:
            if self.number<=5:
                from library.jax20.AI1.common import stagecraft as stage
                stage.LAST_TAP=None
            self.scene.compose(original,view)
            if self.number<=5 and original in self.cfg['taps']:
                self.tap=(f,stage.LAST_TAP)
            if self.number>5 and original in self.cfg['taps']:
                if self.number<=10:
                    state=self.scene.state(original)
                    ui=state.get('send') or state['ui']
                    u,v,w,h=ui['button']
                    x,y=ui['pixels']
                    bounds=[(u-w/2)/360,(v-h/2)/640,(u+w/2)/360,(v+h/2)/640]
                    tip=[x/360,y/640,ui['tip'][2]/3.6]
                else:
                    model=self.scene.build(original)
                    x,y,z=model.state['finger']
                    u,v,w=model.state['button']
                    bounds=[.5+(u-.55)/1.39,.5-(v+.195-3.48)/2.55,
                            .5+(u+.55)/1.39,.5-(v-.195-3.48)/2.55]
                    tip=[.5+x/1.39,.5-(y-3.48)/2.55,(z-.085-w)/1.39]
                self.tap=(f,dict(bounds=list(map(float,bounds)),tip=list(map(float,tip))))
            # A slow optical push keeps the held photograph alive without orbiting the set.
            zoom=1+(.049 if view in ('hero','old','feed') else .023)*t
            e.VP[:2]*=zoom
        im=e.render()
        if self.number==1 and 658<=original<666 and view=='shutter':
            im=e.cv2.addWeighted(im,1-(666-original)*.094,np.full_like(im,255),(666-original)*.094,0)
        return im
