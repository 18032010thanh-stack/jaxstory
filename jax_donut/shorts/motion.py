from math import sin, cos, pi, radians, degrees, acos, atan2
from .beat import track, ease
# Pose = root x/y/z, yaw, chest pitch, head turn/nod/roll, arm swings,
# elbow curls, thigh swings, knee bends. Local rotations are degrees.
def pose(f,d=False):
 if d:
  z,h,t,turn,nod,arm,bend=track(f,[
   (0,8,2.1,0,0,0,2,6),(80,7.8,2.1,0,0,0,4,6),(92,7.5,1.98,9,0,16,37,20),
   (120,5.46,1.46,24,0,22,34,19),(144,4.65,1.28,27,0,23,36,12),
   (165,4.03,1.33,25,0,16,41,8),(198,3.21,2.09,5,0,8,73,9),
   (218,3.28,2.1,3,0,8,44,22),(239,3.95,2.1,0,0,7,3,6),
   (266,3.95,2.1,5,0,12,9,5),(288,3.95,2.1,-5,0,-8,0,15),(299,3.95,2.1,0,0,7,6,5)])
  phase=sin((f-87)*pi/10)*min(1,max(0,(f-85)/5),max(0,(135-f)/12))
  knee=degrees(acos(min(1,h/2.1)))
  return (0,h+cos(radians(t)),z-sin(radians(t)),180,t,turn,nod-t,0,arm-phase*17,arm+phase*17,bend,bend,knee+phase*19,knee-phase*19,2*knee,2*knee)
 z,h,t,yaw,turn,nod,roll,arm,fold,leg,knee=track(f,[
 (0,-10.6,2,0,159,0,0,0,0,4,0,0),(10,-10.6,1.94,3,145,-59,0,6,7,18,6,10),
 (25,-10.35,1.78,14,11,-9,-9,0,4,26,14,25),(36,-9.3,1.9,10,0,0,-9,0,7,40,0,8),
 (63,-4.7,1.92,12,0,0,-12,0,8,45,0,7),(75,-2.79,1.91,10,0,-40,-16,7,8,38,0,7),
 (82,-1.9,1.76,19,0,0,10,-4,29,24,5,14),(88,-1.21,1.63,43,0,0,-12,2,53,7,-19,12),
 (96,-.58,.91,72,0,0,-41,0,24,38,-57,21),(101,-.31,.72,83,0,0,-38,0,7,81,-74,22),
 (106,-.27,.79,80,0,0,-58,0,16,68,-70,20),(116,-.27,.72,83,0,0,-71,-4,9,79,-74,18),
 (128,-.27,.71,74,0,0,-64,-6,19,52,-66,30),(142,-.31,.99,45,0,0,-42,-3,26,24,-36,55),
 (153,-.34,1.22,24,0,0,-32,0,55,18,36,100),(165,-.30,1.26,22,0,0,-31,0,59,10,51,102),
 (178,-.27,1.36,16,0,0,-24,0,60,14,47,94),(200,-.15,2,2,0,0,-9,0,76,10,0,0),
 (218,-.15,1.98,4,0,0,1,0,45,23,6,12),(235,-.15,2,0,0,0,-6,-6,5,6,0,0),
 (251,-.15,2,0,14,9,-5,9,7,15,0,0),(268,-.15,2,0,6,-4,-9,-5,0,5,0,0),
 (281,-.15,1.93,10,0,0,-5,0,10,22,15,30),(290,-.15,2,-7,0,0,-9,0,4,18,0,0),(299,-.15,2,3,0,0,-7,0,8,13,0,0)])
 run=min(1,max(0,(f-21)/12),max(0,(91-f)/12))
 phase=(f-27)*pi/8
 wave=run*sin(phase)
 h+=run*(.135*cos(phase)**2-.04)
 if 36<=f<=75:z=-9.3+(f-36)*.167
 if 25<=f<36:z=-10.35+1.05*((f-25)/11)**1.6
 if 75<f<=82:z=-2.787+.887*(f-75)/7
 return (0,h+cos(radians(t)),z+sin(radians(t))*cos(radians(yaw)),yaw,t,turn,nod,roll,
         arm-42*wave,arm+42*wave,fold,fold,leg+37*wave,leg-37*wave,
         knee+run*max(0,52*cos(phase)),knee+run*max(0,-52*cos(phase)))

def actors(f):
 j,d=[list(pose(f,x)) for x in (False,True)]
 # Ground toes, then draw the bent knees underneath the hips.
 if 90<=f<=165:
  hip=j[1]-cos(radians(j[4]))
  k=track(f,[(90,-30,20),(98,-72,14),(103,-78,17),(117,-77,13),(130,-70,34),(142,-37,66),(148,0,101),(156,48,104),(165,51,102)])
  j[12]=j[13]=k[0];j[14]=j[15]=k[1]
 if 146<=f<=222:
  # Close on opposite edges of a shared grip, solve the two-link chain.
  p=min(1,(f-146)/16,(222-f)/17)
  w=ease(p)
  def shoulder(a,s):
   return a[1]+.486*cos(radians(a[4])),a[2]+s*.486*sin(radians(a[4]))
  jy,jz=shoulder(j,1);dy,dz=shoulder(d,-1)
  # keep within reach by moving dad's feet rather than scaling arms
  d[2]-=w*max(0,dz-jz-2.79)
  dy,dz=shoulder(d,-1)
  level=(jy+dy)/2-.26
  for a,h in ((j,jy),(d,dy)):
   distance=(dz-jz-.19)/2
   A,B=.48,.905
   curl=acos(max(-1,min(1,(distance**2+(h-level)**2-A*A-B*B)/(2*A*B))))
   arm=degrees(atan2(distance,h-level)-atan2(B*sin(curl),A+B*cos(curl)))
   for i in (8,9):
    a[i]+=w*(arm-a[i]);a[i+2]+=w*(degrees(curl)-a[i+2])
 return j,d
