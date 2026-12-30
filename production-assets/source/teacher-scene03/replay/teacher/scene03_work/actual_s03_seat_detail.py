from pathlib import Path
import bpy as b,sys,json,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(sys.argv[sys.argv.index('--')+1]).resolve();O=D/'actual_S03_seat_contact_detail.json'
p=D/'snapshots/S03_Classroom_0552.blend';b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();roles=['Lead','Orange','Redhead','Brunette','LeftStudent','Sport','BlondDark','BlondWhite','Nerd','CatBlack','AuburnPlaid','SkyBlue']
def geometry(o):
 e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@q.co for q in m.vertices];f=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return v,f,BVHTree.FromPolygons(v,f)
floors=[(ob.name,geometry(ob)[2]) for ob in b.context.scene.objects if ob.type=='MESH' and ('Parquet planks' in ob.name or 'Subfloor seams' in ob.name or 'foot rail' in ob.name.lower())]
out={}
for role in roles:
 seat=next(ob for ob in b.context.scene.objects if ob.type=='MESH' and (role.lower() in ob.name.lower() or (ob.parent is not None and role.lower() in ob.parent.name.lower())) and 'chair seat' in ob.name.lower());sv,sf,st=geometry(seat);x0,x1=min(v.x for v in sv),max(v.x for v in sv);y0,y1=min(v.y for v in sv),max(v.y for v in sv);z0,z1=min(v.z for v in sv),max(v.z for v in sv)
 bodies={k:geometry(b.data.objects[role+' | '+k]) for k in ('Torso','Left Leg','Right Leg')}
 nearest=[]
 for k,(bv,bf,bt) in bodies.items():
  for v in bv:
   q,n,idx,dist=st.find_nearest(v)
   if q is not None:nearest.append((dist,k,list(v),list(q)))
  for v in sv:
   q,n,idx,dist=bt.find_nearest(v)
   if q is not None:nearest.append((dist,k,list(q),list(v)))
 # Exact actual bezeled pad top rays against actual body underside incl edge positions.
 gaps=[]
 for i in range(161):
  for j in range(121):
   x=x0+(x1-x0)*(.0005+.999*i/160);y=y0+(y1-y0)*(.0005+.999*j/120)
   loc,n,k,di=st.ray_cast(V((x,y,z1+.2)),V((0,0,-1)),.5)
   if loc is None:continue
   for name,(v,f,t) in bodies.items():
    q,nn,k,di=t.ray_cast(V((x,y,z0-.2)),V((0,0,1)),7)
    if q is not None:gaps.append((q.z-loc.z,name,x,y,loc.z,q.z))
 # body vertices nearest actual support below, includes feet touching floor or their local bracket.
 leg_supports={}
 for leg in ('Left Leg','Right Leg'):
  v,f,t=bodies[leg];low=min(q.z for q in v);lowest=[q for q in v if q.z<=low+.06];s=[]
  for q in lowest:
   for name,t in floors:
    if 'foot rail' in name.lower() and role.lower() not in name.lower():continue
    p,n,idx,di=t.ray_cast(q+V((0,0,.08)),V((0,0,-1)),.50)
    if p is not None:s.append((q.z-p.z,name,list(q),list(p)))
  leg_supports[leg]={'lowest_sole_z':low,'closest_actual_floor_or_own_rail':min(s,key=lambda a:abs(a[0])) if s else None}
 out[role]={'seat':seat.name,'seat_actual_z_bounds':[z0,z1],'nearest_vert_to_actual_mesh_surface':min(nearest,key=lambda a:a[0]),'nearest_vertical_actual_top_to_body':min(gaps,key=lambda a:a[0]),'sample_hits':len(gaps),'support_rays_gap_below_0p01':sum(-.01<=a[0]<=.01 for a in gaps),'leg_support':leg_supports}
 print(role,out[role]['nearest_vert_to_actual_mesh_surface'][0],out[role]['nearest_vertical_actual_top_to_body'][0],leg_supports,flush=True)
O.write_text(json.dumps(out,indent=2))
