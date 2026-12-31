"""Final few moments of a single earlier scene only: plunge and disappearing water rings, never a hidden character swap."""
import bpy as b,math,os,json
from mathutils import Vector as V,Euler as E
from pathlib import Path
s=b.context.scene;ver=os.getenv('DAD_VER','V1');v2=ver=='V2';root=Path(os.environ.get('DAD_DIR',str(Path.cwd())));m=b.data.objects['Mom'];cam=s.camera;pond=b.data.objects['DS.park pond'];waterz=pond.matrix_world.translation.z+.17;px,py=pond.matrix_world.translation.x,pond.matrix_world.translation.y
lo,hi=1434,1481;ss=s.collection

def e(x):x=max(0,min(1,x));return x*x*(3-2*x)
def interp(t,knots):
 for (a,x),(z,y) in zip(knots,knots[1:]):
  if t<=z:return x+(y-x)*e((t-a)/(z-a))
 return knots[-1][1]
def write(o,n,f):o.keyframe_insert(data_path=n,frame=f+1,group='R8 water physics')
def clear(o,paths):
 for f in o.animation_data.action.fcurves:
  if f.data_path not in paths:continue
  for pt in list(f.keyframe_points)[::-1]:
   if lo+1<=pt.co.x<=hi+1:f.keyframe_points.remove(pt)
def extrema():
 d=b.context.evaluated_depsgraph_get();pts=[]
 for ob in m.children_recursive:
  if ob.type!='MESH' or ob.hide_render:continue
  eo=ob.evaluated_get(d);pts.extend(eo.matrix_world@p.co for p in eo.data.vertices)
 return min(p.z for p in pts),max(p.z for p in pts),min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts)
base={}
for f in range(lo-1,hi+2):
 s.frame_set(f+1);base[f]=(m.location.copy(),m.rotation_euler.copy(),cam.location.copy(),cam.rotation_euler.to_quaternion(),extrema())
for o in [m,cam]:
 for f in [lo-1,hi+1]:
  s.frame_set(f+1);write(o,'location',f);write(o,'rotation_euler',f)
 clear(o,['location','rotation_euler'])
# Existing original landing is lateral. Redirect it smoothly into the center of the physical pond.
initTop=base[lo][4][1];inside=V((px+.55,py+.45,.035));camEnd=inside+V((.27 if not v2 else .49,-1,.78 if not v2 else .65)).normalized()*(15.8 if not v2 else 15.25);lookEnd=(inside+V((0,0,.52))-camEnd).to_track_quat('-Z','Y');trace=[]
for f in range(lo,hi+1):
 p,r,cp,cq,bounds=base[f];transition=e((f-lo)/28);pitch=e((f-(lo+2))/28);m.location=p.lerp(V((inside.x,inside.y,p.z)),transition);m.rotation_euler=E((r.x+(math.radians(163 if not v2 else 168)-r.x)*pitch,r.y*(1-.62*pitch),r.z+math.radians(-7 if not v2 else 6)*pitch),'XYZ');b.context.view_layer.update()
 z0,z1,*_=extrema();zt=interp(f,[(lo,initTop),(1443,max(5.85,initTop*.84)),(1450,4.62),(1456,3.05),(1460,1.84),(1465,.83),(1470,-.20),(1475,-1.19),(1481,-2.28)]);m.location.z+=zt-z1;b.context.view_layer.update();write(m,'location',f);write(m,'rotation_euler',f)
 v=e((f-lo+1)/27);cam.location=cp.lerp(camEnd,v);cam.rotation_euler=cq.slerp(lookEnd,v).to_euler('XYZ');write(cam,'location',f);write(cam,'rotation_euler',f)
 if f in [1434,1440,1449,1456,1460,1465,1470,1475,1480,1481]:trace.append({'ordinal':f,'whole_actor_bounds':list(extrema()),'water_top':waterz})
# Native horizontal rings from the actual entry point; all triangles are true 3-D mesh, never image decals.
mat=b.data.materials['DS.bubble'];rings=[]
for j,f0 in enumerate([1456,1463,1470]):
 name='DS.pond entry wave '+str(j+1);old=b.data.objects.get(name)
 if old:b.data.objects.remove(old,do_unlink=True)
 seg=60;V0=[];F=[]
 for k in range(seg):
  a=k*2*math.pi/seg;V0.extend([(math.cos(a)*1.00,math.sin(a)*.78,.0),(math.cos(a)*1.04,math.sin(a)*.82,.0)]);k1=(k+1)%seg;F.append((2*k,2*k+1,2*k1+1,2*k1))
 mesh=b.data.meshes.new(name);mesh.from_pydata(V0,[],F);mesh.update();o=b.data.objects.new(name,mesh);ss.objects.link(o);o.data.materials.append(mat);o.location=(inside.x,inside.y,waterz+.035+j*.003)
 for f,h in [(0,True),(f0-1,True),(f0,False),(1481,False),(1482,True)]:o.hide_render=h;write(o,'hide_render',f)
 for f,scale in [(f0,.12),(f0+5,.62),(min(f0+16,1481),1.75),(1481,2.4 if j==0 else (1.65 if j==1 else .85))]:o.scale=(scale,scale,1);write(o,'scale',f)
 rings.append(o)
for o in [m,cam,*rings]:
 if not o.animation_data:continue
 for fc in o.animation_data.action.fcurves:
  for p in fc.keyframe_points:
   if lo<=p.co.x<=hi+2:p.interpolation='CONSTANT' if ('hide_render' in fc.data_path or int(p.co.x) in [lo,1482]) else 'LINEAR'
assert all(x['whole_actor_bounds'][1]<waterz for x in trace if x['ordinal']>=1470),trace
s.frame_set(1);(root/'qa'/('R8-pond-'+ver+'.json')).write_text(json.dumps(trace,indent=2));b.context.preferences.filepaths.save_version=0;dst=Path(os.environ.get('DAD_PATCH_OUT',str(root/'out'/('DAD_STRENGTH_'+ver+'.blend'))));b.ops.wm.save_as_mainfile(filepath=str(dst.resolve()),compress=True,relative_remap=False);print('R8 applied',ver,'water height',waterz,'last top',trace[-1]['whole_actor_bounds'][1]);
