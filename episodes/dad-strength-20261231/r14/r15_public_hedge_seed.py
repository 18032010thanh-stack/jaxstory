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

s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['DAD_ART_ROOT'])/'native/V1_ART_R15_HEDGE_SEED.blend'),compress=True,relative_remap=False)
