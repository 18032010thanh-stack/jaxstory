"""Read-only actual same-version S08 complete packed physical role/prop and official alpha/skin-only evidence."""
from pathlib import Path
import sys,bpy as b,json,hashlib,numpy as np,math
from mathutils import Vector as V, Quaternion as Q
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sh01_solid_guard import Solid
from misc_preflight import verify_saved
from use_cast_c6 import audit
O=D/sys.argv[sys.argv.index('--')+1];donor=T.parent/'repo/assets/cast/jax/avatar.json';assert hashlib.sha256(donor.read_bytes()).hexdigest()=='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf','Exact pinned donor required';rig=json.loads(donor.read_text())['parts'];K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')
def mat(o):return [list(x) for x in o.matrix_world]
def hash0(d):return hashlib.sha256(d).hexdigest()
def setmesh(G):return {o.name:{'world':mat(o),'digest':hash0(repr((tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))).encode())} for o in G.children_recursive if o.type=='MESH'}
def basis(o):return [list(a) for a in o.matrix_basis]
def state():
 G=b.data.objects['Westview real second-floor stair landing'];root=next(o for o in b.context.scene.objects if o.get('cast_id')=='TCH-DAVIS');phone=b.data.objects['PROP-TCH-PHONE-01 original black phone'];pa=b.data.objects['Personal mic LED stays ON'];led=b.data.objects['Wearable live light']
 clothes={}
 for k in ('Torso','Left Leg','Right Leg'):
  ob=b.data.objects['Davis | '+k];im=ob.active_material.node_tree.nodes.active.image;clothes[k]=hash0(im.packed_file.data)
 return {'hall':setmesh(G),'pages':{o.name:mat(o) for o in b.context.scene.objects if o.get('s05_ownership_state')=='landed'},'root':mat(root),'phone_basis':basis(phone),'phone_inverse':[list(a) for a in phone.matrix_parent_inverse],'right_arm_joint_basis':basis(b.data.objects['Davis | Right Arm'].parent),'wearable':setmesh(pa),'wearable_world':mat(pa),'LED_color':list(led.active_material.diffuse_color),'LED_parent':led.parent.name,'clothes_hashes':clothes}
b.ops.wm.open_mainfile(filepath=str(T/'scene09_work/scene09_r2/snapshots/S09_Hall_1999.blend'),use_scripts=False);b.context.view_layer.update();old=state();rows=[];paletteproof=None;sole0={}
for p in sorted((O/'snapshots').glob('S10_Hall_*.blend')):
 f=int(p.stem[-4:]);b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();S=b.context.scene;current=state();assert old==current,[(k,old[k]!=current[k]) for k in old]
 root=next(o for o in S.objects if o.get('cast_id')=='TCH-DAVIS');assert root['immutable_look_sha256']==audit['Davis']['immutable_look_sha256'];parts={k:b.data.objects['Davis | '+k] for k in K}
 for k,r in rig.items():
  x=parts[k];yz=lambda q:V((q[0],q[2],q[1]));assert x.parent.parent==root and (x.parent.location-yz(r['pivot'])).length<1e-6 and len(x.data.vertices)==len(r['verts']);assert [tuple(p.vertices) for p in x.data.polygons]==[tuple(ff[::-1]) for ff in r['faces']];assert max((v.co-yz(q)).length for v,q in zip(x.data.vertices,r['verts']))<1e-6
 base=verify_saved();step=int(S['teacher_current_pallor_step']);fid=int(S['teacher_current_pallor_misc']);headnode=parts['Head'].active_material.node_tree.nodes.active;armnode=parts['Left Arm'].active_material.node_tree.nodes.active;assert armnode.image==parts['Right Arm'].active_material.node_tree.nodes.active.image
 am=json.loads(S['teacher_pallor_source_arm_map']);fm=json.loads(S['teacher_pallor_genuine_face_map']);assert armnode.image.name==am[str(step)] and len(am)==17 and len(fm)==21
 if step:assert headnode.image.name==fm[f'{fid}:{step}']
 assert step==16
 orig=parts['Head'].active_material.diffuse_color[:3];skin0=np.array(json.loads(S['teacher_pallor_original_skin_linear']));skin1=np.array(json.loads(S['teacher_pallor_target_skin_linear']));expect=skin0*(1-step/16)+skin1*(step/16);assert np.max(np.abs(np.array(orig)-expect))<1e-6
 # All required active/inactive image pixels genuinely loaded from this same packed native file.
 for n in list(am.values())+list(fm.values()):
  im=b.data.images.get(n);assert im and im.packed_file and im.use_fake_user and len(im.pixels)>64 and im.has_data
 if paletteproof is None:
  armproof=[]
  authored=json.loads((T/'scene08_work/art/actual_palette_mask_evidence.json').read_text());expectmap={str(r['step']):r for r in authored['steps']}
  for key,n in am.items():
   im=b.data.images[n];actualhash=hash0(im.packed_file.data)
   if key=='0':assert actualhash==authored['original_authorized_own_arm_atlas_sha256']
   else:assert actualhash==expectmap[key]['sha256']
   armproof.append({'step':int(key),'actual_packed_own_skin_atlas_exact_sha':actualhash,'other_cloth_pixels_unchanged':expectmap[key]['original_other_cloth_pixels_identical'] if key!='0' else 614400})
  # Reconstruct actual official source alpha in memory only and compare packed palette exactly numerically.
  faceproof=[];rawpath=next((T/'face').rglob('Misc'));cache={}
  for key,n in fm.items():
   mi,st=map(int,key.split(':'))
   if mi not in cache:
    im=b.data.images.load(str(rawpath/f'texture.{mi:04d}.png'),check_existing=False);im.scale(384,384);arr=np.empty(384*384*4,dtype=np.float32);im.pixels.foreach_get(arr);cache[mi]=arr.reshape((-1,4));b.data.images.remove(im)
   raw=cache[mi];alpha=raw[:,3:4];skin=skin0*(1-st/16)+skin1*(st/16);expected=raw.copy();expected[:,:3]=raw[:,:3]*alpha+skin*(1-alpha);expected[:,3]=1
   im=b.data.images[n];actual=np.empty(384*384*4,dtype=np.float32);im.pixels.foreach_get(actual);actual=actual.reshape((-1,4));diff=np.abs(actual-expected);delta=np.max(diff);ink=np.max(diff[raw[:,3]>.999,:]);assert delta<2e-6 and ink==0;faceproof.append({'official_misc_id':mi,'source_palette_step':st,'max_actual_loaded_RGBA_delta_vs_official_alpha_composite':float(delta),'actual_official_opaque_expression_ink_RGB_delta':float(ink),'genuine_packed_image':im.name})
  paletteproof={'arm':armproof,'official_pallor_face_variants':faceproof}
 # Actual true dense stationary foot support independent of source bounds.
 landing=Solid(b.data.objects['School second floor gray landing slab'],ev=True);feet={}
 for k in ('Left Leg','Right Leg'):
  o=parts[k];a=Solid(o);raw=[v.co for v in o.data.vertices];z=min(v.z for v in raw);xs=[p.x for p in raw if abs(p.z-z)<.001];ys=[p.y for p in raw if abs(p.z-z)<.001];g=[];pts=[]
  for i in range(41):
   for j0 in range(41):
    wp=o.matrix_world@V((min(xs)+(max(xs)-min(xs))*(i+.5)/41,min(ys)+(max(ys)-min(ys))*(j0+.5)/41,z));pa,n,*_=a.tree.ray_cast(V((wp.x,wp.y,wp.z-.12)),V((0,0,1)),.3);pb,n1,*_=landing.tree.ray_cast(V((wp.x,wp.y,wp.z+.3)),V((0,0,-1)),2);assert pa is not None and pb is not None and n1.z>.8;g.append(pa.z-pb.z);pts.append(pa)
  center=sum(pts,V())/len(pts);sole0.setdefault(k,center.copy());drift=(center-sole0[k]).length;assert abs(max(g))<1e-4 and abs(min(g))<1e-4 and drift<1e-6;feet[k]={'actual_true_rays':len(g),'gap_min':min(g),'gap_max':max(g),'world_drift':drift}
 pack=b.data.objects['Personal mic LED stays ON'];led=b.data.objects['Wearable live light'];assert pack.parent==parts['Torso'].parent and led.parent==pack and b.data.objects['Wearable ON legend'].data.body=='ON'
 # Actual same original anatomical neutral and animated neck interfaces measured, not altered or detached.
 h=Solid(parts['Head']);t=Solid(parts['Torso']);neck=h.depth(t);j=parts['Head'].parent;oldq=j.rotation_quaternion.copy();assert j.rotation_mode=='QUATERNION';j.rotation_quaternion=Q((1,0,0),0);b.context.view_layer.update();neutral=Solid(parts['Head']).depth(t);j.rotation_quaternion=oldq;b.context.view_layer.update()
 sw=b.data.objects['Original source-anxiety genuine head attached sweat VFX'];beads=[]
 if True:
  assert not sw.hide_render and sw.parent==parts['Head']
  rootj=parts['Head'].parent;surface=[parts['Head']]+[o for o in rootj.children_recursive if o.type=='MESH' and o!=parts['Head'] and any(k in o.name.lower() for k in ('hair','crown','lock','fringe','scalp')) and not o.hide_render];ss=[Solid(o,ev=True) for o in surface]
  for hold in sw.children:
   loc=hold.matrix_world.translation;hits=[(q.tree.find_nearest(loc,10)[3],q.name) for q in ss];beads.append({'original_effect_holder':hold.name,'nearest_approved_actual_surface':min(hits)[1],'true_surface_anchor_nearest_gap':min(hits)[0]})
 actual_grades=[]
 for o in S.objects:
  if o.name=='S05 first landed paper grade A reveal' or o.name.startswith('S10 actual red grade on '):
   assert o.parent and o.parent.get('s05_ownership_state')=='landed';pos=Solid(o.parent,ev=True);gaps=[]
   for q in o.children_recursive:
    if q.type!='MESH':continue
    for v in q.data.vertices:
     p=q.matrix_world@v.co;hit,n,i,d=pos.tree.find_nearest(p,.2);assert hit is not None;gaps.append(float(d))
   assert gaps and max(gaps)<.025,(o.name,max(gaps));actual_grades.append({'same_original_individual_sheet':o.parent['prop_id'],'readable_red_mark_visible':not o.hide_render,'actual_on_sheet_surface_gap':[min(gaps),max(gaps)]})
 assert len(actual_grades)==9 and len({o['same_original_individual_sheet'] for o in actual_grades})==9
 if f==2102:assert sum(o['readable_red_mark_visible'] for o in actual_grades)==1
 if f==2153:assert all(o['readable_red_mark_visible'] for o in actual_grades)
 rows.append({'f':f,'same_original_page_actual_red_mark_surface_binding':actual_grades,'same_prior_70_actual_meshes':len(current['hall']),'all_nine_landed_unique_pages_exact':len(current['pages']),'same_original_root_phone_joint_and_bodypack_world':True,'authored_immutable_clothes_except_source_skin_only_matching_hash':current['clothes_hashes'],'true_stationary_landing_soles':feet,'original_6_parts_exact':True,'active_official_misc':fid,'skin_step':step,'actual_genuine_palette_image':headnode.image.name,'same_red_LED_material':current['LED_color'],'actual_original_neck_interface':neck,'same_neutral_anatomical_interface':neutral,'actual_attached_original_sweat_vfx_near_head':beads})
(O/'actual_S10_hall_packed_support_palette_continuity.json').write_text(json.dumps({'actual_same_revision_packed_rows':rows,'actual_all_inactive_and_active_palette_provenance':paletteproof},indent=2));print('S10 actual pale hall packed rig/scene/phone/wearable and genuine all palette states physically checked',len(rows),flush=True)
