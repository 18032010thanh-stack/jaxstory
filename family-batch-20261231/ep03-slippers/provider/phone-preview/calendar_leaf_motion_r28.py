"""Actual source day-count beat17..36: original real calendar hinge leaf pulses and native right-arm reach.
No source camera/actor topology/wardrobe/lighting edits, no renderer. Other ordinals untouched.
"""
import bpy as b,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end>=163 and not out.exists()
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
# Real same existing calendar datum. Its local +X=>world +Y, local -Y=>world outward +X.
# Source blank physical paper leaf fits actual existing paper base below header, thin not fake overlay.
d=st(17);base=O['Calendar strong paper base'];head=O['Calendar December header'];p0=base.matrix_world.translation
assert abs(root.matrix_world.translation.x+8.6996)<1e-3
hinge=b.data.objects.new('Calendar day-count physical top hinge',None);S.collection.objects.link(hinge);hinge.parent=root
hinge.location=(0,-.172,.545);hinge.rotation_mode='XYZ';hinge.empty_display_size=.08
mat=base.data.materials[0];assert 'calendar stock' in mat.name.lower()
width=1.39;height=1.36;thickness=.018
vv=[(x*width/2,y*thickness/2,z)for z in (-height,0)for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))];ff=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
me=b.data.meshes.new('Calendar actual separate bound day page stock');me.from_pydata(vv,[],ff);me.materials.append(mat);leaf=b.data.objects.new('Calendar actual hinged day-count paper leaf',me);S.collection.objects.link(leaf);leaf.parent=hinge;leaf['ep03_solid']=False;leaf['source_role']='source calendar repeatedly opens at exact original day-count pulses'
# Same source calendar appears later unchanged. New page only active for this exact coherent calendar cut.
for o in (hinge,leaf):
 for f,h in ((0,True),(16,True),(17,False),(36,False),(37,True),(S.frame_end,True)):
  if f<=S.frame_end:key(o,'hide_render',h,f)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
# When the new page is not presented, physically park this render-hidden new object
# outside all source camera space; raw Blender ray-cast diagnostics can see a
# hide_render-only mesh otherwise. Never change geometry/state of any original object.
for f,v in ((0,(500,-500,500)),(16,(500,-500,500)),(17,(0,-.172,.545)),(36,(0,-.172,.545)),(37,(500,-500,500)),(S.frame_end,(500,-500,500))):
 key(hinge,'location',v,f)
for fc in hinge.animation_data.action.fcurves:
 if fc.data_path=='location':
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Exact decoded owner source shows page out at19–20,23,26–27,32–33 and returns.
angles={17:0,18:5,19:19,20:24,21:7,22:3,23:22,24:7,25:4,26:19,27:24,28:7,29:0,30:0,31:4,32:20,33:24,34:6,35:0,36:0}
for f,a in angles.items():key(hinge,'rotation_euler',(-math.radians(a),0,0),f)
for fc in hinge.animation_data.action.fcurves:
 if fc.data_path=='rotation_euler':
  for k in fc.keyframe_points:k.interpolation='LINEAR'
# Capture exact native actor arm boundary states and previous source wrist trajectories.
old={}
for f in range(16,38):
 d=st(f);old[f]={'rot':arm.rotation_euler.copy(),'wrist':arm.matrix_world@W}
clear(arm,'rotation_euler',17,36)
for f in (16,37):key(arm,'rotation_euler',old[f]['rot'],f)
solids=('Left lounge wall upper','Left lounge wall low','Left lounge wall cornice','Left lounge wall base')
pulse={18,19,20,22,23,25,26,27,31,32,33};peak={19,20,23,26,27,32,33}
def aim_world(p,f):
 v=arm.parent.matrix_world.inverted()@p-arm.location
 arm.rotation_euler=W.rotation_difference(v).to_euler('XYZ',old[f]['rot']);b.context.view_layer.update()
 return arm.matrix_world@W
rows=[];issues=[];previous_wrist=old[17]["wrist"].copy()
for f in range(17,37):
 d=st(f);leaf_tree=tree(leaf,d);fixed_trees={n:tree(O[n],d)for n in solids}
 # Choose actual localized contact on lower page or a source-compatible slight offset.
 # Keep true original rigid pivot/surface and search only small native rotation changes.
 if f in pulse:
  low=hinge.matrix_world@V((0,0,-1.11));mid=hinge.matrix_world@V((0,0,-.82));front=hinge.matrix_world.to_quaternion()@V((0,-1,0))
  candidates=[]
  # Source wrist reaches the page; vary contact location along its true shape/edge, never scale root/rig.
  for baseq in (low,mid):
   for dy in (-.16,0,.16):
    for offset in (.08,.16,.24,.32,.40,.48):
     q=baseq+V((0,dy,0))+front*offset;w=aim_world(q,f);D=b.context.evaluated_depsgraph_get();at=tree(hand,D);walls=[(n,len(at.overlap(t)))for n,t in fixed_trees.items()if at.overlap(t)]
     near=leaf_tree.find_nearest(w);gap=near[3]if near[0]is not None else 100.
     # Preserve the actual wrist stopping on the page rather than extending into the plaster.
     if not walls:
      dist=(w-old[f]['wrist']).length;step=(w-previous_wrist).length;score=gap+.35*dist+.20*abs(w.y-old[f]['wrist'].y)+.35*step;candidates.append((score,gap,dist,arm.rotation_euler.copy(),w))
  if candidates:
   best=min(candidates,key=lambda q:q[:3]);rot=best[3];gap=best[1]
  else:rot=old[f]['rot'];gap=100.
 else:
  # Native visible withdraw/settle at source between pulses, not an arm left passing through paper.
  candidates=[]
  for x in (.10,.18,.26,.34,.42,.52):
   for dy in (-.08,0,.08):
    for dz in (-.07,0,.07):
     w=aim_world(old[f]['wrist']+V((x,dy,dz)),f);D=b.context.evaluated_depsgraph_get();at=tree(hand,D)
     if any(at.overlap(t)for t in fixed_trees.values())or at.overlap(leaf_tree):continue
     hit=leaf_tree.find_nearest(w);g=hit[3]if hit[0]is not None else 100.
     if g<.13:continue
     score=.8*(w-old[f]['wrist']).length+.45*(w-previous_wrist).length
     candidates.append((score,g,arm.rotation_euler.copy(),w))
  if candidates:
   best=min(candidates,key=lambda q:q[0]);rot=best[2];gap=best[1]
  else:rot=old[f]['rot'];gap=None
 key(arm,'rotation_euler',rot,f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();w=arm.matrix_world@W;near=leaf_tree.find_nearest(w);actual_gap=near[3]if near[0]is not None else 100.;at=tree(hand,d);wallhits={n:len(at.overlap(t))for n,t in fixed_trees.items()if at.overlap(t)}
 pagehits=len(at.overlap(leaf_tree));points=geo(leaf,d)[0];q=[view(S,S.camera,x)for x in points];leaf_lower=hinge.matrix_world@V((0,0,-height));leaf_top=hinge.matrix_world.translation.copy()
 # Real page corner/face-center first-hit source visibility, not just a visible empty root.
 visible_hits=sum(first(S.camera,p,d)==leaf.name and 0<=x.x<=1 and 0<=x.y<=1 for p,x in zip(points,q))
 center=hinge.matrix_world@V((0,-thickness/2,-height/2));center_visible=first(S.camera,center,d)==leaf.name;inside=all(0<=x.x<=1 and 0<=x.y<=1 and x.z>0 for x in q)
 if wallhits:issues.append([f,'actual source right arm enters solid wall',wallhits])
 if f in peak and actual_gap>.145:issues.append([f,'source peak actual hand separated from leaf',actual_gap])
 if f not in pulse and (pagehits or actual_gap<.13):issues.append([f,'source release actual wrist/paper overlap or no clearance',pagehits,actual_gap])
 step=(w-previous_wrist).length
 if f!=17 and step>.48:issues.append([f,'new wrist motion step too large',step])
 if not visible_hits and not center_visible:issues.append([f,'actual source paper leaf has no first-visible surface'])
 if not inside:issues.append([f,'source actual leaf cropped',[(x.x,x.y)for x in q]])
 rows.append({'ordinal':f,'source_page_pulse':angles[f],'expected_source_touch':f in pulse,'actual_wrist_world':list(w),'actual_palm_to_page_surface_gap_world':actual_gap,'actual_leaf_top_hinge_world':list(leaf_top),'actual_leaf_bottom_world':list(leaf_lower),'actual_leaf_real_first_hit_corners':visible_hits,'actual_leaf_center_first_hit':center_visible,'actual_page_all_corners_inside':inside,'actual_arm_paper_small_prop_overlap_candidates':pagehits,'actual_wrist_step_world':step,'actual_solid_wall_overlaps':wallhits})
 previous_wrist=w.copy()
for fc in arm.animation_data.action.fcurves:
 if fc.data_path=='rotation_euler':
  for k in fc.keyframe_points:
   if 17<=k.co.x<=36:k.interpolation='LINEAR'
out.with_suffix('.calendar-motion.json').write_text(json.dumps({'status':'actual original source page physical hinge and native right-arm local reach only; no image/whole motion QA or stage approval','prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'source_scope':[17,36],'source_actual_pulse_peak_ordinals':sorted(peak),'actual_source_frame_observations':rows,'issues':issues},indent=2)+'\n')
print('Actual day-count page pulse physical state',len(rows),'frames; issues',len(issues),issues[:8],flush=True);assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
