"""Source-fitted original review-only geometry, no downloaded donor.
Created only because three verified licensed donor downloads remain unapproved.
Never describe these as third-party models. Not an acceptance/final asset.
"""
import math
from mathutils import Vector as V
def _pow(a,x):return math.copysign(abs(a)**x,a)
def rounded(v0,f0,ctr,dim,pow0=.72,pow1=.72,N=40,R=16):
 off=len(v0)
 for j in range(R+1):
  a=-math.pi/2+math.pi*j/R
  for i in range(N):
   t=math.tau*i/N
   v0.append((ctr[0]+dim[0]*.5*_pow(math.cos(a),pow0)*_pow(math.cos(t),pow1),ctr[1]+dim[1]*.5*_pow(math.cos(a),pow0)*_pow(math.sin(t),pow1),ctr[2]+dim[2]*.5*_pow(math.sin(a),pow0)))
 for j in range(R):
  for i in range(N):f0.append((off+j*N+i,off+j*N+(i+1)%N,off+(j+1)*N+(i+1)%N,off+(j+1)*N+i))
def beam(v,f,a,b,w,N=8):
 a=V(a);b=V(b);d=b-a;q=d.to_track_quat('Z','Y');n=len(v)
 for z in (0,1):
  for i in range(N):
   ang=math.tau*i/N;v.append(tuple((a if z==0 else b)+q@V((w*.5*math.cos(ang),w*.5*math.sin(ang),0))))
 for i in range(N):f.append((n+i,n+(i+1)%N,n+N+(i+1)%N,n+N+i))
 f.extend([tuple(n+i for i in reversed(range(N))),tuple(n+N+i for i in range(N))])
def source_fitted_mesh(kind):
 v=[];f=[]
 if kind=='pink':
  # Small rounded vivid pink wash bar, organic squared pillow edge.
  rounded(v,f,(0,0,0),(.79,.77,.60),.62,.59)
 elif kind=='shoes':
  # Real dark short casual slipper-like shoe, source toe with thick sole.
  # Sole lower, broad rounded toe at front and smooth upper taper.
  rounded(v,f,(0,0,-.245),(1.10,2.03,.225),.46,.66)
  rounded(v,f,(0,-.12,.035),(1.035,1.72,.61),.69,.65)
  rounded(v,f,(0,.55,-.025),(.86,.75,.49),.65,.70)
 elif kind=='basket':
  # Open real lattice; separate physically modeled bottom, bars, top rim.
  # Smooth rectangular rounded corners in horizontal XY rings.
  N=32
  def ring(z,w,d):
   return [(_pow(math.cos(math.tau*i/N),.55)*w*.5,_pow(math.sin(math.tau*i/N),.55)*d*.5,z) for i in range(N)]
  rr=[ring(-.48,2.18,1.30),ring(-.24,2.26,1.41),ring(.02,2.38,1.52),ring(.27,2.50,1.64),ring(.47,2.56,1.68)]
  for j,row in enumerate(rr):
   for i in range(N):beam(v,f,row[i],row[(i+1)%N],.10 if j==len(rr)-1 else .075)
  for i in range(N):
   for j in range(len(rr)-1):beam(v,f,rr[j][i],rr[j+1][i],.068)
  # actual integral base slab and crossbraces
  rounded(v,f,(0,0,-.49),(2.20,1.32,.105),.42,.52,32,10)
 else:raise KeyError(kind)
 return v,f
