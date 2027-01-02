"""Actual all-pose native checks; no frames/pixels produced: physical grip on bell/sign and cast/camera rays."""
from pathlib import Path
import bpy as b,math,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as pr
s=b.context.scene;o=s.objects;w=Path(b.data.filepath).parent
def tree(name,d):
 obj=o[name].evaluated_get(d);m=obj.to_mesh();v=[obj.matrix_world@p.co for p in m.vertices]
 try:return BVHTree.FromPolygons(v,[tuple(p.vertices) for p in m.polygons]),v
 finally:obj.to_mesh_clear()
def see(C,p,d):
 origin=C.matrix_world.translation;vec=(p-origin).normalized();q=pr(s,C,p);out=[round(g,4) for g in q]
 for _ in range(35):
  left=(p-origin).dot(vec)+.20
  if left<=0:break
  ok,pt,_,_,h,_=s.ray_cast(d,origin,vec,distance=left)
  if not ok:break
  if not h.evaluated_get(d).hide_render:return out+[h.name]
  origin=pt+vec*.0015
 return out+[None]
rows=[];casts=['Redhead','Mom','NightStripeFather','PolkaNeighbor','StripeNeighborKid','OldStarNeighbor']
for n in range(1041,1207):
 s.frame_set(n-1040);d=b.context.evaluated_depsgraph_get();C=s.camera.evaluated_get(d);r={'n':n,'heads':{},'props':{}}
 for k,hn in [('Dad','R6 | Head'),*((w,w+' | Head') for w in casts)]:
  ob=o[hn].evaluated_get(d);pt=ob.matrix_world.translation;r['heads'][k]=see(C,pt,d)
 for k,act,pp in [('bell','Right Arm | sculpt','handbell wood handle'),('sign','Left Arm | sculpt','cough sign wood stick')]:
  ta,ps=tree(act,d);bb,pb=tree(pp,d);r['props'][k]=[len(ta.overlap(bb)),round(min(ta.find_nearest(v)[3] for v in pb),4),*see(C,sum(pb,Vector())/len(pb),d)]
 for pp in ['sign message','sign audience reply']:
  ob=o[pp];r[pp]=see(C,ob.matrix_world.translation,d)
 r['dust_subject']=sum(0<pr(s,C,ob.matrix_world.translation).x<1 and 0<pr(s,C,ob.matrix_world.translation).y<1 and pr(s,C,ob.matrix_world.translation).z>0 for ob in o if ob.name.startswith('rising dust curl'))
 rows.append(r)
(w/'real-actors-sign-bell.json').write_text(json.dumps({'native_sha256':hashlib.sha256((w/'native.blend').read_bytes()).hexdigest(),'rows':rows},separators=(',',':')));print('166 poses; finite surfaces, source physical and camera evidence.')
