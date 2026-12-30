"""Read-only evaluated geometry: fixed floor support, held prop contact, same rooms/roles."""
from pathlib import Path
import bpy as b,json,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;T=D.parent;P=D/'scene04_r4';S=P/'snapshots';out={}
def openp(p):b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();return b.context.scene
def tree(o):
 d=o.evaluated_get(b.context.evaluated_depsgraph_get());m=d.to_mesh();v=[d.matrix_world@x.co for x in m.vertices];f=[tuple(p.vertices) for p in m.polygons];d.to_mesh_clear();return BVHTree.FromPolygons(v,f),v,f
def md(o):return [float(x) for r in o.matrix_world for x in r]
def meshproof(o):return (md(o),[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
hall=[];cents={};laststairs=None
for p in sorted(S.glob('S04_Hall_*.blend')):
 sc=openp(p);f=sc.frame_current-1;fl,_,_=tree(b.data.objects['School second floor gray landing slab']);feet=[]
 for k in ('Left Leg','Right Leg'):
  _,v,faces=tree(b.data.objects['Davis | '+k]);ix=min(faces,key=lambda q:sum(v[i].z for i in q)/len(q));pts=[v[i] for i in ix];ctr=sum(pts,V())/len(pts);sam=[pts[0].lerp(pts[1],a).lerp(pts[-1].lerp(pts[-2],a),d) for a in (.15,.5,.85) for d in (.15,.5,.85)]
  rays=[fl.ray_cast(q+V((0,0,.12)),V((0,0,-1)),.4)[0] for q in sam];assert all(r is not None for r in rays),(f,k);gap=[q.z-r.z for q,r in zip(sam,rays)];assert max(abs(x) for x in gap)<.002,(f,k,gap)
  if k not in cents:cents[k]=ctr.copy()
  assert (ctr-cents[k]).length<1e-6
  feet.append({'part':k,'true_floor_rays':len(rays),'surface_gap_min':min(gap),'surface_gap_max':max(gap),'fixed_sole_center':list(ctr),'drift_m':float((ctr-cents[k]).length)})
 # Closest actual evaluated skin surface to vertices of phone chassis / nearest stack sheet.
 def closest(part,prop):
  a,_,_=tree(b.data.objects[part]);_,v,faces=tree(b.data.objects[prop]);samples=list(v)
  for face in faces:
   ps=[v[j] for j in face];c=sum(ps,V())/len(ps);samples.append(c)
   for p0 in ps:samples.extend(c.lerp(p0,t) for t in (.2,.4,.6,.8))
   if len(ps)==4:samples.extend(ps[0].lerp(ps[1],a0).lerp(ps[3].lerp(ps[2],a0),b0) for a0 in (.15,.3,.5,.7,.85) for b0 in (.15,.3,.5,.7,.85))
  r=[a.find_nearest(q) for q in samples];return min(q[3] for q in r if q[0] is not None)
 ph=b.data.objects['PROP-TCH-PHONE-01 original black phone'];pa=b.data.objects['PROP-TCH-PAPERS-01 white worksheets on left stock hand'];assert ph.parent.name=='Davis | Right Arm' and pa.parent.name=='Davis | Left Arm';n=len([x for x in pa.children if x.type=='MESH']);assert n==9
 gp=closest('Davis | Right Arm','Phone black rounded chassis');ga=closest('Davis | Left Arm','Individual paper stack sheet 00');assert 0<=gp<.03 and 0<=ga<.03,(f,gp,ga)
 stair=[b.data.objects[f'Gray physical stair tread {i:02d}'] for i in range(1,12)];st=[]
 for i,o in enumerate(stair,1):
  tt,v,_=tree(o);z=max(q.z for q in v);p0=o.matrix_world.translation;hit=tt.ray_cast(V((p0.x,p0.y,z+.08)),V((0,0,-1)),.3)[0];assert hit is not None and abs(hit.z-(.36-.62*i))<.005
  st.append({'name':o.name,'true_tread_top':hit.z,'matrix':md(o)})
 if laststairs is not None:assert st==laststairs
 laststairs=st;im=b.data.objects['Phone authored original incoming caller screen'].active_material.node_tree.nodes.active.image;hall.append({'f':f,'true_planted_Davis':feet,'actual_phone_on_stock_cap_gap':gp,'actual_page_stack_on_stock_cap_gap':ga,'phone_parent':ph.parent.name,'paper_parent':pa.parent.name,'same_page_count':n,'actual_phone_image':im.name if im else None,'stair_treads':st})
out['hall']=hall
base=T/'scene03_work/scene03_r7/snapshots/S03_Classroom_0577.blend';sc=openp(base)
def classroom(sc):
 roles={}
 for x in sc.objects:
  if not x.get('cast_id'):continue
  nm=x.name;children=[z for z in x.children_recursive if z.type=='MESH' and z.name.split(' | ')[-1] in ('Torso','Left Leg','Right Leg')];assert len(children)==3
  roles[x['cast_id']]={'approved_look':x['immutable_look_sha256'],'root':md(x),'fixed_lower_stock':{o.name:meshproof(o) for o in children}}
 seats={o.name:meshproof(o) for o in sc.objects if o.type=='MESH' and any(k in o.name.lower() for k in ('chair seat','chair leg','chair brace','chair rail'))}
 return roles,seats
orig=classroom(sc);assert len(orig[0])==12;cc=[]
for p in sorted(S.glob('S04_Chorus_*.blend')):
 sc=openp(p);f=sc.frame_current-1;now=classroom(sc);assert now==orig,(f,[k for k,v in now[0].items() if v!=orig[0].get(k)])
 cc.append({'f':f,'same_12_role_original_lower_stock_root_and_approved_look':True,'all_actual_seat_and_rail_meshes_same_R7_proven_support':len(now[1]),'source_reaction_Misc':{x['cast_id']:next(z for z in x.children_recursive if z.type=='MESH' and z.name.endswith(' | Head')).active_material.node_tree.nodes.active.image.name for x in sc.objects if x.get('cast_id')}})
out['chorus']=cc
# Exact same school support and architectural geometry from R4 prior episode location. Camera outside and ordinary entrance stairs.
sc=openp(T/'scene01_work/scene01_r4/snapshots/S01_Yard_0239.blend');G=b.data.objects['S01 Westview hand-built exterior']
orig={o.name:meshproof(o) for o in G.children_recursive if o.type=='MESH' and any(k in o.name.lower() for k in ('school','westview','window','door','round emblem','roof','mortar','lawn','mixed green grass','apron','main pathway','white stone sill')) and not any(k in o.name.lower() for k in ('bird','hair','wing','tail'))};school=[]
for p in sorted(S.glob('S04_School_*.blend')):
 sc=openp(p);f=sc.frame_current-1;G=b.data.objects['S01 Westview hand-built exterior'];now={o.name:meshproof(o) for o in G.children_recursive if o.type=='MESH'};changed=[n for n,v in orig.items() if now.get(n)!=v];assert not changed,(f,changed)
 steps=[]
 for o in G.children_recursive:
  if o.type!='MESH' or not o.name.startswith('School ordinary connected entrance concrete tread'):continue
  a,v,_=tree(o);z=max(q.z for q in v);c=o.matrix_world.translation;hit=a.ray_cast(V((c.x,c.y,z+.08)),V((0,0,-1)),.3)[0];assert hit is not None;steps.append({'name':o.name,'true_top_height':hit.z})
 assert len(steps)==3;assert not any(o.get('cast_id') for o in sc.objects)
 school.append({'f':f,'same_school_actual_structural_meshes_and_world_transform':len(orig),'actual_true_entrance_steps':steps,'no_metaphor_actors':True})
out['school']=school;assert len(hall)==5 and len(cc)==3 and len(school)==4
(P/'actual_s04_packed_support_and_continuity.json').write_text(json.dumps(out,indent=2));print('S04 actual all12 packed floor/support/prop/seat/school continuity OK',flush=True)
