import os
import bpy as B,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];cam=s.camera;truck=B.data.objects['DS.banana truck full assembly'];Vendor=B.data.objects['Student White'];ball=B.data.objects['DS.soccer ball'];sign=B.data.objects['DS.back sign']
# Physical outdoor sky fill. Keep exact accepted interior frame g276, including all existing interior world inputs.
N=s.world.node_tree;bg=N.nodes.get('Background');ks=bg.inputs['Strength'];kc=bg.inputs['Color'];s.frame_set(1);ks.keyframe_insert('default_value',frame=1);kc.keyframe_insert('default_value',frame=1);ks.keyframe_insert('default_value',frame=297);kc.keyframe_insert('default_value',frame=297);ks.default_value=.74;kc.default_value=(.64,.78,1.,1);ks.keyframe_insert('default_value',frame=298);kc.keyframe_insert('default_value',frame=298);ks.keyframe_insert('default_value',frame=2916);kc.keyframe_insert('default_value',frame=2916)
for n in N.nodes:
 if n.type=='VALTORGB':
  # Slightly softer and more luminous source camera sky. Not illumination exposure tricks.
  n.color_ramp.elements[0].color=(.12,.48,.80,1);n.color_ramp.elements[1].color=(.94,.97,1,1);n.color_ramp.elements[1].position=.77
# Dark chestnut Pal hair: native texture retained, specular highlight like source stills instead of matte dark silhouette.
m=B.data.materials.get('SL.CH.DAD_TANK | existing Pal Hair source textile')
if m:
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Roughness'].default_value=.34;q.inputs['Specular IOR Level'].default_value=.45
# Stage family at actual front of same gate on north road. Source left-pier appears on screen RIGHT when viewed from north.
# No cast rebuilt, original path arc and role motion retained.
actors=[D,Son,Bro,Y,sign];samples={}
for f in range(297,385):
 s.frame_set(f+1);samples[f]=[(o.location.copy(),o.rotation_euler.copy()) for o in actors]
for f,vv in samples.items():
 s.frame_set(f+1);u=min(1.,max(0.,(f-297)/12));u=u*u*(3-2*u)
 for i,(ob,(p,r)) in enumerate(zip(actors,vv)):
  # Stable group offsets; Son foreground camera-right, small Baby camera-left. Brother stays behind source family on this shot.
  delta=[V((9.9,1.8,0)),V((7.0,3.25,0)),V((10.8,-2.3,0)),V((18.6,3.2,0)),V((18.6,3.2,0))][i]
  ob.location=p+u*delta;ob.keyframe_insert('location',frame=f+1)
# Existing Dad upside down after hedge stays in one physical place. Preserve actual evaluated prior pose through reaction mouth shot.
s.frame_set(608);B.context.view_layer.update();dadloc=D.location.copy();dadrot=D.rotation_euler.copy();dadbones={p.name:(p.rotation_quaternion.copy(),p.location.copy()) for p in D.pose.bones};babybase=Y.location.copy();babyrot=Y.rotation_euler.copy();signbase=sign.location.copy();signrot=sign.rotation_euler.copy()
# Source Brother walks forward to shield his fallen parent, and stands in front of hedge and sign by the next ball.
truth={}
for f in range(537,795):
 s.frame_set(f+1);truth[f]=[(o.location.copy(),o.rotation_euler.copy()) for o in [Bro,ball]]
for f,samp in truth.items():
 s.frame_set(f+1);t=min(1,max(0,(f-537)/(679-537)));t=t*t*(3-2*t);delta=V((7.1*t,-.35*t,0));Bro.location=samp[0][0]+delta;Bro.keyframe_insert('location',frame=f+1)
 if f>=679:
  r=Bro.rotation_euler.copy();r.z=math.radians(-62);Bro.rotation_euler=r;Bro.keyframe_insert('rotation_euler',frame=f+1)
  # Real ball flies in an arc from same kick; slight shift along new physically shielded standing lane.
  u=max(0,min(1,(f-679)/49));u=u*u*(3-2*u)
  if samp[1][0].z>-20:ball.location=samp[1][0]+u*delta;ball.keyframe_insert('location',frame=f+1)
 if f>=608:
  D.location=dadloc;D.rotation_euler=dadrot;D.keyframe_insert('location',frame=f+1);D.keyframe_insert('rotation_euler',frame=f+1)
  for pb in D.pose.bones:
   q,l=dadbones[pb.name];pb.rotation_quaternion=q;pb.location=l;pb.keyframe_insert('rotation_quaternion',frame=f+1);pb.keyframe_insert('location',frame=f+1)
  Y.location=V((189.0,1.8,babybase.z));Y.rotation_euler=babyrot;Y.rotation_euler.z=math.radians(-62);Y.keyframe_insert('location',frame=f+1);Y.keyframe_insert('rotation_euler',frame=f+1)
  sign.location=Y.location+signbase-babybase;sign.rotation_euler=signrot;sign.rotation_euler.z=math.radians(-62);sign.keyframe_insert('location',frame=f+1);sign.keyframe_insert('rotation_euler',frame=f+1)
# Source beat: hold football with BOTH native block forearms before mouth (no rig replacement). Source ball ratio 0.27 width.
ball.scale*=.72
m=B.data.materials.get('DS.Native Misc Brother')
if m and m.use_nodes:
 mp=next((n for n in m.node_tree.nodes if n.type=='MAPPING'),None)
 if mp:
  loc=mp.inputs['Location'];s.frame_set(728);loc.keyframe_insert('default_value',frame=728);loc.default_value=(3/6,3/4,0);loc.keyframe_insert('default_value',frame=729);loc.keyframe_insert('default_value',frame=767)
def mesh(ob):
 e=ob.evaluated_get(B.context.evaluated_depsgraph_get());me=e.to_mesh();q=[e.matrix_world@v.co for v in me.vertices];e.to_mesh_clear();return q
def center(ob):q=mesh(ob);return sum(q,V((0,0,0)))/len(q)
def ep(root,name):return next(o for o in root.children if o.type=='EMPTY' and name+' Arm' in o.name)
def palm(root,name):
 o=ep(root,name);h=B.data.objects[root.name+' | '+name+' Arm'];a=mesh(h);p=o.matrix_world.translation;q=sorted(a,key=lambda v:(v-p).length,reverse=True)[:max(1,len(a)//3)];return sum(q,V((0,0,0)))/len(q)
def aim(root,name,t):
 o=ep(root,name);p=o.matrix_world.translation.copy();a=palm(root,name)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
rec=[];hd=B.data.objects['Brother | Head']
for f in range(728,795):
 s.frame_set(f+1);B.context.view_layer.update();front=Bro.matrix_world.to_quaternion()@V((0,-1,0));right=Bro.matrix_world.to_quaternion()@V((1,0,0));q=center(hd)
 if f<=766:
  t=(f-728)/38.;e=t*t*(3-2*t);p=q+front*(1.48-.40*e)-right*(.62-.22*e)+V((0,0,1.00-.98*e));ball.location=p;ball.keyframe_insert('location',frame=f+1)
  aim(Bro,'Left',p-right*.37+front*.06+V((0,0,-.27)));aim(Bro,'Right',p+right*.39+front*.08+V((0,0,-.25)))
  rec.append({'ordinal':f,'left_palm_to_ball_center':(palm(Bro,'Left')-p).length,'right_palm_to_ball_center':(palm(Bro,'Right')-p).length})
 elif f<779:
  z=(f-767)/12.;p=q+front*1.04+V((0,0,-.08-.6*z));aim(Bro,'Left',p-right*.40);aim(Bro,'Right',p+right*.42)
# Preserve actual source vendor identity in driver cabin until he emerges. Existing tan glass: physical transmission through windshield.
# Restore visible driver's head from same approved vendor optics, not new static head.
for o in truck.children_recursive:
 if o.type=='MESH' and ('windshield' in o.name.lower() or 'windscreen' in o.name.lower()):
  for m in o.data.materials:
   if m and m.use_nodes:
    q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Transmission Weight'].default_value=.58;q.inputs['Roughness'].default_value=.18
s.frame_set(1563);vendor_rot=Vendor.rotation_euler.copy();vrot=vendor_rot.copy()
for f in range(1482,1562):
 s.frame_set(f+1);B.context.view_layer.update();Vendor.location=truck.location+V((0,-1.02,2.45));Vendor.rotation_euler=(0,0,0);Vendor.keyframe_insert('location',frame=f+1);Vendor.keyframe_insert('rotation_euler',frame=f+1)
 for side in ['Left','Right']:
  p=ep(Vendor,side).matrix_world.translation;aim(Vendor,side,p+V((0,-1.55,-.27)))
# Raw fixed source-oriented camera for gate family, brother side, truck entrance and high whole lift. These are physical lenses,
# not camera crops on existing pictures. Keep all source cut boundaries exactly, including accepted S01 frames.
def key(g,pos,target,lens):
 s.frame_set(g+1);p=V(pos);return (g+1,p,(V(target)-p).to_track_quat('-Z','Y').to_euler(),lens)
keys=[];spans=[(297,384),(728,794),(1482,1527),(1874,1961),(2116,2220)]
for f in [297,321,349,384]:
 s.frame_set(f+1);p=D.location.copy();keys.append(key(f,p+V((-1.3,12.2,5.8)),p+V((.2,0,4.2)),26))
for f in [728,752,766,779,794]:
 s.frame_set(f+1);p=Bro.location.copy();keys.append(key(f,p+V((-11.5,-6.0,3.5)),p+V((.7,.3,.75)),33))
for f,y in [(1482,-14),(1505,-15.5),(1527,-16.5)]:keys.append(key(f,(180,y,7.0),(180,8.0,5.2),28))
# High 3/4 source lift: all tires clear ground, path, Dad and actual carried truck in one shot.
for f in [1874,1898,1926,1961]:keys.append(key(f,(151,-17,23.0),(180,1,7.0),35))
# Medium frontal bench shot, entire strong Dad + tiny baby on left, no tightly cropped silhouette.
for f in [2116,2140,2186,2220]:keys.append(key(f,(197,-18,8.4),(197,1.2,4.0),30))
for fc in cam.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if any(a+1<=p.co.x<=z+1 for a,z in spans):fc.keyframe_points.remove(p)
if cam.data.animation_data:
 for fc in cam.data.animation_data.action.fcurves:
  if fc.data_path=='lens':
   for p in list(fc.keyframe_points)[::-1]:
    if any(a+1<=p.co.x<=z+1 for a,z in spans):fc.keyframe_points.remove(p)
for f,p,r,mm in keys:cam.location=p;cam.rotation_euler=r;cam.data.lens=mm;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.keyframe_insert('lens',frame=f)
for action in [cam.animation_data.action,cam.data.animation_data.action]:
 for fc in action.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
s.frame_set(299);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14Q.blend'),compress=True,relative_remap=False);(P/'qa/R14Q_brother_ball_contact_centres.json').write_text(json.dumps(rec,indent=2))
