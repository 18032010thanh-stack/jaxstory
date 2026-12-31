"""R27 hook-only genuine canonical shade recovery: existing physically plausible neutral soft light bracket.
No new geometry, actor, face, wardrobe, texture, camera, prop, action, source, render or extra duration.
Selected B only from evaluated current source receiver normals/actual emitter soft-shadow ray proxy.
The scope returns every original light source state precisely at f17, including accepted49/90/148.
"""
import bpy as b,sys,json,hashlib
from pathlib import Path
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end>=163 and not out.exists()
H,W,E,P,N,SUN=('Family honey ceiling softbox','Family window wash','Family soft reading edge','Porch indirect fill','Neighbor afternoon bounce','Late afternoon broad sun')
B={H:(.45,(.98,1.,.94)),W:(.63,(.94,1.,.96)),E:(.50,(1.,.99,.95)),P:(.80,(.96,1.,1.)),N:(.85,(1.,.98,.95)),SUN:(.60,(1.,1.,.98))}
all_lights={q.name:q for q in O if q.type=='LIGHT'};assert set(B)<=set(all_lights)
L={n:all_lights[n]for n in B}
def st(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def state(f):
 d=st(f);record={}
 for n,o in all_lights.items():
  e=o.evaluated_get(d);record[n]={'energy':float(e.data.energy),'color':list(e.data.color),'matrix':[list(q)for q in e.matrix_world],'hide_render':bool(e.hide_render),'type':e.data.type}
 return record
# Actual whole opening frame-state snapshot; exact old source prior key state within current provider build.
original={str(f):state(f)for f in range(164)}
# Only existing lights: source original f0..16 constant preconditions. No source face/body material changes.
for n,(mult,col) in B.items():
 o=L[n];D=o.data;base=original['0'][n];resume=original['17'][n]
 assert all(original[str(f)][n]==base for f in range(17)),('source actual lighting not constant here',n)
 if D.animation_data and D.animation_data.action:
  for fc in D.animation_data.action.fcurves:
   if fc.data_path not in ('energy','color'):continue
   for j in reversed(range(len(fc.keyframe_points))):
    if 0<=fc.keyframe_points[j].co.x<=17:fc.keyframe_points.remove(fc.keyframe_points[j],fast=True)
   fc.update()
 for f,en,c in ((0,base['energy']*mult,col),(16,base['energy']*mult,col),(17,resume['energy'],resume['color'])):
  st(f);D.energy=en;D.color=c;D.keyframe_insert('energy',frame=f);D.keyframe_insert('color',frame=f)
 for fc in D.animation_data.action.fcurves:
  if fc.data_path in ('energy','color'):
   for k in fc.keyframe_points:
    if 0<=k.co.x<=17:k.interpolation='CONSTANT'
# Source outside-frame exact restore, use actual loaded evaluated values not a claim from keys.
current={str(f):state(f)for f in range(164)};issues=[]
for f in range(164):
 for n,(mult,col) in B.items():
  a=original[str(f)][n];z=current[str(f)][n]
  if any(a[k]!=z[k]for k in ('matrix','hide_render','type')):issues.append([f,n,'light transform/type or visibility changed'])
  if f>=17 and z!=a:issues.append([f,n,'non-hook accepted light/scene state changed'])
  if f<17 and (abs(z['energy']-a['energy']*mult)>max(1e-5,a['energy']*1e-6)or any(abs(x-y)>1e-6 for x,y in zip(z['color'],col))):issues.append([f,n,'hook authored direct light value differs'])
for f in range(164):
 for n in set(all_lights)-set(B):
  if original[str(f)][n]!=current[str(f)][n]:issues.append([f,n,'unrelated unscoped light changed'])
assert not issues,issues[:8]
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
result={'status':'actual current authored prior vs selected balanced light states, exact outside hook restore; no rendering/independent visual approval','prior_native_sha256':hashlib.sha256(Path(sys.argv[sys.argv.index('-b')+1]).read_bytes()).hexdigest() if '-b'in sys.argv else None,'actual_after_native_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source_hook_ordinals':[0,16],'selected_balanced_light_definitions':B,'actual_before':original,'actual_after':current,'unscoped_unrelated_light_names_unchanged':sorted(set(all_lights)-set(B)),'non_hook_147_exact_original_light_frames':all(original[str(f)]==current[str(f)]for f in range(17,164)),'issues':issues}
out.with_suffix('.shade-light-source.json').write_text(json.dumps(result,indent=2)+'\n');print('Actual hook source existing six lights only; outside17–163 all147 exact; no render')
