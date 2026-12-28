"""Native JAX rigid six-part posing. Angles in degrees, feet on the XZ plane."""
from dataclasses import dataclass
from math import asin, acos, atan2, cos, degrees, radians, sin, pi, hypot
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation, Slerp
import engine as e
from engine import T,X,Y,Z
from PIL import Image
from pathlib import Path
from os import environ
from cast_profile import actor
import town

def curve(t,a,b,c,d):
    u=1-t
    return u*u*u*a+3*u*u*t*b+3*u*t*t*c+t*t*t*d

def weight(f,start,end):
    return curve(max(0,min(1,(f-start)/(end-start))),0,0,1,1)

def mix(a,b,t):
    return a+(b-a)*t

def path(f,keys):
    """Time-aware Catmull-Rom tangents with monotonicity limits."""
    p=np.asarray(keys,float)
    t=p[:,0]; v=p[:,1:]
    if f<=t[0]: return v[0]
    if f>=t[-1]: return v[-1]
    i=int(t.searchsorted(f))-1
    def tangent(k):
        if k==0 or k==len(t)-1:return v[0]*0
        a=(v[k]-v[k-1])/(t[k]-t[k-1])
        b=(v[k+1]-v[k])/(t[k+1]-t[k])
        m=(v[k+1]-v[k-1])/(t[k+1]-t[k-1])
        return np.where(a*b>0,np.sign(m)*np.minimum(abs(m),3*np.minimum(abs(a),abs(b))),0)
    h=t[i+1]-t[i]
    return curve((f-t[i])/h,v[i],v[i]+tangent(i)*h/3,v[i+1]-tangent(i+1)*h/3,v[i+1])

def blend(a,b,w):
    if w<=0:return a
    if w>=1:return b
    m=T(*mix(a[:3,3],b[:3,3],w))
    m[:3,:3]=Slerp([0,1],Rotation.from_matrix([a[:3,:3],b[:3,:3]]))(w).as_matrix()
    return m

def extent(angle,length=2,radius=.5):
    a=radians(angle)
    return length*cos(a)+radius*abs(sin(a))

def support_angle(height,length=2,radius=.5):
    return degrees(atan2(radius,length)+acos(np.clip(height/hypot(length,radius),0,1)))

@dataclass
class Pose:
    z:float
    height:float
    pitch:float=0
    yaw:float=0
    head:tuple=(0,0,0)
    arms:tuple=(0,0)
    legs:tuple=(0,0)
    spread:float=0
    shift:float=0
    lift:tuple=(0,0)
    twist:float=0
    def matrices(self,dad):
        root=T(self.shift,self.height,self.z)@Y(self.yaw)
        body=root@X(self.pitch)@Y(self.twist)
        yaw,nod,roll=self.head
        result={'body':body@T(0,1,0),
                'head':body@T(0,2.60 if dad else 2.50,0)@Y(yaw)@X(nod)@Z(roll)}
        for i,s in enumerate((-1,1)):
            result['leg'+str(i)]=root@T(s*.5,self.lift[i],0)@X(-self.legs[i])@T(0,-1,0)
            shoulder=body@T(1.5*s,1.58,0)
            result['arm'+str(i)]=shoulder@Y(-self.twist)@X(-self.pitch)@Z(s*self.spread)@X(-self.arms[i])@T(0,-.58,0)
        return result

def stride(z,origin,step,amplitude=1,dad=False):
    """Lock ankle Z during stance. Return gait offsets, swing phase and plant ID."""
    stride=(z-origin)/step
    n=int(np.floor(stride+.5)); p=stride-n
    direction=1 if n%2==0 else -1
    a=degrees(asin(np.clip((origin+n*step-z)/2,-1,1)))
    # Blend out to a pendulum during the short flight between plants.
    free=weight(abs(p),.33,.50)
    a=mix(a,-34*sin(pi*p),free)*amplitude
    size=.54 if dad else .5
    height=extent(a,2,size)+.24*free*amplitude
    legs=(direction*a,-direction*a)
    high=.19*cos(p*pi)**2*amplitude
    lift=(0,high) if direction==1 else (high,0)
    plant=(n%2,origin+n*step) if abs(p)<=.33 and amplitude==1 else None
    return legs,height,lift,sin(stride*pi),plant

def brace(z,h,pitch,head,extra=0):
    """Rigid palms and rear toe edge touch the floor at the same time."""
    angle=support_angle(h+1.58*cos(radians(pitch)),1.58)
    foot=support_angle(h)
    return Pose(z,h,pitch,head=head,arms=(angle,angle),legs=(-foot,-foot-extra))

def assist(j,d,w):
    """Lower the hands between the two shoulders. Match the front palm edges."""
    if w<=0:return None
    def joint(p,side):
        return p.z+side*1.58*sin(radians(p.pitch)),p.height+1.58*cos(radians(p.pitch))
    z1,y1=joint(j,1);z2,y2=joint(d,-1)
    level=min(y1,y2)-.54
    def edge(y,r):
        dy=y-level
        dz=(1.58**2+r**2-dy**2)**.5
        return dz,degrees(atan2(dz,dy)-atan2(r,1.58))
    jz,ja=edge(y1,.5)
    dz,da=edge(y2,.49)
    d.z+=w*(z1+jz+dz-z2)
    j.arms=tuple(mix(a,ja,w) for a in j.arms)
    d.arms=tuple(mix(a,da,w) for a in d.arms)
    return w

@lru_cache(None)
def hd(i):
    key=f'R6-HD-{i}'
    with Image.open(Path(environ['RUNNER_TEMP'])/f'{i}.png') as image:
        e.texture(key,image)
    return key

def template(dad):
    """Attach the original classic draw calls to the six rigid transforms."""
    actor('dad' if dad else 'jax',e.I,'smile',sit=False)
    bind=Pose(0,-1).matrices(dad)
    result=[]
    for va,raw,c,tex,kind,cast in e.queue:
        m=np.frombuffer(raw,dtype='f').reshape(4,4).T
        x,y,z=m[:3,3]
        group='head' if y>1.1 else 'body'
        if abs(x)>1.12:group='arm'+str(int(x>0))
        elif y<-1.04:group='leg'+str(int(x>0))
        result.append((group,va,np.linalg.inv(bind[group])@m,c,tex,kind,cast))
    e.queue.clear()
    assert {r[0] for r in result}==set(bind)
    return result

def setup(width,choreography,expression):
    town.signs();e.setup(width)
    templates=[template(d) for d in range(2)]
    town.town();background=e.queue.copy();e.queue.clear()
    state={}
    def render(f,view):
        poses,plant=choreography(f)
        state.update(matrices=poses,plant=plant)
        e.queue.extend(background)
        for d,pose in enumerate(poses):
            face=hd(expression(f,d))
            for group,va,local,c,tex,kind,cast in templates[d]:
                m=pose[group]@local
                e.queue.append((va,m.T.tobytes(),c,face if kind==3 else tex,kind,cast))
        e.camera(view[:3],*view[3:])
        return Image.fromarray(e.render())
    return render,state

def run_turn(f,a,weight_run,origin,step):
    x,y,z,yaw,pitch,turn,nod,roll=a[:8]
    z-=sin(radians(pitch))*cos(radians(yaw))
    yaw*=1-weight(f,25,34)
    legs,h,lift,s,plant=stride(z,origin,step,weight_run)
    swing=weight_run*sin((z-origin)/step*pi-.38)
    lead=sin(pi*min(1,max(0,(f-2)/23)))
    # Eyes lead the shoulder, arm swing trails the supporting leg.
    turn-=12*lead
    lift=(lift[0]+.14*lead,lift[1])
    shoulder=weight_run*5.5*swing
    arms=(7+42*swing+lead*20,6-42*swing-9*lead)
    p=Pose(z,h,pitch,yaw,(turn-shoulder,nod+1.8*s,roll-3*s),arms,legs,6*weight_run,
           .075*weight_run*cos((z-origin)/step*pi),lift,shoulder)
    return p,plant

def fall(f,keys):
    z,h,pitch,nod,roll,kick=path(f,keys)
    p=brace(z,h,pitch,(0,nod,roll),kick)
    return p

def reach(p,angle,spread=0):
    p.arms=(angle,angle)
    p.spread=spread
    return p

def settle(f,p,begin):
    t=max(0,f-begin)
    breath=sin(t*.18)
    p.twist=1.9*breath
    p.shift=.035*breath
    p.arms=(p.arms[0]+3*breath,p.arms[1]-3*breath)
    return p


def ground_limit(m):
    # During a rotation blend the bottom corners sweep an arc below the
    # interpolated endpoints. Raise the full actor, preserving all joint offsets.
    def lowest(t):
        return t[1,3]-abs(t[1,1])-.5*(abs(t[1,0])+abs(t[1,2]))
    correction=-min(0,lowest(m['leg0']),lowest(m['leg1']))
    if correction:
        for t in m.values():t[1,3]+=correction
    return m
