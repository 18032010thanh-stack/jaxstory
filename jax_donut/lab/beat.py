from math import sin,cos,pi,radians,degrees,acos,atan2
FACES=open('lab/faces.txt').read().splitlines()
V1='smile happy smile laugh wink yum cool cool cool smile shut cool happy sad panic sad wow wow wow panic panic cool cool sad cry panic shut shut happy happy'.split()
def ease(t):return t*t*(3-2*t)
def track(f,keys):
 if f<=keys[0][0]:return keys[0][1:]
 for a,b in zip(keys,keys[1:]):
  if f<=b[0]:
   p=ease((f-a[0])/(b[0]-a[0]))
   return tuple(x+(y-x)*p for x,y in zip(a[1:],b[1:]))
 return keys[-1][1:]
def expression(f,d):
 keys=[(0,0),(83,18),(108,15),(199,2),(243,0),(277,3)] if d else [(0,1),(26,2),(64,4),(75,14),(82,19),(101,25),(116,23),(145,15),(173,16),(205,0),(245,7),(266,4),(279,3)]
 return [v for t,v in keys if f>=t][-1]
def camera_at(f,p,q,wide):
 z,y=p[2],p[1]
 if wide:
  return (0,2.27,z+1.18,7.7,79,14,0,.68) if f<92 else (0,2.27,2.0,8.35,82,11,0,.68)
 # cut on head turn, trip, impact, reaching hand and shared laugh
 cuts=[
 [(0,0,3.45,-10.4,4.2,139,7,-3,.52),(24,0,3.56,-10.25,3.43,92,4,0,.49)],
 [(25,0,2.65,-9.95,4.48,34,7,0,.52),(58,0,2.6,-5,4.32,14,4,0,.55)],
 [(59,0,2.65,-4.7,5.6,51,7,0,.52),(86,0,2.1,-.96,5.1,68,9,-6,.56)],
 [(87,0,1.9,-.96,6.55,78,13,-4,.55),(103,0,1.36,.65,6.6,71,18,0,.55),(123,0,1.34,1.42,4.15,46,17,0,.52)],
 [(124,0,2,2.29,7.86,87,12,0,.6),(151,0,2,2.03,6.4,102,9,0,.54)],
 [(152,1.1,2.15,2.13,3.9,86,15,0,.49),(170,1.15,2.18,2.14,3.15,75,11,0,.5)],
 [(171,0,2.26,1.74,6.63,87,9,0,.54),(214,0,2.76,1.54,6.35,71,6,0,.53)],
 [(215,0,4.21,.04,2.65,34,4,0,.78),(251,0,4.19,-.1,2.22,22,2,0,.78)],
 [(252,0,3.34,1.77,6.43,68,6,0,.55),(299,0,3.12,1.98,7.3,111,10,0,.55)]]
 v=list(track(f,next(c for c in cuts if f<=c[-1][0])))
 if 25<=f<=86:v[2]=z+.23
 return v
