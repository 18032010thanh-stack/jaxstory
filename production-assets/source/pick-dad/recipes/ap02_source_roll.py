"""Exact native cosmetic clearance: rotate stock sleeve cross-section around
actual held/gesture palm endpoint, not whole arm travel, no body/hair edits."""
import bpy as b,math,json
from mathutils import Vector as V,Quaternion as Q
from guard import scene_hits
P=b.data.objects
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def angle(side,f):
 if side=='Right':
  if f<623:return 60*sm((f-580)/11)
  return 60*(1-sm((f-689)/11)) if f<=700 else 0
 return 30*sm((f-736)/5) if f>=736 else 0
def apply(first,last):
 S=b.context.scene;old={};world={};js={s:P['Applicant 2 '+s+' Arm'] for s in ('Left','Right')};palm={s:V((-.50 if s=='Left' else .50,0,-1.485)) for s in js}
 for f in range(first,last+1):
  S.frame_set(f-first+1);b.context.view_layer.update()
  for s,j in js.items():old[(f,s)]=j.rotation_quaternion.copy();world[(f,s)]=j.matrix_world@palm[s]
 for j in js.values():
  if j.animation_data:j.animation_data_clear()
 for f in range(first,last+1):
  n=f-first+1;S.frame_set(n)
  for s,j in js.items():
   j.rotation_quaternion=old[(f,s)]@Q(palm[s].normalized(),math.radians(angle(s,f)));j.keyframe_insert(data_path='rotation_quaternion',frame=n)
 for j in js.values():
  for fc in j.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 # Verify actual palm endpoint + source original body motion and three physical
 # collision groups every native frame before allowing render.
 solids=[o for o in S.objects if o.type=='MESH' and o.name.startswith(('West wall','Overhead door infill','Window top infill','Window under infill','Window right infill','Warm ceiling','White door lintel','Outer white door jamb','Inner white door jamb','Red stained oak','SC07 own window wall','SC07 cream side wall','SC07 far cream witness wall','SC03 Back cream wall','SC05 built adjoining cream wall','Built solid table top','Blue cloth / hanging front','Own red padded swivel chair back','Sofa hardwood base','Sofa tall frame','SC07 bookcase upright','SC07 bookcase shelf','SC07 true deep shaft solid','SC07 coherent moving oak leaf plank','SC07 true moving leaf solid wood backing','SC07 clean fixed oak aperture edge','S03 own right window wall'))]
 A=[('PD_AP02 ARM',P['Applicant 2 | '+s+' Arm']) for s in js];root=P['Applicant 2'];rows=[];env=[];selfhit=[]
 for f in range(first,last+1):
  S.frame_set(f-first+1);b.context.view_layer.update();de=b.context.evaluated_depsgraph_get();heads=[o for o in root.children_recursive if o.type=='MESH' and not o.hide_render and (' | Head' in o.name or 'Identical approved head /' in o.name or 'Identical head geometry /' in o.name)]
  env+=scene_hits(de,A,solids,f);selfhit+=scene_hits(de,A,heads,f);selfhit+=scene_hits(de,[A[0]],[A[1][1]],f)
  rows.append(dict(f=f,roll={s:angle(s,f) for s in js},true_palm_world_error=max((j.matrix_world@palm[s]-world[(f,s)]).length for s,j in js.items())))
 r=dict(range=[first,last],rows=rows,env=env,own_head_or_arm=selfhit)
 print('AP02 source roll',first,last,'palm exact',max(z['true_palm_world_error'] for z in rows),'env',len(env),'own',len(selfhit),env[:3],selfhit[:3],flush=True)
 assert not env and not selfhit and max(z['true_palm_world_error'] for z in rows)<1e-5
 return r
