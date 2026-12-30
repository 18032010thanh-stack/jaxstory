"""Actual same-revision packed booth static support and state audit. No changes, no rendering."""
import bpy as b,json,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];dest=Path(args[0]);snaps=sorted(Path(args[1]).glob('S02_Booth_*.blend'))
rows=[]
def tree(o):
 d=o.evaluated_get(b.context.evaluated_depsgraph_get());m=d.to_mesh();vv=[d.matrix_world@v.co for v in m.vertices];faces=[tuple(p.vertices) for p in m.polygons];d.to_mesh_clear();return BVHTree.FromPolygons(vv,faces),vv
def vert(name):return tree(b.data.objects[name])[1]
for p in snaps:
 b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();f=b.context.scene.frame_current-1
 ft,_=tree(b.data.objects['Booth actual blue carpet floor'])
 feet=[]
 for n in ('Left Leg','Right Leg'):
  _,v=tree(b.data.objects['Davis | '+n]);z=min(x.z for x in v);p0=[x for x in v if abs(x.z-z)<.002]
  x0=min(v.x for v in p0);x1=max(v.x for v in p0);y0=min(v.y for v in p0);y1=max(v.y for v in p0)
  points=[V((x0+(x1-x0)*a,y0+(y1-y0)*bb,z)) for a in (.12,.5,.88) for bb in (.15,.5,.85)]
  r=[ft.ray_cast(x+V((0,0,.12)),V((0,0,-1)),.4)[0] for x in points];assert all(x is not None for x in r)
  feet.append({'leg':n,'checked_real_sole_rays':len(r),'min_gap':min(p.z-q.z for p,q in zip(points,r)),'max_gap':max(p.z-q.z for p,q in zip(points,r)),'xy_centroid':[(x1+x0)/2,(y1+y0)/2]})
 # Real stationary furnishings/props: rays test desk bottom floor and representative desk props base on true desk top.
 desk=b.data.objects['Hand-built announcement oak console desk'];dt,dv=tree(desk);z=min(v.z for v in dv);mid=sum(dv,V())/len(dv);floor=ft.ray_cast(V((mid.x,mid.y,z+.12)),V((0,0,-1)),.4)[0]
 props={}
 for want in ('Mixer dark base','Desktop mic black base','Gray console switch enclosure'):
  o=b.data.objects[want];_,vv=tree(o);z0=min(v.z for v in vv);q=sum(vv,V())/len(vv);rr=dt.ray_cast(V((q.x,q.y,z0+.12)),V((0,0,-1)),.5)[0];props[want]={'true_desktop_support_ray':bool(rr is not None),'gap':None if rr is None else z0-rr.z}
 sphere=b.data.objects['Console red dome button'];a,_=tree(b.data.objects['Davis | Left Arm']);q=sphere.matrix_world.translation;rr=a.find_nearest(q);_,bv=tree(sphere);rad=max((v-q).length for v in bv)
 lamp=b.data.objects['ON AIR red lens'];led=b.data.objects['Wearable live light']
 rows.append({'f':f,'actual_snapshot':p.name,'Davis_feet':feet,'desk_support_gap':z-floor.z,'prop_desktop_support':props,'red_dome_actual_arm_surface_gap':rr[3]-rad,'wall_sign_red_material':list(lamp.active_material.diffuse_color),'wearable_LED_red_material':list(led.active_material.diffuse_color),'wearable_attached_parent':led.parent.name,'no_linked_libraries':len(b.data.libraries)==0})
dest.write_text(json.dumps(rows,indent=2));print('ACTUAL packed S02 support rows',len(rows))
