"""Native park hedge catches the inverted head at the end of the ball recoil. Existing cast and stock fall action remain unchanged."""
from pathlib import Path
import bpy as b,math,os,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
s=b.context.scene;v=os.getenv('DAD_VER','V1');root=Path(os.environ.get('DAD_DIR',str(Path.cwd())));dad=b.data.objects['DAD | R6'];hair=next(o for o in dad.children_recursive if o.type=='MESH' and 'Pal Hair' in o.name);native=[b.data.objects['DS.leaf cushion'],b.data.objects['DS.leaf cushion.001']];center=180.;lo,hi=480,607;objects=[]
# Ellipsoids reuse actual park foliage geometry/green original materials. Their bottom eigen-axis height stays
# at the ground as branches compress. The head travels into this fixed bank; foliage never follows the actor.
lobes=[(5.6,5.36,1.94,2.03,1.73,1.95,1),(6.9,5.37,2.42,2.28,1.95,2.42,0),(8.47,5.35,2.35,2.02,1.95,2.35,1),(9.56,4.33,2.04,1.82,1.6,2.06,0),(8.83,3.19,1.90,1.64,1.62,1.9,0),(7.18,2.59,1.71,1.75,1.3,1.71,1),(5.66,3.23,1.62,1.39,1.40,1.64,0)]
for j,(x,y,z,sx,sy,sz,m) in enumerate(lobes):
 source=native[m];o=source.copy();o.data=source.data;o.animation_data_clear();o.name='DS.grounded catch hedge.%02d'%j;s.collection.objects.link(o);o.rotation_euler.z=.41*j;o.location=(center+x,y,z);o.scale=(sx,sy,sz)
 for g,hide in [(0,True),(479,True),(480,False),(607,False),(608,True),(2915,True)]:o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=g+1)
 for g,amp,side in [(0,0,0),(496,0,0),(501,.05,0),(508,.19,.12),(515,.085,-.07),(521,.13,.04),(530,.065,-.025),(537,.085,.01),(549,.055,0),(607,.055,0),(608,0,0),(2915,0,0)]:
  local=(1.-.09*(j%4));u=amp*local
  o.scale=(sx*(1+.15*u),sy*(1+.10*u),sz*(1-u));o.location=(center+x+side*.25,y+side*.15,z*(1-u));o.keyframe_insert(data_path='scale',frame=g+1);o.keyframe_insert(data_path='location',frame=g+1)
 for fc in o.animation_data.action.fcurves:
  for pp in fc.keyframe_points:pp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
 objects.append(o)
w=[]
for g in [479,480,490,497,502,508,516,525,536,537,570,607,608]:
 s.frame_set(g+1);dg=b.context.evaluated_depsgraph_get();hc=hair.evaluated_get(dg);vp=[hc.matrix_world@u.co for u in hc.data.vertices];sel=vp[::max(1,len(vp)//220)];eye=s.camera.matrix_world.translation.copy();verts=[];faces=[]
 for o in objects:
  e=o.evaluated_get(dg)
  if e.hide_render:continue
  ii=len(verts);verts.extend(e.matrix_world@u.co for u in e.data.vertices);faces.extend([tuple(ii+k for k in ph.vertices) for ph in e.data.polygons])
 if not verts:w.append({'ordinal':g,'hedge_rendered':False});continue
 tree=BVHTree.FromPolygons(verts,faces);hit=0;near=1e5
 for pt in sel:
  delta=pt-eye;h=tree.ray_cast(eye,delta.normalized(),delta.length-.014)[0];hit+=h is not None;res=tree.find_nearest(pt);near=min(near,res[3])
 w.append({'ordinal':g,'hedge_rendered':True,'hair_vertices_sampled':len(sel),'fraction_being_physically_occluded_from_real_camera':round(hit/len(sel),4),'min_surface_distance':round(near,4),'hair_world_bottom':round(min(p.z for p in vp),3),'hedge_world_top':round(max(p.z for p in verts),3),'grounded_lobes':len(objects)})
assert not w[0]['hedge_rendered'] and not w[-1]['hedge_rendered'] and max(r.get('fraction_being_physically_occluded_from_real_camera',0) for r in w if 508<=r['ordinal']<=536)>.12,w
s.frame_set(1);b.context.preferences.filepaths.save_version=0;out=Path(os.getenv('DAD_PATCH_OUT',str(root/'out'/('DAD_STRENGTH_'+v+'.blend'))));b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False);(root/'qa'/('R11-hedge-'+v+'.json')).write_text(json.dumps({'method':'Actual pre-existing park foliage meshes; added grounded cluster spans both source cuts. Dad armature/pose/camera not modified by this patch.','native_file':out.name,'ordinals':[lo,hi],'geometry':w},indent=2));print('TRUE GROUNDED HEDGE',v,w,flush=True)
