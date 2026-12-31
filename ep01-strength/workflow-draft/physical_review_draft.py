"""Generate useful factual groups for independent S01 physical review, never a PASS.

Run on the safe actual-R10 provider numeric bundle. This does not write the
approval envelope/physical.json, declare intent adjudicated or trigger anything.
"""
import collections,gzip,hashlib,json,sys
from pathlib import Path
r,o=map(Path,sys.argv[1:])
s=lambda name: json.loads((r/name).read_text())
raw=gzip.decompress((r/'native-numeric.json.gz').read_bytes())
n=json.loads(raw)
v=s('actual-candidate-visibility.json')
f=s('actual-face-and-prop-bounds.json')
sha=hashlib.sha256(raw).hexdigest()
assert v['input_numeric_sha256']==sha
assert n['native_sha256']==v['native_sha256']==f['native_sha256']
expected=set(map(str,range(150)))
assert set(v['rows'])==set(n['frames'])==set(n['diagnostics'])==set(n['cinematic'])==expected
assert {j['output_ordinal'] for j in f['rows']}==set(range(150))
proposed={
 ('Left Arm | sculpt','Pine sign handle'):'Original sculpts/parent pivot; wrist-side region aligns to held oversize actual sign handle, not torso/environment.',
 ('Left Hand | sculpt','Pine sign handle'):'Intentional physically held sign; exact per-frame authored palm anchor.',
 ('Pine sign handle','Two-sided ivory sign plate'):'Physical attached handle/board assembly; interlock is not character or architecture penetration.',
 ('Right Arm | sculpt','Fridge lower functional pull'):'Outer projecting actual pull near hand/arm when actively attempting fridge, not opaque cabinet or freezer shell.',
 ('Right Hand | sculpt','Fridge lower functional pull'):'Intentional pull grasp; actual native Tank upper/wrist rotations. Release precedes leaving cabinet.',
 ('Right Hand | sculpt','Fridge projecting grip attachment'):'The separate projecting fixture bracket belongs to that same lower handle held by the native palm; only actual bounded fixture contact, no door/shell/cabinet permission.',
 ('Right Hand | sculpt','toothbrush_body'):'Intended known small actual brush handle contact, bakes source pose and held period via palm anchor. Counter should remain unpenetrated.'
}
groups=collections.defaultdict(lambda:{'visible':[],'render_hidden':[]})
def ranges(vv):
 d=[]
 for z in sorted(set(vv)):
  if d and z==d[-1][1]+1:d[-1][1]=z
  else:d.append([z,z])
 return d
for i, rr in v['rows'].items():
 actual=[tuple(z) for z in n['diagnostics'][i]['intersection_candidates']]
 trace=[tuple(k['actors'])+(k['triangles'],) for k in rr['contacts']]
 assert actual==trace
 for k in rr['contacts']:
  key=tuple(k['actors']); group=groups[key]
  group['render_hidden' if k['lhs_hide_render'] or k['rhs_hide_render'] else 'visible'].append(int(i))
for k,val in groups.items():
 val['proposed_not_approved']='HIDDEN_NOT_PUBLIC_PICTURE' if not val['visible'] else ('SOURCE_INTENTIONAL_CONTACT' if k in proposed else 'UNRESOLVED_VISIBLE_CONTACT')
 val['producer_note']='Observed actual hide_render at all mathematical intersection times.' if not val['visible'] else proposed.get(k,'Needs actual reroute or reviewed contact before release.')
 for field in ('visible','render_hidden'):
  val[field+'_ranges']=ranges(val[field])
  val[field+'_frame_count']=len(val[field])
  del val[field]
frustum=[]
for z in f['rows']:
 for label,q in [('head/hair',z['raw_head_hair_xyxy_depth']),*z['props'].items()]:
  assert q is not None
  if q[0]<=.03 or q[1]<=.03 or q[2]>=.97 or q[3]>=.97:frustum.append([z['output_ordinal'],label,q])
no_containment=[int(i) for i,k in n['cinematic'].items() if k['camera_inside_closed_solid'] or k['near_clip_geometry']]
m={'status':'INDEPENDENT_REVIEW_REQUIRED','scope':[0,149],'native_sha256':n['native_sha256'],'snapshot_sha256':sha,
   'inputs':{'frustum':hashlib.sha256((r/'actual-face-and-prop-bounds.json').read_bytes()).hexdigest(),'visible_overlap':hashlib.sha256((r/'actual-candidate-visibility.json').read_bytes()).hexdigest()},
   'all_actual_pairs':[{'actor':k[0],'art':k[1],**g} for k,g in sorted(groups.items())],
   'actual_frustum_alerts':frustum,'actual_camera_solid_or_near_alerts':no_containment,
   'remaining_checks':'A5/root source and dynamic mute/camera/occlusion, exact grounded poses, continuity/cuts and rendered witness approval remain separate.',
   'do_not_use_as_physical_pass':True}
o.write_text(json.dumps(m,indent=2)+'\n')
