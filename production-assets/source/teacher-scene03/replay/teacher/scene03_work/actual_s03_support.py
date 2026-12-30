"""Read-only support rays against exact packed R2 snapshots (no script evaluation, no scene save)."""
from pathlib import Path
import bpy as b,sys,json,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(sys.argv[sys.argv.index('--')+1]).resolve();O=D/'actual_packed_S03_support.json'
identity=json.loads((D.parent.parent/'cast_c1'/'Teacher_Cast_C6_look_audit.json').read_text())['asset_set']
rev={v['id']:k for k,v in identity.items()}
def world(o):
 # Actual evaluated mesh, no assumed object size or pivot offset.
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];f=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return a,f
def tree(o):
 a,f=world(o);return BVHTree.FromPolygons(a,f,all_triangles=False)
def ray_down(ts,p):
 ans=[]
 for name,t in ts:
  hit,n,i,di=t.ray_cast(V((p.x,p.y,p.z+.20)),V((0,0,-1)),.65)
  if hit is not None and n is not None and abs(n.z)>.70:ans.append((hit.z,name))
 return max(ans,key=lambda d:d[0]) if ans else None
def verts_samples(o):
 a,f=world(o);low=min(v.z for v in a);bottom=min(f,key=lambda p:sum(a[i].z for i in p)/len(p));pts=[a[i] for i in bottom];ctr=sum(pts,V((0,0,0)))/len(pts)
 # Nine real sole interior locations, no AABB-only claims.
 if len(pts)==4:
  sm=[pts[0].lerp(pts[1],i).lerp(pts[3].lerp(pts[2],i),j) for i in (.14,.5,.86) for j in (.14,.5,.86)]
 else:sm=[ctr]+[p.lerp(ctr,.22) for p in pts]
 return a,low,sm,ctr

def foot(o,surfaces):
 verts,z,sm,ctr=verts_samples(o);hits=[]
 for p in sm:
  hit=ray_down(surfaces,p);hits.append({'sole':[round(v,8) for v in p],'floor':hit[1] if hit else None,'surface_z':hit[0] if hit else None,'gap':p.z-hit[0] if hit else None})
 gaps=[h['gap'] for h in hits if h['gap'] is not None]
 return {'world_sole_center':list(ctr),'world_vertices':[list(p) for p in verts],'mesh_min_z':z,'sole_samples':hits,'hit_count':len(gaps),'total_samples':len(sm),'gap_max':max(gaps) if gaps else None,'gap_min':min(gaps) if gaps else None}
def seat_support(role,objs,floor):
 matches=[o for o in objs if o.type=='MESH' and (role.lower() in o.name.lower() or (o.parent is not None and role.lower() in o.parent.name.lower())) and 'chair seat' in o.name.lower()]
 if len(matches)!=1:return {'seat_missing_or_ambiguous':[o.name for o in matches]}
 pad=matches[0];v,f=world(pad);ts=tree(pad);x0,x1=min(p.x for p in v),max(p.x for p in v);y0,y1=min(p.y for p in v),max(p.y for p in v);z0,z1=min(p.z for p in v),max(p.z for p in v)
 body=[(n,tree(b.data.objects[role+' | '+n])) for n in ('Torso','Left Leg','Right Leg')]
 hits=[]
 for i in range(31):
  for j in range(23):
   x=x0+(x1-x0)*(.015+.97*i/30);y=y0+(y1-y0)*(.015+.97*j/22)
   p,n,ii,dd=ts.ray_cast(V((x,y,z1+.25)),V((0,0,-1)),.6)
   if p is None:continue
   candidates=[]
   for name,t in body:
    q,nn,k,di=t.ray_cast(V((x,y,z0-.16)),V((0,0,1)),6.0)
    if q is not None:candidates.append((q.z,name))
   if candidates:
    q,name=min(candidates);hits.append((q-p.z,name,x,y,q,p.z))
 relevant=sorted(hits,key=lambda r:r[0]);close=[r for r in hits if -.012<=r[0]<=.022]
 legs=[o for o in pad.parent.children if o.type=='MESH' and 'chair leg' in o.name.lower()]
 supports=[]
 for ob in legs:
  res=foot(ob,floor);supports.append({'object':ob.name,'hits':res['hit_count'],'samples':res['total_samples'],'floor_gap_min':res['gap_min'],'floor_gap_max':res['gap_max']})
 return {'seat':pad.name,'surface_sample_hits':len(hits),'support_contact_samples_0_to_0p022':len(close),'lowest_pad_to_actual_body_gap':relevant[0][0] if relevant else None,'closest_real_surface':list(relevant[0]) if relevant else None,'chair_base_support':supports}
frames={}
for path in sorted((D/'snapshots').glob('S03_*.blend')):
 b.ops.wm.open_mainfile(filepath=str(path),use_scripts=False);b.context.view_layer.update();objs=list(b.context.scene.objects);f=b.context.scene.frame_current-1
 if 'Bathroom' in path.name:
  floor=[(o.name,tree(o)) for o in objs if o.type=='MESH' and ('Bathroom physical underfloor' in o.name or 'Bathroom gray ivory checker tile' in o.name)]
  root=next(o for o in objs if o.get('cast_id')=='TCH-DAVIS')
  feet={k:foot(b.data.objects['Davis | '+k],floor) for k in ('Left Leg','Right Leg')}
  roll=b.data.objects['S03 toilet tissue held on original left endcap'];assert roll.parent.name=='Davis | Left Arm'
  hand=roll.parent;z=min(v.co.z for v in hand.data.vertices);top=roll.location.z+.170
  frames[str(f)]={'scope':'original fully clothed singer in real bathroom','sole':feet,'roll_parent':hand.name,'actual_hand_cap_gap':z-top,'snapshot':path.name}
 else:
  floor=[(o.name,tree(o)) for o in objs if o.type=='MESH' and ('Parquet planks' in o.name or 'Subfloor seams' in o.name)]
  roles={rev[o['cast_id']]:o for o in objs if o.get('cast_id')}
  seats={role:seat_support(role,objs,floor) for role in roles}
  frames[str(f)]={'scope':'same physically supported original school pupils','seat_support':seats,'snapshot':path.name}
 print('actual snapshot',f,flush=True)
O.write_text(json.dumps({'read_only_actual_packed':True,'scene_frames':frames,'scope':'true same-revision sole, chair top and actual hand cap support with source original rigs. No modifications.'},indent=2))
