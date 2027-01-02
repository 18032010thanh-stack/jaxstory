"""Build the existing peach duvet into a real source-matched textile folded over Mom's lap and rigidly bring her palms up together, keeping full scene, source skip/cast/bed/Dad's pillow unchanged."""
import bpy as b,sys,json,math
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();vl=b.context.view_layer;dst=Path(sys.argv[-1]).resolve();dst.mkdir(parents=True,exist_ok=True)
def key(z,f,q):z.rotation_mode='XYZ';z.rotation_euler=q.to_euler('XYZ',z.rotation_euler);z.keyframe_insert('rotation_euler',frame=f)
def create(z,world,p): 
 m=b.data.meshes.new(z.name+' | sewn soft lap');q=z.matrix_world.inverted();m.from_pydata([q@Vector(x)for x in world],[],p);m.materials.append(z.data.materials[0]);m.update();z.modifiers.clear();z.data=m
 for f in m.polygons:f.use_smooth=True
# Continuous rear edge stops short of torso y=.685; convex loft in the lap and draped over front edge.
ys=[-2.95,-2.90,-2.82,-2.65,-2.45,-2.2,-1.95,-1.75,-1.58,-1.42,-1.22,-.97,-.72,-.47,-.22,.03,.24,.40,.54,.635]
def altitude(x,y):
 u=abs(x)/2.52; yy=max(0.,min(1.,(y+2.95)/1.85));rise=(1-math.cos(math.pi*yy))*.5
 # Thick peach roll across her lap; front hem lands on the existing mattress.
 return .13*max(0.,min(1.,(y+.45)/.85))*(1-.7*u**4)+1.505+(.15+.95*rise+.32*math.exp(-((y+.72)/.82)**2))*(1-.52*u**4)+.018*math.cos(x*4.0)*math.sin(math.pi*yy)
def loft(z,xs,off=0):
 v=[(x,y,altitude(x,y)+off) for y in ys for x in xs];n=len(xs);f=[]
 for j in range(len(ys)-1):
  for i in range(n-1):
   a=j*n+i;f.append((a,a+1,a+n+1,a+n))
 # Both side hems hug the mattress outside the person's geometry. Real thickness via below hem, not full occlusion sheet.
 if off==0:
  for i in (0,n-1):
   start=len(v);v.extend([(xs[i],y,1.48)for y in ys]);
   for j in range(len(ys)-1):
    a=j*n+i;e=(j+1)*n+i;f.append((a,start+j,start+j+1,e))
 create(z,v,f)
loft(o['apricot duvet'],[(-2.52+i*.126)for i in range(41)])
for n,xx in [('duvet welt',-1.60),('duvet welt.001',1.60)]:loft(o[n],[xx-.205,xx-.14,xx,xx+.14,xx+.205],.009)
# Source shows both hands tucked in front and facing each other until pillow burst; then flinch and shield against drifting feathers without sinking into the blanket.
parts=[('Mom Left Arm','Mom | Left Arm',-1.),('Mom Right Arm','Mom | Right Arm',1.)];data={}
for k in range(32,184):
 f=k+1;s.frame_set(f);data[k]={}
 for cn,an,sign in parts:
  ctr=o[cn];ob=o[an];m=ob.evaluated_get(dg).to_mesh();v=[v.co.copy()for v in m.vertices];ob.evaluated_get(dg).to_mesh_clear();zmin=min(vv.z for vv in v);zmax=max(vv.z for vv in v);end=sum([vv for vv in v if vv.z<zmin+(zmax-zmin)*.14],Vector())/sum(vv.z<zmin+(zmax-zmin)*.14 for vv in v);data[k][cn]=(ctr.matrix_world.copy(),ob.matrix_world@end)
for k,ds in data.items():
 f=k+1;s.frame_set(f)
 for cn,an,sign in parts:
  z=o[cn];base,pt=ds[cn];sh=base.translation;vec=pt-sh;react=max(0.,min(1.,(k-140)/8));react=react*react*(3-2*react);tx=sign*(.49+.015*math.sin(f*.14)+react*(.22+.15*math.sin(f*.18+sign)));tz=3.60+.045*math.sin(f*.11)+react*(.55+.16*math.sin(f*.19+sign));l=vec.length;dy=-math.sqrt(max(.01,l*l-(tx-sh.x)**2-(tz-sh.z)**2));target=Vector((tx,sh.y+dy,tz));q=vec.rotation_difference(target-sh);M=Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh)@base;z.matrix_world=M;key(z,f,z.matrix_basis.to_quaternion());vl.update()
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dst/'native.blend'),compress=True)
