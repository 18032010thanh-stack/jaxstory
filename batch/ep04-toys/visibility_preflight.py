"""Visibility actually evaluated on each covered output frame, plus full bounds at cut beats.
Preflight diagnostics only; no render or QA/stage PASS. A material actor/prop absence is separately flagged.
"""
import bpy as b,sys,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
S=b.context.scene;O=b.data.objects
roles={
 '01A':('DAD | R6','BabySister','P01 unique carry-size fire engine'),
 '01B':('DAD | R6','P01 unique carry-size fire engine'),
 '01C':('DAD | R6','Redhead','BabySister','First claim sign','P01 unique carry-size fire engine'),
 '01D':('DAD | R6','BabySister','P01 unique carry-size fire engine'),
 '01E':('DAD | R6','Redhead','BabySister','P01 unique carry-size fire engine','First gate sign'),
 '01F':('DAD | R6','Redhead','P01 unique carry-size fire engine'),
 '02A':('DAD | R6','BabySister','Redhead','Second claim sign','P02 red and honey wooden engine'),
 '02B':('DAD | R6','P02 red and honey wooden engine'),
 '02C':('DAD | R6','Unique removable engineer cap'),
 '02D':('DAD | R6',),
 '02E':('DAD | R6','BabySister','P03 withheld licensed teddy bear'),
 '02F':('Redhead','DAD | R6'),
 '02G':('Redhead','Older brother sharing report'),
 '03A':('BabySister','Baby private toy barricade crib'),
 '03B':('BabySister','DAD | R6'),
 '03C':('Redhead','BabySister','DAD | R6'),
 '03D':('BabySister','P01 unique carry-size fire engine'),
 '03E':('BabySister','Baby private toy barricade crib','P01 unique carry-size fire engine'),
 '03F':('BabySister','DAD | R6','Unique removable engineer cap'),
 '03G':('DAD | R6','BabySister','Unique removable engineer cap'),
 '04A':('Redhead','Hand-built blue-roof bus shelter'),
 '04B':('Redhead','Hand-built blue-roof bus shelter'),
 '04C':('Commuter0','Commuter1','Commuter2'),
 '04D':('WindowMom','Redhead'),
 '05A':('Lawn aligned vehicle 00-00','Lawn aligned vehicle 05-04'),
 '05B':('Redhead','Lawn aligned vehicle 00-04'),
 '05C':('DAD | R6',),
 '05D':('DAD | R6','P08 actual street fire pumper'),
 '05E':('RespondingFirefighterA','RespondingFirefighterB','P08 actual street fire pumper'),
 '05F':('BabySister','P08 actual street fire pumper'),
 '05G':('DAD | R6','BabySister','Repeated punchline sign','P08 actual street fire pumper'),
 '05H':('Redhead','DAD | R6','BabySister','P08 actual street fire pumper','P09 full passenger-scale aircraft'),
}
head_names={r:('R6 | Head' if r=='DAD | R6' else r+' | Head') for r in ('Redhead','DAD | R6','BabySister','WindowMom','RespondingFirefighterA','RespondingFirefighterB','Commuter0','Commuter1','Commuter2')}
def group(x):
 if x in head_names:
  return [O[head_names[x]]]
 if x not in O:return []
 o=O[x];return [s for s in [o,*o.children_recursive] if s.type in ('MESH','FONT')]
def project(os,dg):
 v=[]
 for o in os:
  e=o.evaluated_get(dg);v.extend(world_to_camera_view(S,S.camera,e.matrix_world@V(q)) for q in e.bound_box)
 return [[round(min(q[i] for q in v),4),round(max(q[i] for q in v),4)] for i in range(3)] if v else []
markers=sorted(S.timeline_markers,key=lambda k:k.frame)
out,mode=sys.argv[sys.argv.index('--')+1:]
assert mode in ('opening','episode')
n=6 if mode=='opening' else len(markers)
results=[];H=[]
for i,m in enumerate(markers[:n]):
 stop=markers[i+1].frame-1 if i+1<len(markers) else S.frame_end
 s=m.name[:3];record={'shot':m.name,'range':[m.frame,stop],'hidden_candidates':{},'boundary_projection':[]}
 ready={x:group(x) for x in roles[s]}
 for f in range(m.frame,stop+1):
  S.frame_set(f);d=b.context.evaluated_depsgraph_get();assert S.camera==m.camera
  live={}
  for role,objects in ready.items():
   seen=[o for o in objects if not o.evaluated_get(d).hide_render]
   if not seen:record['hidden_candidates'].setdefault(role,[]).append(f)
   live[role]=seen
  if f in {m.frame,m.frame+1,(m.frame+stop)//2,stop-1,stop}:
   record['boundary_projection'].append({'f':f,'role_geometry':{x:project(o,d) for x,o in live.items()}})
 if record['hidden_candidates']:H.append(record['shot'])
 results.append(record)
Path(out).write_text(json.dumps({'scope':'Actual render visibility and full native object bounds, not artist/QA approval or proves every ray unobstructed','shots':results,'absent_required_role_shots':H},indent=2)+'\n')
print('Semantically checked',n,'shots; actual expected-role visibility gaps:',H,flush=True)
