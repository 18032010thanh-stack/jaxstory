"""Classic renderer. Project elbow and knee poses onto the existing rigid limbs."""
from stage import *
from cast_profile import actor as classic
from beat import V1
def player(a,idx,d):
 x,y,z,yaw,t,turn,nod,roll,l,r,bl,br,ll,lr,kl,kr=a
 root=T(x,y,z)@Y(yaw)
 chest=root@X(t)
 arms={}
 legs=[]
 for i,(s,swing,curl,step,knee) in enumerate(((-1,l,bl,ll,kl),(1,r,br,lr,kr))):
  arms[i]=chest@T(s*1.5,.58,0)@X(-swing-.64*curl-t)@T(0,-.58,0)
  legs.append(chest@T(s*.5,-1,0)@X(-step+.5*knee-t)@T(0,-1,0))
 start=len(queue)
 classic('dad' if d else 'jax',chest,V1[idx],turn=turn,nod=nod,roll=roll,sit=False,arm_pose=arms)
 # Adapt classic leg's symmetric gait to independent left/right swing.
 for i,s in enumerate((-1,1)):
  old=chest@T(s*.5,-2,0)
  for k in range(start,len(queue)):
   va,raw,c,tex,kind,cast=queue[k]
   m=np.frombuffer(raw,dtype='f').reshape(4,4).T
   local=np.linalg.inv(old)@m
   if np.linalg.norm(local[:3,3])<.86:
    m=legs[i]@local
    queue[k]=va,m.astype('f').T.tobytes(),c,tex,kind,cast
