"""Actual source day-count beat17..36: original real calendar hinge leaf pulses and native right-arm reach.
No source camera/actor topology/wardrobe/lighting edits, no renderer. Other ordinals untouched.
"""
import bpy as b,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_start==0 and S.frame_end>=163 and not out.exists()
f0,f1=17,36;root=O['December calendar board coordinate'];arm=O['Redhead Right Arm'];hand=O['Redhead | Right Arm'];W=V((.5,0,-1.437))
def st(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def key(o,path,v,f):setattr(o,path,v);o.keyframe_insert(path,frame=f)
def clear(o,path,a,z):
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path==path:
   for i in reversed(range(len(fc.keyframe_points))):
    if a<=fc.keyframe_points[i].co.x<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
   fc.update()
def geo(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return [e.matrix_world@p.co for p in m.vertices],[tuple(p.vertices)for p in m.polygons]
 finally:e.to_mesh_clear()
def tree(o,d):
 p,f=geo(o,d);return BVHTree.FromPolygons(p,f)
def visible(o,d):
 while o:
  if o.evaluated_get(d).hide_render:return False
  o=o.parent
 return True
def first(cam,p,d):
 start=cam.matrix_world.translation;v=p-start;direction=v.normalized();remain=v.length+.035
 for _ in range(50):
  hit,q,n,i,o,M=S.ray_cast(d,start,direction,distance=remain)
  if not hit:return None
  if visible(o,d):return o.name
  z=q+direction*.0018;remain-=(z-start).length;start=z
  if remain<=0:return None
 return None
hinge=O['Calendar day-count physical top hinge'];leaf=O['Calendar actual hinged day-count paper leaf']
angles={17:0,18:5,19:19,20:24,21:7,22:3,23:22,24:7,25:4,26:19,27:24,28:7,29:0,30:0,31:4,32:20,33:24,34:6,35:0,36:0}
pulse={18,19,20,22,23,25,26,27,31,32,33};peak={19,20,23,26,27,32,33}
walls=('Left lounge wall upper','Left lounge wall low','Left lounge wall cornice','Left lounge wall base')
height=1.36;tick=[];issues=[];prior=None;reference_top=None;all_visibility=[]
for f in range(164):
 d=st(f);active=visible(leaf,d);all_visibility.append(active)
 if active!=(17<=f<=36):issues.append([f,'source page visibility outside exact beat'])
 if not 17<=f<=36:continue
 actual=math.degrees(-hinge.rotation_euler.x);w=arm.matrix_world@W
 t=tree(leaf,d);at=tree(hand,d);q=t.find_nearest(w);gap=q[3];page_overlap=len(at.overlap(t));wall_overlap={n:len(at.overlap(tree(O[n],d))) for n in walls}
 top=hinge.matrix_world.translation.copy();bottom=hinge.matrix_world@V((0,0,-height))
 if reference_top is None:reference_top=top
 if (top-reference_top).length>1e-6 or abs((bottom-top).length-height)>1e-5:issues.append([f,'page hinge top/length changed'])
 ndcs=[view(S,S.camera,q)for q in geo(leaf,d)[0]]
 first_hit=sum(first(S.camera,q,d)==leaf.name for q in geo(leaf,d)[0])
 inside=all(0<=p.x<=1 and 0<=p.y<=1 and p.z>0 for p in ndcs)
 center=first(S.camera,hinge.matrix_world@V((0,-.009,-.68)),d)==leaf.name
 step=(w-prior).length if prior is not None else None
 if abs(actual-angles[f])>1e-4 or not(inside and (first_hit or center)):issues.append([f,'actual leaf angle/framing/visibility'])
 if any(wall_overlap.values())or (f in peak and gap>.145) or (f not in pulse and (page_overlap or gap<.13)) or (step is not None and step>.48):issues.append([f,'actual hand source contact/release/wall/travel',gap,page_overlap,wall_overlap,step])
 tick.append({'ordinal':f,'actual_hinge_downward_leaf_angle_degrees':actual,'expected_source_pulse_angle':angles[f],'actual_hinge_top_world':list(top),'actual_leaf_bottom_world':list(bottom),'actual_leaf_all_corners_inside':inside,'actual_leaf_corner_first_hits':first_hit,'actual_leaf_center_first_hit':center,'actual_palm_to_leaf_gap_world':gap,'actual_arm_leaf_triangle_candidates':page_overlap,'actual_arm_wall_triangle_candidates':wall_overlap,'actual_native_wrist_world':list(w),'actual_within_cut_wrist_step_world':step})
 prior=w
out.write_text(json.dumps({'status':'actual clean reopened physical leaf motion and causal pulse source, no pixels/stage','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'actual_render_visible_leaf_ordinals':[i for i,v in enumerate(all_visibility)if v],'actual_pulse_peaks':sorted(peak),'actual_release_ordinals':sorted(set(angles)-pulse),'actual_20_source_page_contact_release_rows':tick,'issues':issues},indent=2)+'\n')
print('Actual clean reopened physical page pulses',len(tick),'issues',len(issues),issues[:3]);assert not issues
