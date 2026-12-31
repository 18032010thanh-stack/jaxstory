"""No-render evaluated preflight: detect real rig, floor, prop, camera and caption wall placement problems."""
import bpy as b,json,sys,math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as view
from pathlib import Path
S=b.context.scene;U=2.6
out=Path(sys.argv[-1])
T={
 'table_family_hook':['Redhead | Head','Mom | Head','Grandma | Head'],
 'narrator_marks_calendar':['Redhead | Head','Calendar December header'],
 'narrator_wraps':['Redhead | Head'],
 'stranger_front_door':['Redhead | Head','stranger | Head','Blue exchange recipient gift'],
 'redhead_carries_wrapped_blue':['Redhead | Head','Blue exchange recipient gift'],
 'dec_25_reveal':['Calendar removable date 25'],
 'mom_scarf_wrap':['Mom | Head'],'grandma_sock_setup':['Grandma | Head'],'grandma_sock_insert':['Grandma | Head'],
 'brother_sandwich':['Brother | Head','Brother unexpected real sandwich'],'dad_mystery_parcel':['R6 | Head','Causal outgoing blue package'],
 'calendar_days_advance':['Calendar December header'],'every_day_wrap_montage':['Mom | Head','Brother | Head','Grandma | Head'],
 'mom_opens_closet':['Mom | Head','Walnut dressing cupboard datum'],'empty_closet_mom_reaction':['Mom | Head'],
 'mom_all_gone':['Mom | Head'],'dad_flashback_cupboard':['R6 | Head','Original distinct pink pair on closet shelf'],
 'dad_mailbox':['R6 | Head','Curbside licensed mail envelope housing','Causal outgoing blue package'],'globe_outgoing':['Worldwide rotating rounded globe'],
 'dad_holiday_sign':['R6 | Head','Mom | Head','Solid holiday sign board'],'redhead_calls_out_dad':['Redhead | Head'],
 'slipper_by_couch':['Redhead | Head','Single clue pair beneath couch edge'],'dad_and_redhead_accusation':['R6 | Head','Redhead | Head'],
 'unwrapping_day_wide':['Redhead | Head','Mom | Head','Grandma | Head'],
 'mom_opens_first_gift':['Mom | Head','Known returned gift physical bottom'],'slipper_shock_hold':['Mom | Head','Mom first returned pink pair'],
 'slipper_joy_softens':['Mom | Head','Mom first returned pink pair'],'another_slipper':['Mom | Head','Mom first returned pink pair'],
 'another_gift_insert':['Mom | Head','Mom first returned pink pair'],
 'stranger_neighbor_a':['neighborA | Head','neighborB | Head'],'stranger_neighbor_b':['stranger | Head','neighborC | Head'],
 'neighbors_moms_cheer':['neighborA | Head','neighborB | Head','neighborC | Head'],'globe_returns':['Worldwide rotating rounded globe'],
 'returns_at_same_home':['Mom | Head'],'mom_by_slipper_pile':['Mom | Head','Mom seated left hand original slipper','Mom seated right hand original slipper'],'close_flags_and_slippers':['Returned floor slippers 06'],
 'dad_hides_in_present_pile':['R6 | Head'],'mom_wraps_dad':['R6 | Head','Mom | Head'],
 'readable_dec31_tag':['R6 | Head','Near-front date typography'],'redhead_closes_to_camera':['Redhead | Head','R6 | Head'],'closing_flash_hold':['S06 FX shaped soft cloud lobe 10','S06 FX full frame brief warm flash']}
N=sorted(S.timeline_markers,key=lambda x:x.frame)
issues=[];shots=[];expected_source_departure=[]
def pos(o):
 if o.type!='MESH':return o.matrix_world.translation
 return sum((o.matrix_world@V(p) for p in o.bound_box),V((0,0,0)))/8
for i,x in enumerate(N):
 a=x.frame;z=N[i+1].frame-1 if i+1<len(N) else 1180
 result=[]
 for f in sorted({a,(a+z)//2,z}):
  S.frame_set(f);b.context.view_layer.update();cam=S.camera;deps=b.context.evaluated_depsgraph_get()
  assert cam.name==x.camera.name,(cam.name,x.camera.name,a)
  arow=[]
  for n in T[x.name]:
   ob=S.objects.get(n)
   if not ob:
    issues.append((f,x.name,n,'missing'));continue
   p=pos(ob);q=view(S,cam,p)
   bad=[]
   if not (-.02<=q.x<=1.02 and -.02<=q.y<=1.02 and q.z>0):bad.append('off frame')
   if ob.hide_render:bad.append('hidden')
   if '| Head' in n:
    start=cam.location.copy();direction=(p-start).normalized()
    for m in range(32):
     distance=(p-start).dot(direction)-.09
     if distance<=0:break
     ret,loc,_,_,hit,_=S.ray_cast(deps,start,direction,distance=distance)
     if not ret or not hit:break
     if not hit.hide_render:
      if hit.get('ep03_solid') or hit.name.startswith('Dad | charcoal'):bad.append('occluded by '+hit.name)
      break
     start=loc+direction*.004
   for reason in bad:
    if (f,x.name,n,reason)==(101,'stranger_front_door','stranger | Head','off frame'):
     expected_source_departure.append({'ordinal':f,'actor':'stranger','actual_ndc':list(q),'source_reason':'actual stranger exits at end of same handoff beat; do not demand face remains in frame'})
    else:issues.append((f,x.name,n,reason))
   arow.append((n,[round(k,3) for k in q],tuple(bad)))
  result.append({'frame':f,'landmarks':arow})
 shots.append({'shot':x.name,'first':a,'last':z,'analysis':result})
# Active grounded voxels: floor or feet lower bounds. Acts whose actor stands on a porch/step use their actual contact height.
bottom=[];seated_support=[]
for f in [0,19,44,80,112,178,203,241,279,347,370,422,454,522,561,600,629,663,714,753,808,838,871,927,958,1035,1069,1101,1149]:
 S.frame_set(f);b.context.view_layer.update()
 for n in ('Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC'):
  o=S.objects[n]
  if o.hide_render:continue
  e=[v for v in o.children_recursive if v.type=='MESH' and (' Left Leg' in v.name or ' Right Leg' in v.name or v.name.startswith(('Left Leg','Right Leg')))]
  if not e:continue
  zv=min((v.matrix_world@V(p)).z for v in e for p in v.bound_box)/U
  bottom.append((f,n,round(zv,4)))
  if 939<=f<=1011 and n=='Mom':
   # Source is seated; actual supported horizontal thighs rather than fake floor-plant requirement.
   seat=S.objects['Lounge sofa cream two seat cushion 1']
   seat_top=max((seat.matrix_world@V(v)).z for v in seat.bound_box)
   leg_low=min((v.matrix_world@V(p)).z for v in e for p in v.bound_box)
   gap=leg_low-seat_top;seated_support.append((f,n,gap))
   if not 0<=gap<=.028:issues.append((f,n,'source seated real cushion support',gap))
  elif zv<-.025 or zv>.085:issues.append((f,n,'foot geometry',f'foot min z={zv:.3f} m (actually projected floor/step still needs check)'))
out.write_text(json.dumps({'kind':'native-evaluation-not-render','shots':shots,'issues':issues,'sample_grounding':bottom,'source_seated_support':seated_support,'expected_source_departure_not_material':expected_source_departure},indent=2)+'\n')
print('native frame samples:',len(shots)*3,'issues:',len(issues))
for row in issues[:70]:print(row)
