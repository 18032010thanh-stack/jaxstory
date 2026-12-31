"""Source-causal opening gift custody and camera diagnostics from actual loaded native. No renderer."""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;U=2.6;out=Path(sys.argv[-1]);assert S.frame_start==0 and S.frame_end==163
O=S.objects
def palm(role,side):return O[role+' '+side+' Arm'].matrix_world@V((.5 if side=='Right' else -.5,0,-1.437))
def tree(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
 finally:e.to_mesh_clear()
def boxview(o):
 p=[view(S,S.camera,o.matrix_world@V(v)) for v in o.bound_box]
 c=view(S,S.camera,sum((o.matrix_world@V(v) for v in o.bound_box),V((0,0,0)))/8)
 return list(c),sum(0<=v.x<=1 and 0<=v.y<=1 and v.z>0 for v in p)
def target(o,offset):return o.matrix_world.translation+o.matrix_world.to_quaternion()@(V(offset)*U)
roles={'Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC'}
rows=[];issues=[]
opening=[('Redhead','Narrator gift carton actual red box'),('Mom','Family hook table gift colored carton 0'),('Grandma','Family hook table gift colored carton 2')]
for f in range(17):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get();active={n for n in roles if not O[n].evaluated_get(d).hide_render}
 if active!={'Redhead','Mom','Grandma'}:issues.append([f,'source opening cast presence drift',sorted(active)])
 for role,name in opening:
  q=O[name];T=tree(q,d);gap=[]
  for side in ('Right','Left'):
   v=palm(role,side);hit=T.find_nearest(v)
   dist=hit[3]/U if hit and hit[0] is not None else 1e9;gap.append([side,dist])
  center,count=boxview(q)
  table=O['Family wrapping table top'];tp=[table.matrix_world@V(v) for v in table.bound_box];qp=[q.matrix_world@V(v) for v in q.bound_box]
  support=(min(v.z for v in qp)-max(v.z for v in tp))/U
  footprint=all(min(v[i] for v in qp)>=min(v[i] for v in tp)-.004*U and max(v[i] for v in qp)<=max(v[i] for v in tp)+.004*U for i in (0,1))
  rows.append({'ordinal':f,'role':role,'event':'source opening own parcel','visible_roles':sorted(active),'palm_nearest_surface_gaps_m':gap,'carton_ndc_center':center,'in_frame_corners':count,'actual_table_support_gap_m':support,'actual_table_footprint':footprint})
  if q.hide_render or not count or min(v[1] for v in gap)>.145:issues.append([f,role,'source held/wrapping gift missing, offscreen or too far actual palm',gap])
  if not footprint or abs(support)>.012:issues.append([f,role,'opening actual carton lacks table support',support,footprint])
blue=O['Blue exchange recipient gift'];carton=O['Blue exchange recipient gift wrapped carton']
for f in range(62,134):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get()
 if f<=101:
  A=('stranger','Left',(0,-.221,.16));B=('Redhead','Right',(0,.221,.16))
  owners=[A] if f<85 else [A,B] if f<=94 else [B]
 else:
  A=('Redhead','Right',(-.218,0,.155));B=('Mom','Left',(.218,0,.155))
  owners=[A] if f<120 else [A,B] if f<=125 else [B]
 T=tree(carton,d);info=[]
 for role,side,offset in owners:
  v=palm(role,side);g=(v-target(blue,offset)).length/U;n=T.find_nearest(v);near=n[3]/U if n and n[0] is not None else 1e9
  info.append({'owner':role,'native_hand':side,'actual_target_gap_m':g,'carton_surface_nearest_palm_m':near})
  if O[role].hide_render or g>.008 or near>.145:issues.append([f,role,'actual owner grip/visibility',g,near])
 c,num=boxview(carton)
 if blue.hide_render or carton.hide_render:issues.append([f,'blue carton hidden contrary source'])
 if f in (90,94,95,101,102,110,120,122,125,126,130,133) and (not num or not 0<=c[0]<=1 or not 0<=c[1]<=1):issues.append([f,'blue gift actual projected center offscreen',c])
 if f>=126 and int(O['Redhead | Head'].get('current_misc_id'))!=102:issues.append([f,'source narrator reaction Misc not activated after Mom takes gift'])
 rows.append({'ordinal':f,'event':'source blue gift actual custody','owners':info,'carton_ndc_center':c,'in_frame_corner_count':num,'narrator_current_misc_id':int(O['Redhead | Head'].get('current_misc_id'))})
out.write_text(json.dumps({'scope':'actual loaded native source actor-presence, authentic owner contact & camera diagnostics; actual image and independent A5 required','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'opening_ordinals':list(range(17)),'custody_ordinals':list(range(62,134)),'observations':rows,'issues':issues},indent=2)+'\n')
print('Actual source custody/opening semantic observations',len(rows),'issues',len(issues))
for j in issues:print(j)
