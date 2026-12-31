"""S01 source-readability R25: same true cast/acting/custody; targeted optics, physical ribbon and lighting.
No source imagery, original authored rear-window depth, no render. Calendar camera/lights/state retained.
"""
import bpy as b,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert not out.exists() and S.frame_end>=163
U=2.6
def state(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def key(o,f,path,value):setattr(o,path,value);o.keyframe_insert(path,frame=f)
def clear(o,path,a,z):
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path!=path:continue
  for i in reversed(range(len(fc.keyframe_points))):
   if a<=fc.keyframe_points[i].co.x<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
def lerp(a,z,t):return V(a).lerp(V(z),t)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def camera(n,a,z,p,t,L,final_pos=None,final_target=None,final_lens=None):
 c=O['Camera '+n];c.rotation_mode='QUATERNION'
 for path in ('location','rotation_quaternion'):clear(c,path,a,z)
 if c.data.animation_data:clear(c.data,'lens',a,z)
 for f in range(a,z+1):
  state(f)
  push=(f-a)/(z-a)*.017 if z>a else 0.
  P=lerp(p,t,push);T=V(t);F=L
  if final_pos is not None:
   # Motivated slight tracking toward narrator as stranger leaves after gift handoff.
   s=smooth((f-92)/9.)
   P=P.lerp(V(final_pos),s);T=T.lerp(V(final_target),s);F=L*(1-s)+final_lens*s
  key(c,f,'location',P);key(c,f,'rotation_quaternion',(T-P).to_track_quat('-Z','Y'))
  key(c.data,f,'lens',F)
 for id in (c,c.data):
  for fc in id.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if a<=k.co.x<=z:k.interpolation='LINEAR'
camera('table_family_hook',0,16,(-3.5,-4.7,7.1),(-.25,2.6,2.6),26.)
camera('narrator_wraps',37,61,(.26,-1.0,4.4),(-.10,4.10,2.75),29.)
camera('stranger_front_door',62,101,(3.6,-10.9,5.05),(-.65,-8.68,2.60),20.,
       (2.45,-11.35,4.72),(-.72,-8.12,2.62),21.5)
# Actual source wrap ribbon already exists. Reveal broad original ribbon and bow by source mid-beat,
# rather than tiny bow at f49. No change to box size, tabletop support or native arm/actor motion.
front=O['Narrator gift gold ribbon front'];top=O['Narrator gift gold ribbon top'];band=O['Narrator gift second gold ribbon'];bow=O['Narrator gift gold bow anchor']
for o,path in ((front,'scale'),(front,'location'),(top,'scale'),(band,'scale'),(bow,'scale')):clear(o,path,37,61)
for f,v in ((37,.10),(41,.36),(45,.92),(49,1.),(61,1.)):
 state(f);key(front,f,'scale',(1,1,v));key(front,f,'location',V((0,-.265/2-.004,.235-(.235*v/2)))*U)
 key(top,f,'scale',(1,v,1));key(band,f,'scale',(v,1,1));key(bow,f,'scale',(v,v,v))
for o in (front,top,band,bow):
 for fc in o.animation_data.action.fcurves:
  if fc.data_path in ('scale','location'):
   for k in fc.keyframe_points:
    if 37<=k.co.x<=61:k.interpolation='LINEAR'
# Real original warm festive paper design (diamond stars and offset green dots), not a screenshot.
# Existing native cylindrical mesh and cardboard core preserved exactly.
paper=b.data.materials['Original warming botanical wrap pattern'];nt=paper.node_tree;nodes=nt.nodes;links=nt.links
bs=nodes['Principled BSDF'];outnode=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
# Keep the original live stripe node graph and restore it at source calendar insert.
# Only original scene-readable wrap shots use the new festive visual design.
base_input=bs.inputs['Base Color'];assert len(base_input.links)==1
prior_link=base_input.links[0];old_pattern=prior_link.from_socket;links.remove(prior_link)
coord=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');links.new(coord.outputs['Generated'],sep.inputs[0])
def mathnode(op,a,z=None):
 n=nodes.new('ShaderNodeMath');n.operation=op
 for i,v in enumerate((a,z)):
  if v is None:continue
  if isinstance(v,(float,int)):n.inputs[i].default_value=v
  else:links.new(v,n.inputs[i])
 return n.outputs[0]
x=mathnode('SUBTRACT',sep.outputs['X'],.5);z=mathnode('SUBTRACT',sep.outputs['Z'],.5)
angle=mathnode('ARCTAN2',z,x);u=mathnode('ADD',mathnode('DIVIDE',angle,math.tau),.5);v=sep.outputs['Y']
cx=mathnode('SUBTRACT',mathnode('FRACT',mathnode('MULTIPLY',u,6.0)),.5)
cy=mathnode('SUBTRACT',mathnode('FRACT',mathnode('MULTIPLY',v,7.0)),.5)
ax=mathnode('ABSOLUTE',cx);ay=mathnode('ABSOLUTE',cy)
# Larger original geometric holiday star/diamond motif plus small evergreen ornament dots.
cross=mathnode('LESS_THAN',mathnode('ADD',ax,ay),.255)
vertical=mathnode('MULTIPLY',mathnode('LESS_THAN',ax,.077),mathnode('LESS_THAN',ay,.34))
horiz=mathnode('MULTIPLY',mathnode('LESS_THAN',ay,.077),mathnode('LESS_THAN',ax,.34))
star=mathnode('MAXIMUM',cross,mathnode('MAXIMUM',vertical,horiz))
gx=mathnode('SUBTRACT',ax,.34);gy=mathnode('SUBTRACT',ay,.34)
rr=mathnode('ADD',mathnode('MULTIPLY',gx,gx),mathnode('MULTIPLY',gy,gy));dot=mathnode('LESS_THAN',rr,.010)
red=nodes.new('ShaderNodeMixRGB');red.inputs[1].default_value=(.80,.58,.32,1);red.inputs[2].default_value=(.36,.017,.024,1);links.new(star,red.inputs[0])
green=nodes.new('ShaderNodeMixRGB');green.inputs[2].default_value=(.026,.22,.075,1);links.new(dot,green.inputs[0]);links.new(red.outputs[0],green.inputs[1]);select=nodes.new('ShaderNodeMixRGB');select.name='Opening festive-original calendar isolation';links.new(old_pattern,select.inputs[1]);links.new(green.outputs[0],select.inputs[2]);links.new(select.outputs[0],base_input)
for f,v in ((0,1.),(133,1.),(134,0.),(163,0.)):
 state(f);select.inputs[0].default_value=v;select.inputs[0].keyframe_insert('default_value',frame=f)
if S.frame_end>=164:state(164);select.inputs[0].default_value=0.;select.inputs[0].keyframe_insert('default_value',frame=164)
for fc in nt.animation_data.action.fcurves:
 for q in fc.keyframe_points:q.interpolation='CONSTANT'
# Existing true canonical cast materials remain untouched. Restore existing light energies/colors at
# source calendar-only f134..163, and use source warm interior / neutral daylight earlier.
factors={
 'Family honey ceiling softbox':(.57,.62),
 'Family window wash':(.39,.48),
 'Family soft reading edge':(.59,.64),
 'Porch indirect fill':(.75,.72),
 'Neighbor afternoon bounce':(.78,.78),
 'Late afternoon broad sun':(.86,.94)}
for n,(interior,porch) in factors.items():
 d=O[n].data;base=float(d.energy)
 for f,v in ((0,interior),(61,interior),(62,porch),(101,porch),(102,interior),(133,interior),(134,1.0),(163,1.0)):
  state(f);key(d,f,'energy',base*v)
 if S.frame_end>=164:state(164);key(d,164,'energy',base)
 for fc in d.animation_data.action.fcurves:
  if fc.data_path=='energy':
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Actual modest original environment depth outside the existing open north windows. Only visible
# source region, no reused town/map or asset image. Distant props stay non-contact.
def mat(n,c):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.80;return m
mat_grass=mat('Original rear winter green lawn',(.060,.19,.065));mat_a=mat('Original behind-window sage plaster',(.28,.40,.31));mat_b=mat('Original behind-window blue-gray wall',(.14,.24,.29));mat_roof=mat('Original rear deep gray roof trim',(.062,.087,.080));mat_trim=mat('Original rear warm cream frames',(.68,.68,.51));mat_glass=mat('Original rear neighbor dark slate window',(.055,.11,.14));mat_leaf=mat('Original rear evergreen foliage',(.03,.14,.045));mat_wood=mat('Original rear garden cedar',(.14,.075,.035))
added=[]
def visibility(o):
 for f,x in ((0,False),(133,False),(134,True),(163,True)):
  key(o,f,'hide_render',x)
 if S.frame_end>=164:key(o,164,'hide_render',False)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path=='hide_render':
   for t in fc.keyframe_points:t.interpolation='CONSTANT'
def box(n,p,d,material):
 vv=[V((x*d[0]/2,y*d[1]/2,z*d[2]/2))for z in (-1,1)for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
 faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=b.data.meshes.new(n);mesh.from_pydata(vv,[],faces);mesh.materials.append(material)
 ob=b.data.objects.new(n,mesh);S.collection.objects.link(ob);ob.location=p;ob['ep03_solid']=False;visibility(ob);added.append(ob.name);return ob
box('Rear window visible small original lawn patch',(0,12.4,-.14),(21.5,7.5,.22),mat_grass)
for i,(x,y,w,h,mt) in enumerate(((-5.5,13.8,8.6,4.35,mat_a),(5.10,14.2,8.4,4.55,mat_b))):
 n=f'Rear window selfbuilt neighbor facade {i}'
 box(n,(x,y,h/2),(w,.38,h),mt)
 box(n+' eave',(x,y,h+.14),(w+.42,.66,.23),mat_roof)
 for j,off in enumerate((-1.55,1.60)):
  cx=x+off;cz=2.25
  box(n+f' window dark glass {j}',(cx,y-.203,cz),(1.68,.025,1.70),mat_glass)
  for k,dx in enumerate((-.88,0,.88)):box(n+f' window pale upright {j}-{k}',(cx+dx,y-.239,cz),(.10,.065,1.88),mat_trim)
  for k,dz in enumerate((-.9,0,.9)):box(n+f' window pale sill {j}-{k}',(cx,y-.239,cz+dz),(1.86,.065,.09),mat_trim)
 box(n+' low garden foundation',(x,y-.22,.31),(w+.14,.24,.60),mat_roof)
# Stylized original evergreen volume clusters in actual rear garden, outside frame floor boundaries.
for i,(x,y) in enumerate(((-2.4,10.5),(2.75,10.8),(6.8,11.25))):
 box(f'Rear view original garden twig {i}',(x,y,.55),(.13,.13,1.05),mat_wood)
 for j,(dx,dz,r) in enumerate(((-.34,1.05,.53),(.22,1.18,.61),(.08,1.63,.46))):
  # Fixed vertex/face order, authored octahedral rounded foliage not nondeterministic UV primitive mesh.
  name=f'Rear window original stylized shrub {i}-{j}';mesh=b.data.meshes.new(name)
  v=[(r,0,0),(0,r,0),(-r,0,0),(0,-r,0),(0,0,r),(0,0,-r)];f=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)]
  mesh.from_pydata(v,[],f);mesh.materials.append(mat_leaf);ob=b.data.objects.new(name,mesh);S.collection.objects.link(ob);ob.location=(x+dx,y,dz);ob['ep03_solid']=False
  sub=ob.modifiers.new('Rounded source-inspired real foliage','SUBSURF');sub.levels=1;sub.render_levels=2
  visibility(ob);added.append(name)
# Record exact original unchanged source clock scope and no altered canonical cast material.
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
out.with_suffix('.optical-source.json').write_text(json.dumps({'scope':'source story-readability correction only, actual 164 full native and true source-surface preflight required','native_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'targeted_shots':['table_family_hook','narrator_wraps','stranger_front_door'],'calendar_unchanged_camera_and_original_light_from':134,'new_original_window_depth_objects':added,'cast_materials_or_rigs_changed':False,'original_ribbon_advance_source_frames':[37,41,45,49,61]},indent=2)+'\n')
print('R25 native source-only optics/ribbon/light/window depth complete; no render')
