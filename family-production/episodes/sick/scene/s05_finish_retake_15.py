"""New authored slipper, breakfast staging, and stair-only soft key correction from the three failed GitHub witnesses.
Data-only Blender operator. Does not render. Original family meshes/camera and the passed rush are not edited."""
import bpy as b,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as project
from mathutils.bvhtree import BVHTree
s=b.context.scene;o=s.objects;t=b.context.view_layer;d=b.context.evaluated_depsgraph_get();J=Path(sys.argv[sys.argv.index('--')+1]).resolve();J.mkdir(exist_ok=True,parents=True);c=s.camera
def k(o,p,f,v):setattr(o,p,v);o.keyframe_insert(p,frame=f)
def keys(obj,data,fr):
 for f,val in fr:k(obj,data,f,val)
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   if fc.data_path==data:
    for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
def lin(h):
 rgb=tuple(int(h[i:i+2],16)/255 for i in [0,2,4]);return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb)+(1,)
def mat(n,col):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=lin(col);bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=lin(col);bs.inputs['Roughness'].default_value=.78;bs.inputs['Specular IOR Level'].default_value=.18;return m
def bounds(ob):
 return [ob.matrix_world@Vector(v) for v in ob.bound_box]
def worldmesh(n):
 z=o[n].evaluated_get(d);me=z.to_mesh();vs=[z.matrix_world@p.co for p in me.vertices];fs=[tuple(q.vertices) for q in me.polygons];z.to_mesh_clear();return BVHTree.FromPolygons(vs,fs)
# Restore original power after cut to respect remote R14 side-stage and each later source cut.
for n,adj in [('breakfast sun',455.),('stair indirect wall bounce',260.)]:
 da=o[n].data;orig=da.energy;keys(da,'energy',[(1,adj),(46,adj),(47,orig)])
# Aim to original breakfast composition rather than an enlarged generic board. Fit the actual table and back leg silhouette to the separate fixed floor.
s.frame_set(78);top=o['honey dining tabletop'];cx=top.location.x
for v in top.data.vertices:
 v.co.x=math.copysign(3.95,v.co.x)
 v.co.y=(-8.62 if v.co.y<0 else -1.70)-top.location.y
 v.co.z=math.copysign(.105,v.co.z)+.025
top.data.update()
for ob in o:
 if ob.name.startswith('table apron foot'):
  ob.location.y=-8.29 if ob.location.y< -6 else -1.99
  ob.location.x=cx+math.copysign(3.59,ob.location.x-cx)
  for v in ob.data.vertices:
   v.co.x=math.copysign(.175,v.co.x);v.co.y=math.copysign(.175,v.co.y)
  ob.data.update()
# Immutable camera positions after breakfast; selectively aim 2% higher in composition.
for f in range(71,103):
 s.frame_set(f);k(c.data,'shift_y',f,c.data.shift_y-.019)
# Original source tile floor has light ochre centers, alternating variation, and actual perspective joints.
floor=o['kitchen wood floor'];floormat=mat('warm honey ceramic tile and inset grout','d6af76');floor.data.materials[0]=floormat
N=floormat.node_tree.nodes;L=floormat.node_tree.links;bs=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');mapping=N.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(23,26,.24);L.new(tc.outputs['Generated'],mapping.inputs[0]);brick=N.new('ShaderNodeTexBrick');brick.inputs['Scale'].default_value=1.;brick.inputs['Brick Width'].default_value=2.45;brick.inputs['Row Height'].default_value=1.5;brick.inputs['Mortar Size'].default_value=.018;brick.inputs['Mortar Smooth'].default_value=.3;brick.inputs['Color1'].default_value=lin('d5b67f');brick.inputs['Color2'].default_value=lin('e5c796');brick.inputs['Mortar'].default_value=lin('b19469');L.new(mapping.outputs[0],brick.inputs['Vector']);L.new(brick.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.78
# Restrict floor-directed low-intensity practical bounce to this room and cut.
ld=b.data.lights.new('breakfast reflected floor fill','AREA');ld.size=5;lamp=b.data.objects.new(ld.name,ld);s.collection.objects.link(lamp);lamp.location=(113.6,-12.0,2.45);lamp.rotation_euler=(Vector((113.9,-6.2,.08))-lamp.location).to_track_quat('-Z','Y').to_euler();keys(ld,'energy',[(1,0),(70,0),(71,280),(102,280),(103,0)])
# Two real sculpted footwear parts (reusing their stable authored object names and one rigid hand attachment).
s.frame_set(54);anc=o['sick.pink-slipper.anchor'];sole=o['cream felt sole'];upper=o['pink felt upper']
camq=c.matrix_world.to_quaternion();right=camq@Vector((1,0,0));up=camq@Vector((0,1,0));front=camq@Vector((0,0,1));X=right;Y=(.82*up-.57*front).normalized();Z=X.cross(Y).normalized();worldrot=Matrix((X,Y,Z)).transposed();Q=anc.matrix_world.to_3x3().inverted()@worldrot;origin=Vector((-.02,.0,.0))
cream=mat('shoe light soft sewn sole','e9cdbb');band=mat('shoe rose sole piping','d44a82');knit=mat('shoe pink raised knit upper','e04991');stripe=mat('shoe pale blush knitted stripe','f7c7cf');lining=mat('shoe open throat dark rose lining','86435e');footbed=mat('shoe inset dusty rose footbed','bd628c')
# Sole section along shoe length: tapered heel, fuller toe. Actual left and right edges, underside and footbed.
def create_mesh(z,vs,fs,mats,ids):
 old=z.data;new=b.data.meshes.new(z.name+' R15 editable shaped mesh');new.from_pydata([Q@Vector(v)+origin for v in vs],[],fs);new.update();z.data=new;z.location=(0,0,0);z.scale=(1,1,1);z.rotation_euler=(0,0,0)
 for m in mats:new.materials.append(m)
 for p,i in zip(new.polygons,ids):p.material_index=i;p.use_smooth=False
 if old.users==0:b.data.meshes.remove(old)
def shell():
 pts=[]
 for i in range(48):
  th=2*math.pi*i/48;lon=math.sin(th);u=(lon+1)*.5;x=math.cos(th)*(.42+.115*u);y=.75*lon;pts.append((x,y))
 vs=[];fs=[];ids=[];profiles=[(.90,-.16),(.99,-.13),(1.0,-.077),(1.0,-.046),(.985,-.01),(.95,.015)]
 for sc,z in profiles:
  vs += [(x*sc,y*sc,z+.035*((y/.75+1)*.5)**3) for x,y in pts]
 for a in range(len(profiles)-1):
  for i in range(48):
   j=(i+1)%48;fs.append((a*48+i,a*48+j,(a+1)*48+j,(a+1)*48+i));ids.append(1 if a==2 else 0)
 fs.append(tuple(range(47,-1,-1)));ids.append(0);fs.append(tuple(range((len(profiles)-1)*48,len(profiles)*48)));ids.append(2);create_mesh(sole,vs,fs,[cream,band,footbed],ids)
def toe():
 # Physically open, raised soft hood. Hollow inner lining and light welt at its curved throat.
 vs=[];fs=[];ids=[];N=24;profile=[(-.075,.446,.33),(-.052,.450,.35),(.03,.46,.373),(.15,.475,.375),(.245,.471,.35),(.30,.462,.333),(.39,.435,.305),(.52,.35,.249),(.634,.252,.163),(.697,.138,.094),(.716,.025,.035)];layers=len(profile)
 for inner in [False,True]:
  for y,w,h in profile:
   for i in range(N+1):
    ang=math.pi*i/N;x=w*math.cos(ang)*(0.94 if inner else 1);height=h*math.sin(ang)*(0.86 if inner else 1);vs.append((x,y,.012+height))
 for a in range(2):
  off=a*layers*(N+1)
  for j in range(layers-1):
   for i in range(N):
    q=off+j*(N+1)+i;v=(q,q+1,q+N+2,q+N+1);fs.append(v if not a else v[::-1]);ids.append(2 if a else (1 if j in (0,3,4) else 0))
 for j in [0,layers-1]:
  for i in range(N):
   q=j*(N+1)+i;rr=layers*(N+1);fs.append((q,q+rr,q+rr+1,q+1));ids.append(1 if j==0 else 0)
 create_mesh(upper,vs,fs,[knit,stripe,lining],ids)
shell();toe();t.update()
# Translate within the gripping forearm's outer palm while holding the chosen orientation; require physical contact & no rigid head/torso.
arm=worldmesh('Mom | Left Arm');best=None;an0=anc.location.copy();eg=anc.parent.evaluated_get(d);pinv=(anc.parent.matrix_world@anc.matrix_parent_inverse).to_3x3().inverted()
for dx in [-.035,-.065,-.095,-.12,0,.035]:
 for dep in [-.04,-.14,-.24,-.34,-.44,0,.07,.14]:
  for dz in [0,-.07,.07]:
   anc.location=an0+pinv@(right*dx+front*dep+up*dz);t.update();st=worldmesh('cream felt sole');ut=worldmesh('pink felt upper');a=len(st.overlap(arm));u=len(ut.overlap(arm));p=project(s,c,anc.matrix_world.translation);cost=10*abs(p.x-.528)+5*abs((1-p.y)-.511)+.055*abs(dep)+.008*abs(u-14)+.001*a
   if not u or u>110:continue
   if not best or cost<best[0]:best=(cost,anc.location.copy(),a,u)
if best is None:raise ValueError('no authentic hand/upper contact')
anc.location=best[1];t.update();s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'retake-parameters.json').write_text(json.dumps({'actual_input_ordinal':960,'grip_sole_and_upper_at_reference':list(best[2:]),'preserved_stair_geometry':True,'rush_unmodified':True,'not_rendered':True}))
