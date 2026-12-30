"""Review the actual packed native timeline in a new isolated Blender process."""
import bpy as b,sys,json,hashlib,os
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[2];D=Path(os.environ['DAD_S07_HELPER_OUTPUT']).resolve();(D/'proof/clean_isolated').mkdir(parents=True,exist_ok=True);sys.path[:0]=[str(P/'scripts')]
from guard import mesh_identity,world_polygon
from s05_cached_guard import RigidNativeGuard
from relink_project_misc import restore
if any(i.get('face_slots_need_relink') for i in b.data.images):restore(Path(os.environ['MISC_DIR']).resolve())
S=b.context.scene;R=b.data.objects['Classroom Teacher'];ID=R['story_role_id'];reg=json.loads((P/'cast/registry.json').read_text())['identities'][ID]
parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'];J={n:b.data.objects[R.name+' '+n] for n in parts};M={n:b.data.objects[R.name+' | '+n]for n in parts};head=M['Head'];head8=next(o for o in R.children_recursive if o.name.startswith('Classroom Teacher | Identical shared approved head'))
assert head8.data==head.data
sig=mesh_identity(R,[(J[n],M[n]) for n in parts]);assert sig==reg['rig_sha256'] and list(R.scale)==reg['scale_fixed']
external=[i.name for i in b.data.images if i.source=='FILE' and i.users and not i.packed_file];assert not external and not b.data.libraries and not b.data.movieclips and not b.data.sounds and not b.data.texts
stage=b.data.objects['S07 self-built classroom world'];solid=[o for o in stage.children if o.type=='MESH' and not o.name.startswith('S07 own floor seam')];floor=b.data.objects['S07 actual solid oak flooring'];seat=b.data.objects['S07 teacher true conforming thigh chair cushion'];desk=b.data.objects['S07 actual main wooden desk top'];paper=b.data.objects['S07 dimensional marked worksheet'];sheet=b.data.objects['S07 actual single marked worksheet carried then rested'];book=b.data.objects['S07 open workbook same physical spine'];bookparts=[o for o in book.children if o.type=='MESH']
g=RigidNativeGuard();rows=[]
def tree(o,de):
 v,p=world_polygon(o,de);return BVHTree.FromPolygons(v,p,all_triangles=False,epsilon=0)
def rv(o,de):return world_polygon(o,de)[0]
def projection(o):q=world_to_camera_view(S,S.camera,o);return [round(q.x,5),round(1-q.y,5)]
for f in range(2017,2068):
 S.frame_set(f-2016);b.context.view_layer.update();de=b.context.evaluated_depsgraph_get()
 active=[h for h in (head,head8) if not h.hide_render];assert len(active)==1
 code=47 if f<2035 else 8;img=active[0].active_material.node_tree.nodes.active.image.name
 assert (code==47 and 'Misc_47' in img) or (code==8 and 'Misc8' in img),(f,img)
 actors=[(ID,o)for o in R.children_recursive if o.type=='MESH' and not o.hide_render]
 hits=g.scene(de,actors,solid,f,tol=.006);assert not hits,(f,hits[:3])
 FT=tree(floor,de);ST=tree(seat,de);DT=tree(next(o for o in bookparts if 'raised left page' in o.name),de)
 support=[]
 for n in ('Left Leg','Right Leg'):
  footparts=[M[n]]+[o for o in J[n].children_recursive if o.type=='MESH' and 'Fixed shoe outsole' in o.name]
  verts=[v for o in footparts for v in rv(o,de)];minimum=min(v.z for v in verts);rays=[]
  for p in verts:
   if abs(p.z-minimum)>.002:continue
   hit,*_=FT.ray_cast(p+V((0,0,.02)),V((0,0,-1)),.12)
   if hit is not None:rays.append(p.z-hit.z)
  p=J[n].matrix_world@V((0,.5,-.36));hit,*_=ST.ray_cast(p+V((0,0,.02)),V((0,0,-1)),.15);assert hit is not None
  gap=float(p.z-hit.z);assert rays and abs(minimum-.002)<.005 and abs(gap-.002)<.005,(f,n,minimum,gap)
  support.append({'leg':n,'original_sole_rays':len(rays),'minimum_ground_gap':minimum,'actual_thigh_seat_ray_gap':gap})
 pv=rv(paper,de);paperBottom=min(v.z for v in pv);bookLeft=next(o for o in bookparts if 'raised left page' in o.name);bookTop=max(v.z for v in rv(bookLeft,de));gap=paperBottom-bookTop
 holder=None
 if f<=2042:
  holder=(sheet.matrix_world@V((-.37,.50,.010))-(J['Left Arm'].matrix_world@V((-.5,.5,-1.70)))).length
  assert holder<1e-5
 elif f>=2044:
  assert abs(gap-.001)<.005
 assert gap>=-.006
 if f>=2044:
  passed=0
  for p in pv:
   if abs(p.z-paperBottom)<.002:
    hit,*_=DT.ray_cast(p+V((0,0,.02)),V((0,0,-1)),.13);passed+=hit is not None
  assert passed>=4
 for o in bookparts:
  assert not tree(paper,de).overlap(tree(o,de))
  assert all(not tree(M[n],de).overlap(tree(o,de)) for n in ('Left Arm','Right Arm')),(f,o.name)
 a=tree(active[0],de)
 assert all(not a.overlap(tree(M[n],de)) for n in ('Left Arm','Right Arm'))
 eye=projection(J['Head'].matrix_world@V((0,-.558,.73)))
 hand=projection(J['Left Arm'].matrix_world@V((-.5,0,-1.7)))
 rows.append(dict(frame=f,role=ID,misc=code,active_exact_mesh=active[0].name,structure_hits=0,head_arm_hits=0,support=support,paper_bottom_gap=gap,worksheet_holder_error=holder,eye_screen=eye,hand_screen=hand,worksheet_screen=projection(sheet.location),workbook_screen=projection(book.location)))
for f in (2017,2035,2037,2040,2042,2044,2053,2067):
 S.frame_set(f-2016);b.context.view_layer.update();S.render.filepath=str(D/'proof/clean_isolated'/f'f{f}.png');b.ops.render.render(write_still=True)
(D/'proof/loaded_native.json').write_text(json.dumps(dict(native_range=[2017,2067],native_count=len(rows),immutable_rig_sha256=sig,role=ID,packed_no_external_images=not external,linked_libraries=[],checked_solid_count=len(solid),all_native_physical_clear=True,rows=rows),indent=2)+'\n')
print('Clean loaded native 51/51 all physical clear; representative stills rendered')
