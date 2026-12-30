"""Fresh loaded actual field/skin/rig, all 116 exact source native frames.
Two true pose states & varied authentic head/face from original roles.
"""
import bpy as b,json,os,sys,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parent;sys.path.insert(0,str(W));from guard import mesh_identity,world_polygon,inside;from s05_cached_guard import RigidNativeGuard
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True);S=b.context.scene;P=b.data.objects;S.frame_set(1);b.context.view_layer.update();bros=[f'Brother {i:02}'for i in range(1,11)];roles={r:P[r]for r in ('Lead','Applicant 5',*bros)};parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'];ids={r:o['story_role_id']for r,o in roles.items()};reg=json.load(open(W.parent/'cast/registry.json'))['identities'];rigs={r:mesh_identity(o,[(P[r+' '+n],P[r+' | '+n])for n in parts])for r,o in roles.items()};assert all(rigs[r]==reg[ids[r]]['rig_sha256']for r in roles);assert not [x.name for x in S.objects if x.library];assert not [x.name for x in b.data.images if x.users and x.source=='FILE'and not x.packed_file];assert not [x.name for x in S.objects if x.get('story_role_id','')in ('PD_AP05_FOOTBALL','PD_FAMILY_DAD_RESERVED')]
geom=RigidNativeGuard();G=next(o for o in S.objects if o.name.startswith('S06 actual solid grass playing surface'));ball=P['PD_PROP_S06_CC0 classic football true dimensional'];d=b.context.evaluated_depsgraph_get();v,p=world_polygon(G,d);T=BVHTree.FromPolygons(v,p);top=max(q.z for q in v);solids=[o for o in S.objects if o.type=='MESH'and (o.name.startswith(('S06 tree trunk','S06 own leafy crown'))or o.parent and o.parent.name.startswith('S06 own white football goal'))];cam=S.camera;bad=[];cross=[];own=[];env=[];ballhits=[];camhits=[];rows=[];supportcache={}
for f in range(1626,1742):
 S.frame_set(f-1625);b.context.view_layer.update();de=b.context.evaluated_depsgraph_get();body=[(ids[R],o)for R,r in roles.items()for o in r.children_recursive if o.type=='MESH'and not o.hide_render and not o.name.startswith(('PD_Gavel_','Stock-palm held','S04 real held Polaroid','PD_PHONE_'))]
 cross+=geom.cross(de,body,f);env+=geom.scene(de,body,solids,f);ballhits+=geom.scene(de,[('BALL',ball)],[o for i,o in body]+solids,f)
 ground={}
 for R,r in roles.items():
  arms=[(ids[R]+' ARM',P[R+' | Left Arm']),(ids[R]+' ARM',P[R+' | Right Arm'])];head=[o for i,o in body if i==ids[R]and (' | Head'in o.name or 'Identical approved head'in o.name or 'hair'in o.name.lower())];own+=geom.scene(de,arms,head,f);own+=geom.scene(de,[arms[0]],[arms[1][1]],f)
  mesh=[o for n in ('Left Leg','Right Leg')for o in P[R+' '+n].children_recursive if o.type=='MESH'and not o.hide_render];sig=tuple(geom.state(o,de)[0]for o in mesh)
  if (R,sig)in supportcache:q=supportcache[R,sig]
  else:
   pp=[v for o in mesh for v in geom.state(o,de)[1]];lo=min(v.z for v in pp);near=[v for v in pp if v.z<lo+.025];g=[]
   for v in near:
    x,*_=T.ray_cast(v+V((0,0,.10)),V((0,0,-1)),.40)
    if x:g.append(v.z-x.z)
   # true seated front-row thighs/heels sampled from actual original legs; standing actual sole support. No proxy floor.
   q=dict(gap=min(g,default=100),rays=len(g),bottom=lo-top,actual_posture='seated thigh/heel'if f>=1688 and R in bros[:5]else'standing sole',root=list(r.location));supportcache[R,sig]=q
  if q['rays']<3 or not -.007<q['gap']<.025 or q['bottom']<-.007:bad.append(dict(f=f,role=R,actual_support=q))
  ground[R]=q
 bq=geom.state(ball,de);lo=min(v.z for v in bq[1]);near=[v for v in bq[1]if v.z<lo+.025];rays=[]
 for v in near:
  p,*_=T.ray_cast(v+V((0,0,.1)),V((0,0,-1)),.4)
  if p:rays.append(v.z-p.z)
 if not rays or not -.007<min(rays)<.025:bad.append(dict(f=f,ball_actual_support=min(rays,default=100)))
 for o in solids+[o for _,o in body]:
  q=geom.state(o,de);bb=q[3]
  if bb and all(a+.004<cam.location[i]<z-.004 for i,(a,z)in enumerate(bb))and geom.closed(q)and inside(geom.tree(q),cam.location):camhits.append(dict(f=f,solid=o.name))
 rows.append(dict(f=f,ground=ground,ball_real_gap=min(rays,default=100),ball_pos=list(ball.location),all_roots={R:list(o.location)for R,o in roles.items()}))
 if f%20==0:print('S06 FIELD actual',f,'support',len(bad),'cross',len(cross),'own',len(own),'ball',len(ballhits),flush=True)
report=dict(native_count=len(rows),bad=bad,cross_role=cross,own_arms_heads=own,environment=env,ball_body_forbidden=ballhits,camera_inside=camhits,rigs=rigs,rows=rows,actual_static_ground_top=top,exact_cache=geom.stats,source_hard_edit=1688);(D/'field_full_native.json').write_text(json.dumps(report,indent=2)+'\n');print('S06 FIELD GATE',[(k,len(report[k]))for k in ('bad','cross_role','own_arms_heads','environment','ball_body_forbidden','camera_inside')],bad[:3],cross[:3],own[:3],ballhits[:3],flush=True);assert not any([bad,cross,own,env,ballhits,camhits])
