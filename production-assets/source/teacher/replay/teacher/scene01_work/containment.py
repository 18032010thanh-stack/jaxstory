"""Extra actual geometry parity check for whole scene. No renderer or asset edit."""
from mathutils import Vector as V
def inside(tree,p):
 votes=[]
 for q in ((.9417,.2714,.2033),(.1887,.9361,.3022),(.2841,.1325,.9492)):
  d=V(q).normalized();a=p.copy();n=0
  while n<30:
   hit,*_=tree.ray_cast(a,d)
   if hit is None:break
   a=hit+d*.00014;n+=1
  votes.append(n%2==1)
 return sum(votes)>=2
def enclosed(A,B):
 if not A.overlap(B,tol=.003) or A.tree.overlap(B.tree):return False
 for one,other in ((A,B),(B,A)):
  for p in one.v[::max(1,len(one.v)//5)]:
   if not all(other.b[j][0]+.003<p[j]<other.b[j][1]-.003 for j in range(3)):continue
   v,_,_,d=other.tree.find_nearest(p,100.)
   if v is not None and d>.003 and inside(other.tree,p):return True
 return False
