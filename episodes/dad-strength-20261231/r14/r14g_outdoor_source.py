import os
import bpy as B, math,random,json
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];cam=s.camera;R=random.Random(1407)
def rgb(h):
 f=lambda x:x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
 return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def mat(n,h):
 m=B.data.materials.new('R14.'+n);m.use_nodes=True;m.diffuse_color=rgb(h);m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgb(h);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.74;return m
def cleanmat(o,m):o.data.materials.clear();o.data.materials.append(m)
def box(n,p,d,m,bev=0):
 me=B.data.meshes.new('R14.'+n);x,y,z=(v/2 for v in d);verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)];faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];me.from_pydata(verts,[],faces);me.materials.append(m);ob=B.data.objects.new(me.name,me);s.collection.objects.link(ob);ob.location=p
 if bev:q=ob.modifiers.new('Tiny construction bevel','BEVEL');q.width=bev;q.segments=2
 return ob
# Preserve original approved T1 asset collection untouched; the episode instance uses its source-compatible subset, and lower
# distant mountain silhouettes plus near road/tree layout are separate additions. No original-map object edited.
old=B.data.objects['DS.T1 background instanced'];donor=old.instance_collection;new=B.data.collections.new('R14 episode view of original T1 (ridge obscured by distant horizon)')
for q in donor.objects:
 if q.name!='North snow ridge':new.objects.link(q)
old.instance_collection=new;old.location.y=25
road=mat('real park asphalt','777F83');white=mat('lane paint','F4EEE2');walk=mat('concrete path','E0E4DA')
# Source road runs outside the fenced entrance; behind it another sidewalk and house frontage.
box('outside gate road',(180,19,-.02),(124,10.1,.18),road)
for i in range(23):box('dashed outside road axis',(125+i*5,19,.081),(2.0,.13,.018),white)
box('opposite sidewalk',(180,25,.02),(124,2.2,.14),walk)
# The source mountains sit behind forest at distant horizon. Add low triangulated mountain silhouettes, not oversized wall.
snow=mat('far snow','D9E4E9');stone=mat('far blue mountain','5F8BA0')
for i in range(11):
 cx=105+i*15;cy=104+R.uniform(-7,8);H=R.uniform(12,22);r=R.uniform(10,20);verts=[(cx-r,cy-.5,0),(cx+r,cy+.5,0),(cx+r*.65,cy+9,0),(cx-r*.65,cy+8,0),(cx-.15*r,cy,H),(cx-.38*r,cy-.15,H*.63),(cx+r*.12,cy+.2,H*.69),(cx+.42*r,cy+5,H*.50)]
 faces=[(0,1,6),(0,6,5),(5,6,4),(1,7,6),(2,7,1),(6,7,4),(5,4,3),(3,4,7),(3,7,2)]
 me=B.data.meshes.new('R14 low layered mountain');me.from_pydata(verts,[],faces);me.materials.append(stone);me.materials.append(snow)
 for p in me.polygons:p.material_index=1 if p.index in [2,5] else 0
 o=B.data.objects.new(me.name,me);s.collection.objects.link(o)
# Add source-like actual park bench at left foreground using same existing native donor construction, preserving original.
for ob in list(B.data.objects):
 if ob.type=='MESH' and ob.name.startswith('DS.bench') and 195<ob.location.x<200:
  q=ob.copy();q.data=ob.data;s.collection.objects.link(q);q.name='R14 near bench donor';q.location.x-=22;q.location.y-=6.9
# Original playground rubber field was omitted / gray grass. Source orange ground and saturated blue/red framework.
orange=mat('play mat orange','E8721A');rim=mat('play mat border','803E19')
box('source playground rubber',(190.8,4.95,.025),(13.7,12,.12),orange,.025)
for x in [184.12,197.48]:box('playground edging x',(x,4.95,.09),(.20,12,.18),rim,.03)
for y in [-.94,10.84]:box('playground edging y',(190.8,y,.09),(13.7,.2,.18),rim,.025)
# Existing small trees were huge angular shapes. Color saturation source brighter and layered; no editing base map tree meshes.
for ob in B.data.objects:
 if ob.type=='MESH' and ob.name.startswith('DS.canopy'):
  ob.scale.x*=.90;ob.scale.y*=.91;ob.scale.z*=.84
# Correct Kicker visual from source black-haired black tee, still exact existing Student R6 six bone/pivot hierarchy.
black=mat('kicker shirt and trousers','11151A');hair=mat('kicker black hair','111217')
K=B.data.objects['Student Blond']
for ob in K.children_recursive:
 if ob.type!='MESH':continue
 if 'hair' in ob.name.lower():cleanmat(ob,hair)
 elif any(k in ob.name for k in ['| Torso','| Left Leg','| Right Leg']):cleanmat(ob,black)
# Vendor shown in the provided source is white tracksuit with blue sport lines, brown short hair, not long-haired woman.
Vn=B.data.objects['Student White'];blue=mat('vendor cobalt sports trim','164CB7');white=mat('vendor ivory sports fabric','E5EFEC');brown=mat('vendor short dark brown hair','6D3E1E')
for ob in Vn.children_recursive:
 if ob.type!='MESH':continue
 if 'hair' in ob.name.lower():ob.hide_render=True
 elif any(k in ob.name for k in ['| Torso','| Left Arm','| Right Arm','| Left Leg','| Right Leg']):
  cleanmat(ob,white)
  # Actual visible source stripes; attach separate fabric strips to exterior surface of fixed native R6 body parts.
  lo=V([min(t.co[i] for t in ob.data.vertices) for i in range(3)]);hi=V([max(t.co[i] for t in ob.data.vertices) for i in range(3)])
  for k in range(2):
   z=lo.z+(hi.z-lo.z)*(.22+.10*k);q=box('vendor sports trim',(0,lo.y-.006,z),(hi.x-lo.x,.009,(hi.z-lo.z)*.053),blue);q.parent=ob
donor=B.data.objects.get('Student Blond hair');parent=next(x for x in Vn.children if x.type=='EMPTY' and ('Head' in x.name or 'head' in x.name))
if donor:
 q=donor.copy();q.data=donor.data.copy();s.collection.objects.link(q);q.name='R14 vendor sculpt short hair approved donor';q.parent=parent;cleanmat(q,brown)
# Source yellow roof fruit is a large yellow banana. Existing source geometry stays; tint fruit separate from green truck cab.
banana_mat=mat('banana fruit ripe yellow','F4CF16')
for o in B.data.objects:
 if o.type=='MESH' and o.parent and any(t in o.parent.name.lower() for t in ['banana hero','roof fruit','shower','rain']):
  cleanmat(o,banana_mat)
# Match clear source grass, road, view-angle layout. Camera positions from manual source landmarks per shot.
# We don't change base R6 root transforms unless the source action specifically requires blocking/pose.
roots={'Dad':D,'Son':B.data.objects['Son'],'Brother':B.data.objects['Brother'],'Neighbor':B.data.objects['Mom'],'Baby':B.data.objects['Baby'],'Player':K,'Truck':B.data.objects['DS.banana truck full assembly'],'Pond':B.data.objects['DS.park pond']}
def bounds(items):
 out=[];dg=B.context.evaluated_depsgraph_get()
 for r in items:
  for ob in [r,*r.children_recursive]:
   if ob.type=='MESH' and not ob.hide_render:
    ob=ob.evaluated_get(dg);out.extend(ob.matrix_world@V(v) for v in ob.bound_box)
 return out
# Exact body source motions on existing skeleton where R13 performed the wrong screen action.
def orient(n,world_delta):
 pb=D.pose.bones[n];v=D.matrix_world.to_quaternion().inverted()@V(world_delta);q=(pb.tail-pb.head).rotation_difference(v);p=pb.head.copy();pb.matrix=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current,group='R14 source true phase')
# Park introduction source outside brick pillar left side before the family is seen through gate.
for g in range(297,385):
 s.frame_set(g+1);u=(g-297)/87;k=(1-u)**.7
 for actor,off in [(roots['Dad'],(-5.4*k,+2.8*k)),(roots['Son'],(-3.9*k,+2.5*k)),(roots['Brother'],(-4.0*k,+2.4*k)),(roots['Baby'],(-9.1*k,+2.1*k))]:
  p=actor.location.copy();p.x+=off[0];p.y+=off[1];actor.location=p;actor.keyframe_insert(data_path='location',frame=g+1,group='R14 original park pathway')
 # Move exactly same held sign with Baby's displaced root while passing entrance, not regenerate prop.
 sign=B.data.objects['DS.back sign'];p=sign.location.copy();p.x-=9.1*k;p.y+=2.1*k;sign.location=p;sign.keyframe_insert(data_path='location',frame=g+1)
# The source shove cut already starts with Dad being thrown laterally. Old interpolation resets to standing on the second cut.
# Place genuine horizontal body in the intended fall trajectory at g1000; source physics no levitating body.
traj=[]
for g in range(978,1048):
 s.frame_set(g+1);b=B.context;b.view_layer.update();u=max(0,min(1,(g-978)/69));e=u*u*(3-2*u);D.rotation_euler=(0,math.radians(15+75*e),math.radians(-22));D.location.x=184.0+5.6*e;D.location.y=.72+2.2*e;D.location.z=1.10+1.4*math.sin(math.pi*u);D.keyframe_insert(data_path='rotation_euler',frame=g+1,group='R14 real lateral fall');D.keyframe_insert(data_path='location',frame=g+1,group='R14 real lateral fall');b.view_layer.update();traj.append({'ordinal':g,'tilt_deg':math.degrees(D.rotation_euler.y),'hip':list(D.location)})
# Source body restoration is a stand-up transformation / arms spread in front of truck, not bend into cab; existing rig only.
for g in range(1718,1768):
 s.frame_set(g+1);u=(g-1718)/49;e=u*u*(3-2*u);D.location=(183.0-.68*e,-.1,.72);D.rotation_euler=(0,0,-.12);D.keyframe_insert(data_path='location',frame=g+1);D.keyframe_insert(data_path='rotation_euler',frame=g+1);B.context.view_layer.update()
 orient('Left Arm',(-1.2-1.9*e,.12,.85+1.25*e));orient('Right Arm',(1.2+1.9*e,.12,.85+1.25*e))
 for n in ['Left Leg','Right Leg']:orient(n,(0,.04,-2.8))
# V1 camera use absolute eye azimuth and elevations from source orientation. Two anchor groups for precise framing:
# primary visual target and a secondary foreground/background landmark, e.g. gate, bench, truck, pond.
# The bounds solve removes generic repeated frontal shots; does not enlarge actor to fake source.
C=[
(321,'Dad',.48,.43,.52,-106,10),(409,'Dad',.63,.47,.51,-93,6),(462,'Dad',.56,.52,.78,-112,1),(504,'Dad',.52,.40,.52,-61,5),
(561,'Brother',.40,.61,.57,-104,10),(632,'Player',.56,.38,.31,-91,8),(703,'Brother',.47,.58,.69,-131,6),(752,'Brother',.48,.55,.65,-99,5),(819,'Player',.72,.36,.34,-100,9),
(883,'Neighbor',.48,.60,.50,-90,9),(929,'Dad',.77,.48,.68,-93,10),(976,'Dad',.70,.52,.68,-91,10),
(1024,'Dad',.55,.34,.31,-93,19),(1066,'Son',.54,.55,.58,-108,7),(1104,'Neighbor',.35,.48,.33,-103,35),(1149,'Dad',.55,.63,.38,-90,52),(1209,'Neighbor',.50,.54,.67,-95,5),
(1251,'Baby',.42,.66,.20,-102,6),(1344,'Baby',.53,.58,.29,-100,5),(1383,'Baby',.48,.56,.24,-100,7),(1430,'Neighbor',.74,.48,.20,-87,35),
(1505,'Truck',.55,.56,.60,-90,6),(1545,'Truck',.54,.53,.74,-108,5),(1586,'Dad',.57,.58,.39,-90,9),(1648,'Dad',.50,.57,.43,-89,7),(1696,'Dad',.71,.50,.52,-90,7),(1742,'Dad',.51,.57,.70,-91,4),(1792,'Dad',.72,.56,.47,-101,7),(1898,'Truck',.58,.38,.57,-100,8),(1986,'Pond',.49,.67,.78,-97,10),(2060,'Pond',.48,.68,.75,-101,15),(2100,'Neighbor',.37,.41,.40,-96,14),(2140,'Dad',.51,.57,.67,-90,5),(2245,'Neighbor',.49,.54,.69,95,6),(2322,'Dad',.56,.52,.80,-90,5),(2370,'Baby',.60,.58,.26,-86,9),(2427,'Neighbor',.40,.61,.45,-85,9),(2492,'Dad',.70,.44,.69,-125,7),(2581,'Dad',.56,.39,.71,-117,4),(2633,'Neighbor',.52,.6,.61,-110,5),(2678,'Dad',.52,.46,.62,-97,5),(2750,'Neighbor',.52,.61,.47,-90,14),(2834,'Son',.65,.64,.37,-90,6),(2909,'Son',.54,.58,.58,-90,6)]
cuts=[c[0] for c in json.loads(Path(os.environ['DAD_ART_CUTS']).read_text())]+[2916];keys=[];objrows=[]
for i,(g,who,x,y,h,az,el) in enumerate(C):
 a,z=cuts[i+5],cuts[i+6]-1
 for f in sorted({a,g,z,(a+z)//2}):
  s.frame_set(f+1);B.context.view_layer.update();pts=bounds([roots[who]])
  if len(pts)<8:continue
  mid=V([(min(t[k] for t in pts)+max(t[k] for t in pts))/2 for k in range(3)]);aa,ee=map(math.radians,(az,el));dv=V((math.cos(ee)*math.cos(aa),math.cos(ee)*math.sin(aa),math.sin(ee)));ro=(-dv).to_track_quat('-Z','Y');rt=ro@V((1,0,0));up=ro@V((0,1,0));vv=max(up.dot(t) for t in pts)-min(up.dot(t) for t in pts);distance=max(3.0,vv*cam.data.lens/cam.data.sensor_height/h);shift=V((0,0,0))
  for j in range(7):
   cam.location=mid+dv*distance+shift;cam.rotation_euler=ro.to_euler();B.context.view_layer.update();pp=[world_to_camera_view(s,cam,t) for t in pts];l,r,b0,t0=min(t.x for t in pp),max(t.x for t in pp),min(t.y for t in pp),max(t.y for t in pp);distance*=max(.65,min(1.5,(t0-b0)/h));one=distance*cam.data.sensor_height/cam.data.lens;shift+=rt*((l+r)/2-x)*one*.5625*.86+up*((b0+t0)/2-(1-y))*one*.86
  keys.append((f+1,cam.location.copy(),cam.rotation_euler.copy()))
  if f==g:objrows.append({'g':g,'target':who,'camera':list(cam.location),'orientation':list(cam.rotation_euler),'visible_primary_bbox':(l,b0,r,t0)})
for fc in cam.animation_data.action.fcurves:
 if fc.data_path in ['location','rotation_euler']:
  for key in list(fc.keyframe_points)[::-1]:
   if key.co.x>297:fc.keyframe_points.remove(key)
for f,p,r in keys:cam.location=p;cam.rotation_euler=r;cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
for fc in cam.animation_data.action.fcurves:
 for key in fc.keyframe_points:key.interpolation='LINEAR'
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14G.blend'),compress=True,relative_remap=False)
(P/'qa/R14G-outdoor-landmarks.json').write_text(json.dumps({'cameras':objrows,'fall_pose':traj},indent=2))

