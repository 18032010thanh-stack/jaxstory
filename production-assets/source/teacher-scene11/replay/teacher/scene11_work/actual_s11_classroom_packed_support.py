"""Independent read-only actual packed immutable C6 original classroom, true seats, same desk/prop group and support."""
from pathlib import Path
import sys,bpy as b,json,hashlib
from mathutils import Vector as V,Matrix
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sh01_solid_guard import Solid
from misc_preflight import verify_saved
from use_cast_c6 import audit
O=D/sys.argv[sys.argv.index('--')+1];rig=json.loads((T.parent/'repo/assets/cast/jax/avatar.json').read_text())['parts'];K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')
rev={r['id']:n for n,r in audit.items()};sol=json.loads((D/'../scene09_work/s09_seated_real_arm_solution.json').read_text())
def openp(p):b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();return b.context.scene
def mat(o):return [list(x) for x in o.matrix_world]
def shape(o):return hashlib.sha256(repr((tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))).encode()).hexdigest()
def room():
 G=b.data.objects['SH01 class set | locally built'];desk=b.data.objects['Lead'];ds={o.name for o in desk.children_recursive};fx=b.data.objects.get('S11 Original source-anxiety PA crackle harmless visual');excluded={o.name for o in fx.children_recursive} if fx and fx.name in b.context.scene.objects else set()
 return {'fixed_other_meshes':{o.name:(mat(o),shape(o)) for o in G.children_recursive if o.type=='MESH' and o.name not in ds and o.name not in excluded},'desk_group':{o.name:([list(x) for x in desk.matrix_world.inverted()@o.matrix_world],shape(o) if o.type=='MESH' else o.type) for o in desk.children_recursive},'desk_world':mat(desk)}
def actor_lower():
 return {o['cast_id']:{'root':mat(o),'approved_look':o['immutable_look_sha256'],'body':{k:mat(b.data.objects[rev[o['cast_id']]+' | '+k]) for k in ('Torso','Left Leg','Right Leg')}} for o in b.context.scene.objects if o.get('cast_id')}
def delta(a,q):return max(abs(x-y) for r,z in zip(a,q) for x,y in zip(r,z))
S=openp(T/'scene09_work/scene09_r2/snapshots/S09_Classroom_1682.blend');priorroom=room();oldroles=actor_lower()
priorseated=oldroles
assert len(priorseated)==12
def dense_seat():
 G=b.data.objects['SH01 class set | locally built'];objs=list(b.context.scene.objects);floor=[Solid(o,ev=True) for o in objs if o.type=='MESH' and ('parquet planks' in o.name.lower() or 'subfloor seams' in o.name.lower())]
 rails=[Solid(o,ev=True) for o in objs if o.type=='MESH' and 'foot rail' in o.name.lower()]
 results={}
 def down(ts,p,maxd=.7):
  hits=[]
  for s in ts:
   if not all(s.b[i][0]-.002<=p[i]<=s.b[i][1]+.002 for i in (0,1)):continue
   q,n,*_=s.tree.ray_cast(p+V((0,0,.08)),V((0,0,-1)),maxd)
   if q is not None and n.z>.7:hits.append((p.z-q.z,s.name))
  return hits
 for n in rev.values():
  if n+' | Torso' not in b.data.objects:continue
  match=[o for o in objs if o.type=='MESH' and 'chair seat' in o.name.lower() and 'extension' not in o.name.lower() and 'connection' not in o.name.lower() and (n.lower() in o.name.lower() or (o.parent is not None and n.lower() in o.parent.name.lower()))];assert len(match)==1,(n,[o.name for o in match])
  seat=Solid(match[0],ev=True);parts={k:Solid(b.data.objects[n+' | '+k]) for k in ('Torso','Left Leg','Right Leg')};x0,x1=seat.b[0];y0,y1=seat.b[1];z0,z1=seat.b[2];gaps=[]
  for i in range(161):
   for j in range(121):
    x=x0+(x1-x0)*(.0005+.999*i/160);y=y0+(y1-y0)*(.0005+.999*j/120)
    p,a,*_=seat.tree.ray_cast(V((x,y,z1+.2)),V((0,0,-1)),.5)
    if p is None or a.z<.7:continue
    for k,s in parts.items():
     q,m,*_=s.tree.ray_cast(V((x,y,z0-.2)),V((0,0,1)),7)
     if q is not None:gaps.append((q.z-p.z,k,x,y))
  assert gaps;g=min(gaps);assert .0<=g[0]<.015,(n,g)
  legs={}
  for k in ('Left Leg','Right Leg'):
   a=parts[k];low=min(v.z for v in a.v);pts=[v for v in a.v if v.z<=low+.06];allowed=floor+[q for q in rails if n.lower() in q.name.lower()];hits=[h for p in pts for h in down(allowed,p,.7)]
   legs[k]={'nearest_true_floor_or_owned_rail_gap':min(hits,key=lambda q:abs(q[0])) if hits else None}
  results[n]={'same_actual_chair':match[0].name,'dense_real_pad_body_hits':len(gaps),'close_real_support_rays':sum(-.00001<=a[0]<=.022 for a in gaps),'nearest_true_actual_pad_body_gap':g,'original_seated_legs_nearest_actual_floor_or_rail':legs}
 # True grounded same physical four original desk legs after offcamera return.
 desk=b.data.objects['Lead'];legs=[o for o in desk.children if 'desk leg' in o.name.lower()];assert len(legs)==4
 deskproof={}
 for o in legs:
  s=Solid(o,ev=True);x0,x1=s.b[0];y0,y1=s.b[1];z=s.b[2][0];h=[]
  for i in range(9):
   for j in range(9):
    p=V((x0+(x1-x0)*(i+.5)/9,y0+(y1-y0)*(j+.5)/9,z));q,n,*_=s.tree.ray_cast(p-V((0,0,.05)),V((0,0,1)),.25);assert q is not None;hit=down(floor,q,.4);assert hit;h.append(min(hit,key=lambda a:abs(a[0])))
  assert max(abs(q[0]) for q in h)<.025,(o.name,h)
  deskproof[o.name]={'actual_ground_rays':len(h),'gap_min':min(q[0] for q in h),'gap_max':max(q[0] for q in h),'actual_surfaces':sorted({q[1] for q in h})}
 top=Solid(b.data.objects['Lead pale oak desktop'],ev=True);props={}
 for name in ('Book hard cover','F worksheet paper'):
  s=Solid(b.data.objects[name],ev=True);pts=[v for v in s.v if v.z<=s.b[2][0]+.002];p=sum(pts,V())/len(pts);q,n,*_=top.tree.ray_cast(p+V((0,0,.12)),V((0,0,-1)),.35);assert q is not None;props[name]={'actual_support_surface':top.name,'incidental_authored_prop_support_gap':p.z-q.z}
 return {'twelve_actual_dense_seated_pupil_supports':results,'same_4_grounded_original_desk_legs':deskproof,'same_original_attached_book_and_F_sheet_actual_support':props}
rows=[];base_now=None;support=None
for p in sorted((O/'snapshots').glob('S11_Classroom_*.blend')):
 f=int(p.stem[-4:]);S=openp(p);now=room();actual_lower=actor_lower()
 extra=set(now['fixed_other_meshes'])-set(priorroom['fixed_other_meshes']);assert all('source-anxiety PA crackle' in n or 'S11' in n or 'crackle' in n.lower() or 'spark' in n.lower() for n in extra),extra;now['fixed_other_meshes']={n:q for n,q in now['fixed_other_meshes'].items() if n in priorroom['fixed_other_meshes']};assert now['fixed_other_meshes']==priorroom['fixed_other_meshes'],[n for n,q in now['fixed_other_meshes'].items() if q!=priorroom['fixed_other_meshes'].get(n)][:10]
 assert set(now['desk_group'])==set(priorroom['desk_group'])
 for n,q in now['desk_group'].items():
  r=priorroom['desk_group'][n];assert q[1]==r[1] and delta(q[0],r[0])<2e-6,n
 assert delta(now['desk_world'],sol['desk_original_world_transform'])<1e-6
 for n,r in actual_lower.items():
  q=priorseated[n] if n=='TCH-LEAD' else oldroles[n];assert r['approved_look']==q['approved_look'] and delta(r['root'],q['root'])<1e-6 and max(delta(r['body'][k],q['body'][k]) for k in r['body'])<2e-6,n
 if base_now is None:
  support=dense_seat();base_now=(now,actual_lower)
 else:assert (now,actual_lower)==base_now
 faces=verify_saved()
 for role,proof in faces.items():
  ob=b.data.objects[role+' | Head'];assert ob.active_material.node_tree.nodes.active.image.name==proof['active']['image_name']
 for root in [x for x in S.objects if x.get('cast_id')]:
  role=rev[root['cast_id']];assert root['immutable_look_sha256']==audit[role]['immutable_look_sha256']
  for k,r in rig.items():
   ob=b.data.objects[role+' | '+k];xyz=lambda q:V((q[0],q[2],q[1]));assert ob.parent.parent==root and (ob.parent.location-xyz(r['pivot'])).length<1e-6 and len(ob.data.vertices)==len(r['verts']);assert [tuple(p.vertices) for p in ob.data.polygons]==[tuple(ff[::-1]) for ff in r['faces']];assert max((v.co-xyz(q)).length for v,q in zip(ob.data.vertices,r['verts']))<1e-6
 rows.append({'f':f,'same_actual_prior_fixed_set_meshes':len(now['fixed_other_meshes']),'same_original_desk_group_children_and_local_shapes':len(now['desk_group']),'same_original_desk_now_fixed_world':now['desk_world'],'all_twelve_prior_original_seated_lower_body_actual_world_and_pivot':True,'same_actual_seat_support_as_first_native':True,'actual_authentic_source_faces':{n:q['active'] for n,q in faces.items()},'actual_72_canonical_r6_verified':True})
 print('Actual S11 packed classroom',f,flush=True)
assert len(rows)==7 and support
(O/'actual_S11_classroom_packed_support_and_continuity.json').write_text(json.dumps({'all_same_revision_native_snapshots':rows,'same_exact_supported_seats_and_desk':support,'source_offcamera_desk_group_move':sol['desk_original_world_translation_delta']},indent=2));print('Actual S11 chorus same 12 roles/physical seat/desk/prop',len(rows),flush=True)
