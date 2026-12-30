"""Read-only same-version packed staircase, standing role support, actual release/land ownership.
Never infer contact from minZ alone; sample evaluated existing surfaces.
"""
from pathlib import Path
import bpy as b,json,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;P=D/'scene05_r5';T=D.parent;BASE=T/'scene04_work/scene04_r4/snapshots/S04_Hall_0671.blend';rows=[]
def openp(p):b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();return b.context.scene
def actual(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@q.co for q in m.vertices];f=[tuple(q.vertices) for q in m.polygons];e.to_mesh_clear();return BVHTree.FromPolygons(v,f),v,f
def md(o):return [float(x) for r in o.matrix_world for x in r]
def meshproof(o):return (md(o),[list(v.co) for v in o.data.vertices],[list(q.vertices) for q in o.data.polygons])
def samples(v,f):
 # True actual selected face interior and its corners, nine regular points on rectangular soles and paper face.
 p=[v[i] for i in min(f,key=lambda ix:sum(v[i].z for i in ix)/len(ix))];c=sum(p,V())/len(p)
 if len(p)==4:return [p[0].lerp(p[1],a).lerp(p[-1].lerp(p[-2],a),bb) for a in (.12,.5,.88) for bb in (.12,.5,.88)],c
 return [c]+[c.lerp(vv,.8) for vv in p],c
def nearest(a,bob):
 _,v,faces=actual(bob);pts=list(v)
 for f in faces:
  p=[v[i] for i in f];c=sum(p,V())/len(p);pts.append(c);pts.extend(c.lerp(q,t) for q in p for t in (.25,.5,.75))
 return min(a.find_nearest(v)[3] for v in pts if a.find_nearest(v)[0] is not None)
sc=openp(BASE);G=b.data.objects['Westview real second-floor stair landing'];orig={o.name:meshproof(o) for o in G.children_recursive if o.type=='MESH'};stack0=b.data.objects['PROP-TCH-PAPERS-01 white worksheets on left stock hand'];loc0={o.name:o.matrix_local.copy() for o in stack0.children if o.type=='MESH'};assert len(loc0)==9
# F981 is source first-release event; outermost actual existing sheet 08 is first. Existing nine sheet scales stay unchanged.
RELEASE=(981,984,987,990,993,996,999,1002,1005);LAND=(1038,1080,1052,1048,1055,1061,1069,1078,1089);centers={};first_land_pos=None
for p in sorted((P/'snapshots').glob('S05_Paper_*.blend')):
 sc=openp(p);f=sc.frame_current-1;G=b.data.objects['Westview real second-floor stair landing'];assert {o.name:meshproof(o) for o in G.children_recursive if o.type=='MESH'}==orig,(f,'shared staircase geometry changed')
 floor=b.data.objects['School second floor gray landing slab'];ft,_,_=actual(floor);feet=[]
 for part in ('Left Leg','Right Leg'):
  at,v,fs=actual(b.data.objects['Davis | '+part]);low=min(q.z for q in v);ps=[q for q in v if abs(q.z-low)<.002];x0,x1=min(q.x for q in ps),max(q.x for q in ps);y0,y1=min(q.y for q in ps),max(q.y for q in ps);sm=[]
  # Nine true evaluated sole surface hits, followed by corresponding actual floor rays. Never use minZ alone.
  for aa in (.13,.5,.87):
   for bb in (.13,.5,.87):
    x=x0+(x1-x0)*aa;y=y0+(y1-y0)*bb;q,n,*_=at.ray_cast(V((x,y,low-.12)),V((0,0,1)),.35);assert q is not None and n is not None and n.z<-.6,(f,part,x,y);sm.append(q)
  c=sum(sm,V())/len(sm);r=[ft.ray_cast(q+V((0,0,.15)),V((0,0,-1)),.50)[0] for q in sm];assert len(r)==9 and all(q is not None for q in r),(f,part,r);g=[q.z-z.z for q,z in zip(sm,r)];assert max(abs(q) for q in g)<.003,(f,part,g)
  if part not in centers:centers[part]=c.copy()
  assert (c-centers[part]).length<1e-6;feet.append({'leg':part,'real_sole_rays':len(r),'min_gap':min(g),'max_gap':max(g),'drift':(c-centers[part]).length})
 ph=b.data.objects['PROP-TCH-PHONE-01 original black phone'];st=b.data.objects['PROP-TCH-PAPERS-01 white worksheets on left stock hand'];assert (ph.parent.name,st.parent.name)==('Davis | Right Arm','Davis | Left Arm')
 htree,_,_=actual(ph.parent);phonegap=nearest(htree,b.data.objects['Phone black rounded chassis']);assert 0<=phonegap<.02
 screen=b.data.objects['Phone authored original incoming caller screen'].active_material.node_tree.nodes.active.image;assert 'connected' in screen.name.lower(),screen.name
 surfaces=[]
 for o in G.children_recursive:
  if o.type=='MESH' and any(q in o.name.lower() for q in ('gray physical stair tread','yellow physical stair leading','yellow landing actual','school second floor gray landing slab','lower physical stairwell landing floor','yellow lower landing strip')):surfaces.append((o.name,actual(o)[0]))
 hold=[];pages=[]
 for i,j in enumerate(reversed(range(9))):
  o=b.data.objects[f'Individual paper stack sheet {j:02d}'];state='held' if f<RELEASE[i] else 'released' if f<LAND[i] else 'landed';assert o['s05_ownership_state']==state and o['prop_id']==f'PROP-TCH-PAPERS-01-SHEET-{j:02d}'
  assert max(abs(x-1) for x in o.matrix_world.to_scale())<.00001
  row={'original_sheet_id':o['prop_id'],'state':state,'actual_parent':o.parent.name if o.parent else None,'world_matrix':md(o)}
  if state=='held':
   assert o.parent==st and max(abs(x-y) for a,z in zip(o.matrix_local,loc0[o.name]) for x,y in zip(a,z))<2e-6;hold.append(o)
  else:assert o.parent is None
  if f==RELEASE[i]:
   M=st.matrix_world@loc0[o.name];delta=max(abs(x-y) for a,z in zip(o.matrix_world,M) for x,y in zip(a,z));assert delta<4e-6,(f,o.name,delta);row['exact_release_world_matrix_delta_from_original_hand_stack']=delta
  if state=='landed':
   _,vv,fs=actual(o);bottom=min(q.z for q in vv);verts=[q for q in vv if abs(q.z-bottom)<.001];assert verts;cx=sum(verts,V())/len(verts);x0,x1=min(q.x for q in verts),max(q.x for q in verts);y0,y1=min(q.y for q in verts),max(q.y for q in verts)
   # Dense true actual face sample points built from local XZ, not box min alone.
   xx=[v.co.x for v in o.data.vertices];yy=[v.co.y for v in o.data.vertices];zz=[v.co.z for v in o.data.vertices];sample=[o.matrix_world@V((min(xx)+(max(xx)-min(xx))*a,min(yy)+(max(yy)-min(yy))*bb,min(zz)+(max(zz)-min(zz))*c)) for a in (0,.15,.30,.45,.60,.75,.9,1) for c in (0,.15,.30,.45,.60,.75,.9,1) for bb in (0,1)];support=[]
   for q in sample:
    hits=[]
    for n,t in surfaces:
     hit,normal,*_=t.ray_cast(q+V((0,0,2.5)),V((0,0,-1)),4.5)
     if hit is not None and normal is not None and normal.z>.6:hits.append((hit.z,n))
    if hits:
     z,n=max(hits,key=lambda u:u[0]);support.append((q.z-z,n))
   assert support;mingap=min(v[0] for v in support);assert -.001<=mingap<=.021,(f,o.name,mingap);row['true_support_rays']=len(support);row['min_actual_paper_support_gap']=mingap;row['contact_surface']=min(support,key=lambda v:v[0])[1];row['close_contact_ray_count']=sum(0<=q[0]<=.022 for q in support)
   if i==0:
    if first_land_pos is None:first_land_pos=md(o)
    assert max(abs(x-y) for x,y in zip(md(o),first_land_pos))<2e-6
  pages.append(row)
 assert len(hold)==sum(f<r for r in RELEASE)
 if hold:
  a,_,_=actual(st.parent);min_stack_gap=min(nearest(a,o) for o in hold);assert 0<=min_stack_gap<.035,(f,min_stack_gap)
 else:min_stack_gap=None
 grade=b.data.objects['S05 first landed paper grade A reveal'];assert grade.parent.name=='Individual paper stack sheet 08';visible=not grade.hide_render;assert visible==(f>=1065);assert all(q.hide_render==grade.hide_render for q in grade.children_recursive)
 rows.append({'f':f,'same_all_shared_architecture_meshes':len(orig),'planted_Davis':feet,'same_original_phone_exact_gap':phonegap,'connected_caller_UI':screen.name,'actual_remaining_stack_nearest_cap_gap':min_stack_gap,'actual_held_count':len(hold),'sheet_ownership_and_support':pages,'grade_visible':visible,'actual_grade_parent':grade.parent['prop_id']})
assert len(rows)==12
(P/'actual_s05_packed_support_continuity.json').write_text(json.dumps(rows,indent=2));print('S05 12 actual packed snapshots same full staircase, original hand ownership, planted soles and actual first/remaining page support')
