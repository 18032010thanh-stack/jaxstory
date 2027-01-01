"""Actor-excluded actual surface ray study using evaluated mesh-specific ray casts; no rendering."""
from mathutils import Vector
import bpy as b,json,pathlib,math,sys
P=pathlib.Path.cwd();S=b.context.scene
out=[];J=pathlib.Path(b.data.filepath).parent
for f in range(1,135):
 S.frame_set(f);deps=b.context.evaluated_depsgraph_get();row=dict(f=f,ordinal=f+906,contacts={})
 if f<47:surfaces=[o for o in S.objects if o.name.startswith(('stair tread cap','room subfloor'))]; ws=['Mom']
 elif f<71:surfaces=[o for o in S.objects if o.name.startswith(('floorboard','room subfloor','stair tread cap'))];ws=['Mom']
 elif f<103:surfaces=[o for o in S.objects if o.name.startswith('Seat cushion')];ws=['Redhead','Mom','Grandpa']
 else:surfaces=[S.objects['passage floor']];ws=['Redhead','Mom','Grandpa']
 surfaces=[o.evaluated_get(deps) for o in surfaces]
 targets=[]
 for o in surfaces:
  bound=[o.matrix_world@Vector(c) for c in o.bound_box];targets.append((o,[min(p.x for p in bound),max(p.x for p in bound),min(p.y for p in bound),max(p.y for p in bound),max(p.z for p in bound)],o.matrix_world.inverted()))
 for w in ws:
  feet=[]
  for side in ['Left','Right']:
   foot=S.objects[w+' | '+side+' Leg'].evaluated_get(deps);least=None
   for j,v in enumerate(foot.data.vertices):
    p=foot.matrix_world@v.co;hit=None
    for o,bb,inv in targets:
     if not (bb[0]-.0001<=p.x<=bb[1]+.0001 and bb[2]-.0001<=p.y<=bb[3]+.0001):continue
     origin=Vector((p.x,p.y,bb[4]+.5))
     good,loc,_,_=o.ray_cast(inv@origin,inv.to_3x3()@Vector((0,0,-1)))
     if not good:continue
     z=(o.matrix_world@loc).z
     if hit is None or z>hit[0]:hit=(z,o.name)
    if hit and (least is None or p.z-hit[0]<least['gap']):
     least=dict(vertex=j,gap=float(p.z-hit[0]),surface=hit[1],xyz=[round(n,6) for n in p])
   feet.append(least)
  row['contacts'][w]=feet
 out.append(row)
(J/'surface-contacts.json').write_text(json.dumps(out,separators=(',',':')))
for lo,hi in [(1,46),(47,70),(71,102),(103,134)]:
 for w in set(w for d in out[lo-1:hi] for w in d['contacts']):
  data=[(d['f'],k,v['gap'],v['surface']) for d in out[lo-1:hi] for k,v in enumerate(d['contacts'][w]) if v]
  print(lo,hi,w,'lowest all',min(data,key=lambda x:x[2]),'worst both un/supported',max(min(v['gap'] for v in d['contacts'][w] if v) for d in out[lo-1:hi]))
