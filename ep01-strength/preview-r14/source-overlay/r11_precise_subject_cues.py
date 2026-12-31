"""Producer R11 source-driven read-only cues: actual face, native grasp, shelf and frame."""
import bpy as b,numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
from pathlib import Path
import json,math,sys,hashlib
S=b.context.scene;O=S.objects
D=O['DAD | R6'];R=O['Redhead']
Ph=O['Fridge lower functional pull'];H=O['Right Hand | sculpt']
hair=O['Pal Hair | 63690008']
stage=Path(b.data.filepath)
p=Path(sys.argv[sys.argv.index('--')+1])
def real_world(o,dep):
 z=o.evaluated_get(dep);m=z.to_mesh()
 try:
  a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a)
  W=np.array(z.matrix_world,dtype=float);v=a.reshape(-1,3)@W[:3,:3].T+W[:3,3]
  pol=[list(q.vertices) for q in m.polygons]
  return v,pol
 finally:z.to_mesh_clear()
def project(c,w):
 frame=c.data.view_frame(scene=S)
 x,X=min(q.x for q in frame),max(q.x for q in frame);y,Y=min(q.y for q in frame),max(q.y for q in frame)
 M=np.array(c.matrix_world.inverted(),dtype=float);a=w@M[:3,:3].T+M[:3,3]
 s=-frame[0].z/-a[:,2]
 return np.c_[((a[:,0]*s)-x)/(X-x),((a[:,1]*s)-y)/(Y-y),-a[:,2]]
def bounds(c,dep,obj):
 v=np.concatenate([real_world(ob,dep)[0] for ob in obj],axis=0)
 r=project(c,v);return [float(r[:,0].min()),float(r[:,1].min()),float(r[:,0].max()),float(r[:,1].max()),float(r[:,2].min())]
def hit(c,d,pt,distance=None):
 origin=c.matrix_world.translation.copy();towards=pt-origin; remaining=distance or towards.length+.025; direc=towards.normalized()
 for _ in range(50):
  h,l,_,_,o,_=S.ray_cast(d,origin,direc,distance=remaining)
  if not h:return None
  if not o.hide_render:return o.name
  nxt=l+direc*.0005;remaining-=(nxt-origin).length
  if remaining<=.0001:return None
  origin=nxt
 return 'hidden_ray_saturated'
def sampled_surface(c,dep,o):
 w,_=real_world(o,dep)
 step=max(1,len(w)//64)
 r=[hit(c,dep,V(q)) for q in w[::step]]
 return {'rays':len(r),'own_firsthit':r.count(o.name),'first_hits':dict(__import__('collections').Counter(r))}
def lamp_status():
 return {o.name:o.data.energy for o in O if 'Morning kitchen' in o.name and o.type=='LIGHT'}
a=[]
for i in range(S.frame_start-1,S.frame_end):
 S.frame_set(i+1);c=S.camera;de=b.context.evaluated_depsgraph_get();tag=c.name.split()[0]
 father=tag!='01E'
 head=O['R6 | Head' if father else 'Redhead | Head']
 actor=D if father else R
 faces=[head.matrix_world@V(q) for q in [(-.33,-.43,.10),(0,-.43,0),(.34,-.43,.10),(0,-.40,-.18)]]
 front=(head.matrix_world.to_3x3()@V((0,-1,0))).normalized()
 hd=bounds(c,de,[head,hair if father else O['Redhead hair']])
 body=bounds(c,de,[o for o in actor.children_recursive if o.type=='MESH' and not o.hide_render])
 row={'f':i+1,'output_ordinal':i,'camera':c.name,'gapless_hand_grip':None,'head_hair_xyxy':hd,'body_xyxy':body,
      'actual_head_face_origin_angle_dot':float(front.dot((c.matrix_world.translation-head.matrix_world.translation).normalized())),
      'face_mesh_landmark_first_hits':[hit(c,de,q) for q in faces],
      'head_world':list(head.matrix_world.translation),'actor_world':list(actor.matrix_world.translation)}
 if tag in ('01A','01A2'):
  grip=D.matrix_world@D.pose.bones['Right Hand'].matrix@V((-.261,.27,-.027))
  target=Ph.matrix_world@V((-.232,-.091,-.225))
  row['actual_right_palm_contact_to_fixed_external_handle']=float((grip-target).length)
  row['palm_aim_first_hit']=hit(c,de,grip)
  row['right_hand_visible_surface']=sampled_surface(c,de,H)
  row['working_handle_visible_surface']=sampled_surface(c,de,Ph)
  G,P=real_world(H,de);U,Vp=real_world(Ph,de)
  row['actual_handle_hand_bvh_overlap_triangles']=len(BVHTree.FromPolygons(G,P).overlap(BVHTree.FromPolygons(U,Vp)))
  for ob in (O['Torso | sculpt'],O['Right Arm | sculpt']):
   def widths(values):
    z=np.array(values,dtype=np.float64)
    return (z.max(axis=0)-z.min(axis=0)).tolist()
   ea=ob.evaluated_get(de); m=ea.to_mesh()
   try:row[ob.name+' width depth height current vs immutable native base']=[widths([tuple(x.co) for x in m.vertices]),widths([tuple(x.co) for x in ob.data.vertices])]
   finally:ea.to_mesh_clear()
 if tag=='01E':
  shelves=[o for o in O if o.name.startswith('Fridge empty blue glass shelf')]
  row['empty_shelf_visible']={o.name:sampled_surface(c,de,o) for o in shelves}
  row['empty_shelves_xyxy']=bounds(c,de,shelves)
  f=c.data.view_frame(scene=S)
  xx,X=min(v.x for v in f),max(v.x for v in f);yy,Y=min(v.y for v in f),max(v.y for v in f)
  z=f[0].z
  samples=[c.matrix_world@V((xx+(X-xx)*x,yy+(Y-yy)*y,z)) for x in (.12,.32,.52,.72,.87) for y in (.76,.87,.97)]
  row['upper_camera_art_hits']=[hit(c,de,pos,50.0) for pos in samples]
 a.append(row)
source={'actual_reopened_geometry_diagnostics_not_render_not_QA':True,'native_sha256':hashlib.sha256(stage.read_bytes()).hexdigest(),
        'reach_success_blender_frames':list(S['fridge_palm_exact_verified_frames']),'reach_unreachable_blender_frames':list(S['fridge_palm_unreachable_frames_pending']),
        'kitchen_lights':lamp_status(),'rows':a}
p.write_text(json.dumps(source,indent=2)+'\n')
for i in (0,6,13,25,31,33,47,63,90,107,125,144):
 r=a[i]
 print(i,r['camera'],r['face_mesh_landmark_first_hits'], 'front',round(r['actual_head_face_origin_angle_dot'],3),
       'head', [round(z,3) for z in r['head_hair_xyxy'][:4]],'body',[round(z,3) for z in r['body_xyxy'][:4]],
       'contact', (round(r['actual_right_palm_contact_to_fixed_external_handle'],4),r['actual_handle_hand_bvh_overlap_triangles'],r['right_hand_visible_surface']['own_firsthit']) if 'palm_aim_first_hit' in r else None,
       'shelf',[(k,z['own_firsthit']) for k,z in r.get('empty_shelf_visible',{}).items()])
print('Exact reach actual',source['reach_success_blender_frames'],'unreachable',source['reach_unreachable_blender_frames'])
