"""Numerical reopened-scene probe only. This never renders and cannot grant movie PASS."""
import bpy as b, json, sys, math
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
from math import sqrt
S=b.context.scene
report=Path(sys.argv[sys.argv.index('--')+1])
root=b.data.objects
req=['Redhead','DAD | R6','BabySister','WindowMom','RespondingFirefighterA','RespondingFirefighterB','P01 unique carry-size fire engine','P02 red and honey wooden engine','P08 actual street fire pumper','P09 full passenger-scale aircraft']
assert [S.render.resolution_x,S.render.resolution_y,S.render.fps,S.render.fps_base,S.frame_start,S.frame_end]==[1080,1920,30,1,1,1200]
assert all(x in root for x in req)
dad=root[req[1]];red=root[req[0]];baby=root[req[2]]
rig=[(x.name,x.parent and x.parent.name,[list(q) for q in x.matrix_local]) for x in dad.data.bones]
def position(n,t=None):
 o=root[n];return o.matrix_world.translation
def D(side):
 return dad.matrix_world@dad.pose.bones[side+' Hand'].matrix@V((-.261 if side=='Right' else .261,.270,-.027))
def palm(role,side):
 a=root[role+' '+side+' Arm'];o=next(x for x in a.children if x.type=='MESH');return a.matrix_world@(o.location+V((0,0,-.83)))
def box(o,dg):
 vs=[]
 for part in [o,*o.children_recursive]:
  if part.type not in ('MESH','FONT') or part.hide_render:continue
  e=part.evaluated_get(dg);vs.extend(e.matrix_world@V(q) for q in e.bound_box)
 return vs
def bbox(vs):
 return [[round(min(v[i] for v in vs),4),round(max(v[i] for v in vs),4)] for i in range(3)] if vs else None
def getproj(n,dg):
 o=root[n];vs=box(o,dg);p=[world_to_camera_view(S,S.camera,v) for v in vs]
 return {'world':bbox(vs),'project':bbox(p),'visible_object_state':bool(vs)}
def snap(c):
 if isinstance(c,float):return round(c,4)
 return [round(i,4) for i in c]
targets={
 '01A': ['DAD | R6','BabySister','P01 unique carry-size fire engine'],
 '01B': ['DAD | R6','P01 unique carry-size fire engine'],
 '01C': ['DAD | R6','Redhead','BabySister','First claim sign'],
 '01D': ['DAD | R6','BabySister','P01 unique carry-size fire engine'],
 '01E': ['DAD | R6','P01 unique carry-size fire engine','First gate sign'],
 '01F': ['DAD | R6','Redhead','P01 unique carry-size fire engine'],
 '02A': ['DAD | R6','BabySister','Redhead','P02 red and honey wooden engine','Second claim sign'],
 '02B': ['DAD | R6','P02 red and honey wooden engine'],
 '02C': ['DAD | R6','Unique removable engineer cap'],
 '02D': ['DAD | R6','Redhead','BabySister'],
 '02E': ['DAD | R6','BabySister','P03 withheld licensed teddy bear'],
 '02F': ['Redhead','DAD | R6'],
 '02G': ['Redhead','Older brother sharing report'],
 '03A': ['BabySister','Baby private toy barricade crib'],
 '03B': ['DAD | R6','BabySister'],
 '03C': ['Redhead','DAD | R6'],
 '03D': ['BabySister','P01 unique carry-size fire engine'],
 '03E': ['BabySister','P01 unique carry-size fire engine','Baby private toy barricade crib'],
 '03F': ['BabySister','DAD | R6','Unique removable engineer cap'],
 '03G': ['BabySister','DAD | R6'],
 '04A': ['Redhead','Hand-built blue-roof bus shelter'],
 '04B': ['Redhead','Hand-built blue-roof bus shelter'],
 '04C': ['Commuter0','Commuter1','Commuter2'],
 '04D': ['Redhead','WindowMom'],
 '05A': ['Lawn aligned vehicle 00-00','Lawn aligned vehicle 05-04'],
 '05B': ['Redhead','Lawn aligned vehicle 00-04'],
 '05C': ['DAD | R6','Redhead'],
 '05D': ['DAD | R6','P08 actual street fire pumper'],
 '05E': ['RespondingFirefighterA','RespondingFirefighterB','P08 actual street fire pumper'],
 '05F': ['BabySister','P08 actual street fire pumper'],
 '05G': ['BabySister','DAD | R6','Repeated punchline sign'],
 '05H': ['Redhead','DAD | R6','BabySister','P08 actual street fire pumper','P09 full passenger-scale aircraft'],
}
camera_rows=[]; shot=list(sorted(S.timeline_markers,key=lambda c:c.frame))
for i,s in enumerate(shot):
 end=(shot[i+1].frame-1 if i+1<len(shot) else 1200)
 assert s.camera
 for fr in (s.frame,(s.frame+end)//2,end):
  S.frame_set(fr);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
  assert S.camera==s.camera,(fr,s.name,S.camera)
  d={n:getproj(n,dg) for n in targets[s.name[:3]]}
  camera_rows.append({'frame':fr,'cam':s.name,'objects':d})
support=[]
for fr in (1,9,22,31,43,72,107,165,176,201,225,250,272,321,344,378,432,483,542,602,645,671,749,773,821,874,943,983,1044,1091,1147,1161,1185,1200):
 S.frame_set(fr);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 vals={}
 for o in (dad,red,baby):
  bb=bbox(box(o,dg))
  vals[o.name]=bb[2][0] if bb else None
 support.append([fr,vals])
contacts=[]
for t,n,c in [(0.5,'P01 unique carry-size fire engine','dad_both'),(1.40,'P01 unique carry-size fire engine','dad_both'),(3.43,'P01 unique carry-size fire engine','baby'),(3.53,'P01 unique carry-size fire engine','dad_right'),(4.03,'P01 unique carry-size fire engine','dad_right'),(5.60,'P01 unique carry-size fire engine','dad_right'),(6.4,'P01 unique carry-size fire engine','dad_both'),(15.80,'Older brother sharing report','red'),(19.95,'P01 unique carry-size fire engine','baby'),(21.1,'Unique removable engineer cap','baby'),(21.5,'Unique removable engineer cap','baby'),(32.8,'P08 actual street fire pumper','dad_both'),(35.9,'P08 actual street fire pumper','baby'),(37.1,'Repeated punchline sign','dad_both'),(38.76,'P09 full passenger-scale aircraft','dad_both'),(39.69,'P09 full passenger-scale aircraft','dad_both')]:
 S.frame_set(round(t*30)+1);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();v=box(root[n],dg)
 z=bbox(v)
 if not z:continue
 pp=[D('Left'),D('Right')] if c=='dad_both' else [D('Right')] if c=='dad_right' else [palm('BabySister','Right')] if c=='baby' else [palm('Redhead','Left'),palm('Redhead','Right')]
 dist=[sqrt(sum(max(a-x,0,x-h)**2 for x,(a,h) in zip(p,z))) for p in pp]
 contacts.append([t,n,c,[snap(q) for q in pp],z,[snap(d) for d in dist]])
report.write_text(json.dumps({'status':'NUMERIC PROBE ONLY; not QA approval','camera_rows':camera_rows,'stand_support':support,'contacts':contacts,'rig_rest':rig,'objects':len(S.objects),'packed_images':sum(bool(i.packed_file) for i in b.data.images)},indent=2)+'\n')
print('TOYS_OPEN_PROBE', len(shot),len(camera_rows),len(support),len(contacts),report)
