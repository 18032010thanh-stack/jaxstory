"""Original decorative 3D musical-note and heart icons for the silent visual gag.
Not a tune/score or sampled reference asset. Mesh and motion authored here."""
import math
from mathutils import Vector as V
from sets_and_cast import empty,piece,simple_mesh,ellipse
def extruded_shape(n,points,th,color,parent):
 # 2D outline is in local XZ, physical small extrusion in Y. Face winding triangulated by Blender.
 v=[(x,y,z) for y in (-th/2,th/2) for x,z in points];k=len(points)
 f=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 return simple_mesh(n,v,f,parent,mats=(color,))
def heart(name,parent,color='ff347d'):
 r=empty(name,(0,0,0),parent);p=[]
 for i in range(36):
  t=2*math.pi*i/36;x=.024*16*math.sin(t)**3;z=.024*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))+.025;p.append((x,z))
 extruded_shape('Original rounded heart silhouette',p,.08,color,r)
 return r
def note(name,parent,color='178dec'):
 r=empty(name,(0,0,0),parent)
 ob=ellipse('Original note oval head',(-.12,0,-.27),(.22,.05,.15),color,r,20,12);ob.rotation_euler.y=math.radians(-20)
 piece('Original little note stem',(.065,0,.025),(.078,.081,.64),color,r,.007)
 extruded_shape('Original note pennant',[(.02,.34),(.35,.25),(.32,.125),(.06,.23)],.075,color,r)
 return r
def signs(n,parent):
 cols=['158dec','aa3bea','f42db2','f8bd24','ff367f'];out=[]
 for i in range(n):
  k=heart(f'Original float heart {i}',parent,cols[4] if i%2 else 'ff659a') if i%4==0 else note(f'Original float note {i}',parent,cols[i%4]);out.append(k)
 return out
def show(o,state):
 o.hide_render=not state
 for ch in o.children_recursive:ch.hide_render=not state
