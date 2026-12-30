"""Rigid JAX20 poses, lens records and procedural orbital scenery for the school shorts."""
import engine, cv2
from engine import camera,render,texture,flat,draw
from art import headshots
from library.jax20.AI1.common.stagecraft import (
    T,X,Y,Z,S,pt,t,u,mix,track,arm,link,box,cyl,ball,texs,
    phone,label,INK,GOLD,MILK,Image,ImageDraw,font,np,sin,cos,pi)
from episodes import ep09v3 as rig
from episodes.ep09v3 import (person,pose,reach,low,replace_part,record_limb,performance,
                              legs,brace_arm,fall,pulse)
from math import radians,exp
from functools import lru_cache

def reset():
    rig._cast.clear()
    rig._lengths.clear()
    rig._view=None

def lens(cam,at,w,yaw=0,elev=5,roll=0,l=.68):
    rig._view=[round(float(yaw),3),round(float(elev),3)]
    cam(at,w,yaw,elev,roll,l)

def expression(lift=0,grin=0,gaze=0):
    b,g,x=round(12*lift),round(12*grin),round(9*gaze)
    name='arch%d_%d_%d'%(b,g,x)
    if 'face'+name in texs:return name
    im=Image.new('RGBA',(512,512))
    pen=ImageDraw.Draw(im)
    ink='#28162a'
    for s in (-1,1):
        a=256+s*87
        y=274+g*.4
        h=33-g*.9
        pen.ellipse((a-22+x,y-h,a+22+x,y+h),ink)
        pen.ellipse((a-12+x,y-15,a+x,y-3),'white')
        v=b if s>0 else 0
        pts=[(a+s*(i-38),220+.19*g*(.6-i/7)-v*(3+2*sin(i*pi/76))) for i in range(77)]
        pen.line(pts,ink,15)
    pen.line([(200+i,367+12*sin(i*pi/112)-g*2.3*(i/112)**3) for i in range(113)],ink,11)
    texture('face'+name,im)
    return name

def lit(m,w,h,d,c):
    box(m,w,h,d,c,'',1,False)

def hoop(m,r,w,c,n=80):
    for k in range(n):
        lit(m@Z(k*360/n)@T(0,r,0),r*6.31/n,w,w,c)

@lru_cache(None)
def firmament():
    rng=np.random.default_rng(154)
    a=np.linspace(0,1,2048,dtype='f')[None,:]
    b=np.linspace(0,1,1024,dtype='f')[:,None]
    clouds=sum(cv2.resize(rng.random((j,2*j),dtype='f'),(2048,1024),interpolation=2)/j**.35 for j in (7,15,34,90,270))
    q=np.exp(-((b-.4-.15*np.sin(12.56*a))/.17)**2)*clouds
    sky=np.clip(np.array([4,5,19])+q[:,:,None]*np.array([38,33,92]),0,255).astype('uint8')
    for i in range(11500):
        x,y=rng.integers([0,0],[2048,1024])
        c=(255,209,134) if i%4==0 else (195,215,255)
        cv2.circle(sky,(int(x),int(y)),1 if i%13==0 else 0,c,-1,cv2.LINE_AA)
    texture('dusk',Image.fromarray(sky))
    for key in ('starsphere','gasgiant'):
        arr=[]
        for v in np.linspace(-pi*.5,pi*.5,49):
            row=[]
            for h in np.linspace(-pi,pi,97):
                p=[sin(h)*cos(v),sin(v),cos(h)*cos(v)]
                row.append([*p,*p,.5+h/(2*pi),.5-v/pi])
            arr.append(row)
        engine.grid(key,arr)
    bands=(np.sin(107*b+3*clouds)+np.sin(45*b+1.7*clouds)+.5*np.cos(283*b+clouds))*.16+.5
    v=np.clip(np.array([79,34,85])+bands[:,:,None]*np.array([186,146,62]),0,255).astype('uint8')
    texture('jasper',Image.fromarray(v))

def space(f):
    firmament()
    draw('starsphere',T(0,4,0)@Y(f*.027)@S(67),'ffffff','dusk',1,False)

def confetti(f,brake=1e4,count=105):
    for i in range(count):
        x=13*sin(54.12*i)
        z=3+10*cos(i*17.8)
        g=min(f,brake+.83*abs(z))
        y=(i*53.87-g*(.053+.018*sin(i)))%15
        m=T(x+.53*cos(.062*g+i),y,z)@Y(i*37+g*4)@Z(g*2+73*i)
        lit(m,.066 if i%5 else .11,.17,.025,('fff5ce','ffac26','ffdf75','b7f6ff')[i%4])

def grade(im,strength=.74):
    small=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA)
    mask=cv2.subtract(small,(170,173,183,0))
    glow=cv2.addWeighted(cv2.GaussianBlur(mask,(0,0),3),1.3,cv2.GaussianBlur(mask,(0,0),15),2.3,0)
    return cv2.addWeighted(im,1.055,cv2.resize(glow,(1080,1920)),strength,-7)

def device_pose(f,hit):
    rect=(43,622,425,730)
    p=T(0,3.41,1.64)@Y(3*sin(f*.077))@X(-3)
    v=pulse(f,hit-7,hit,hit+1,hit+7)
    loc=p@T((392/500-.5)*1.62,(.5-676/900)*1.62*1.8,.053)
    root=loc@T(1.58+.86*(1-v),.49+.19*(1-v),.49+.4*(1-v))@Y(-90)
    return p,rect,root@T(-1.5,-.58,0),root@X(-90)@T(0,-.58,0)

def tap_record(f,hit):
    p,rect,m,a=device_pose(f,hit)
    x,y,gap=pt(np.linalg.inv(p)@a,-.49,-1,-.49)
    return dict(bounds=[v/(500 if i%2==0 else 900) for i,v in enumerate(rect)],
                tip=list(map(float,[.5+x/1.62,.5-y/(1.62*1.8),(gap-.053)/1.62])))

def display(cam,f,clock,hit,still,title,next_title):
    p,rect,m,a=device_pose(f,hit)
    im=Image.new('RGB',(500,900),'#101328')
    d=ImageDraw.Draw(im)
    def word(y,s,size,c='white',x=250):
        d.text((x,y),s,font=font(size),anchor='mm',fill=c)
    im.paste(headshots['Jax'].resize((83,83)),(30,38))
    word(77,'Jax',45,'white',175)
    word(78,'SHORTS',26,'#ffbf49',393)
    if f<clock.LOAD:
        person('n',m,'smile',arm_pose={1:a})
        im.paste(still,(20,145))
        word(553,title,36)
        d.rounded_rectangle(rect,44,'#008e74' if f>=hit else '#ed2845')
        word(676,'Subscribed' if f>=hit else 'Subscribe',39,x=231)
        im.paste(headshots['Theo'].resize((65,65)),(25,772))
        word(808,next_title,26,'#ffc453',284)
    else:
        n,q=clock.screens(f)
        if q is not None:
            d.ellipse((116,204,384,472),outline='#27334e',width=19)
            d.arc((116,204,384,472),-90,-90+3.6*q,fill='#ffbf45',width=19)
            word(335,str(q)+'%',65)
        else:
            word(310,f'{n:,}',72,'#ffca58')
            word(398,'Subscribers',39)
            d.line([(44+14*i,704-6*i-.12*i*i+18*sin(.73*i)) for i in range(min(31,3+2*(f-clock.REVEAL)))],fill='#46e6c9',width=10)
            word(806,next_title,30)
    phone(p,'pov',im)
    lens(cam,(0,3.41,1.69),1.99+.064*cos(.094*f),0,3)
