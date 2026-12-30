"""Seat exact immutable C6 R6 roles using actual world-space lower surface, no body scale changes."""
import bpy as b
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from math import copysign
from sets_and_cast import piece,tube

def fit_chair(role,root,piv,ch,anchor_rail=False):
 b.context.view_layer.update()
 ch.location.x=root.location.x;ch.location.y=root.location.y+.10
 pad=next(x for x in ch.children if 'chair seat' in x.name)
 pad.location.y=.42;pad.dimensions.y=.68;pad.dimensions.x=2.24
 b.context.view_layer.update()
 trees=[]
 for part in ('Torso','Left Leg','Right Leg'):
  ob=b.data.objects[role+' | '+part]
  trees.append(BVHTree.FromPolygons([ob.matrix_world@x.co for x in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons]))
 origin=pad.matrix_world.translation
 depth=[]
 for i in range(41):
  x=origin.x-pad.dimensions.x*.499+pad.dimensions.x*.998*i/40
  for j in range(21):
   y=origin.y-pad.dimensions.y*.499+pad.dimensions.y*.998*j/20
   for tree in trees:
    co,n,p,d=tree.ray_cast(V((x,y,-1)),V((0,0,1)),12)
    if co is not None:depth.append(co.z)
 assert depth,role
 z=min(depth);pad.location.z=z-.064-.004
 for k in ch.children:
  if 'chair leg' in k.name:
   k.location.x=copysign(1.065,k.location.x)
   k.location.y=.42+copysign(.287,k.location.y)
   k.dimensions.z=max(.04,z-.132);k.location.z=(z-.132)/2
  elif 'backrest' in k.name:k.location.y=.77
 proof={'actual_body_underseat_z':z,'real_contact_gap':.004,'sample_hits':len(depth)}
 if anchor_rail:
  sh=b.data.objects[role+' | Right Leg'];v=[sh.matrix_world@x.co for x in sh.data.vertices]
  lowest=min(v,key=lambda x:x.z)
  rail=piece(role+' supported foot rail',(lowest.x-ch.location.x,lowest.y-ch.location.y,lowest.z-.045),(.92,.15,.09),'263447',ch,.004)
  for t in (-.44,.44):
   tube(role+' footrest brace',(lowest.x-ch.location.x+t,lowest.y-ch.location.y,lowest.z-.045),(t,-.22,lowest.z-.23),.039,'263447',ch)
  b.context.view_layer.update()
  proof['right_rail_world_gap']=abs(lowest.z-(rail.matrix_world.translation.z+.045))
  proof['right_foot_world_z']=lowest.z
 return proof
