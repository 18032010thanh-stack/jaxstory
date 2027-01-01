"""R20 actual source-style form/material correction. Blender native authoring only; never renders.
Apply to exact reconstructed R19 S01 or full prior base for geometry-only physical occupancy.
"""
import bpy as B,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.noise import noise_vector
S=B.context.scene;P=Path(B.data.filepath).resolve()
assets,recipe,target,report=map(lambda q:Path(q).resolve(),sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+5])
geometry_only='--geometry-only-full-occupancy' in sys.argv
R=json.loads(recipe.read_text());provenance=json.loads((assets/'verified-source.json').read_text())
H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert R['source_sha256']=='4dfc9cb5da47a6c7f92a0f93cca27656bcc2e17a1633163c1e08c6e2124db555'
assert R['owner_style_revision_commit']=='cf5ac1c485ed5d98295b61f7bd7e11994fe6680d'
assert (not target.exists()) and (not report.exists())
if not geometry_only:
 assert P.name=='Parking_R19_Stock1080_Witness.blend'
 assert (S.frame_start,S.frame_end,S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.fps,S.render.fps_base)==(1,147,1080,1920,100,30,1.)
 assert S.render.engine=='CYCLES' and S.cycles.samples==5 and S.cycles.use_denoising
 assert S.view_settings.view_transform=='Standard' and abs(S.view_settings.exposure+.17)<1e-5
 assert [m.frame for m in sorted(S.timeline_markers,key=lambda m:m.frame)if m.camera and 1<=m.frame<=147]==[1,26,52,71,109,125]
assert provenance['creator']=='RGS_Dev' and provenance['license']=='CC0 1.0'
assert provenance['mirror_pin']=='027ac510f21e43fdf4ed3f8f8dd655de606e4fab'
for x in provenance['files']:assert H(assets/x['file'])==x['sha256'] and (assets/x['file']).stat().st_size==x['bytes']
assert 'CC0 License' in (assets/'License.txt').read_text()
roots=[S.objects[n] for n in ('Redhead','DAD | R6','BabySister','KarenDriver')]
prot={o for r in roots for o in [r,*r.children_recursive]}
toy=S.objects['TOY | bubble coupe root'];blue=S.objects['Blue sedan']
prop_ids=[S.objects[n]for n in R['fixed_prop_anchor_names'] if n in S.objects]
all_cams=[o for o in S.objects if o.type=='CAMERA']
L=S.objects.get('R17 face-linked driver insert bounce')
if not geometry_only:assert L and tuple(L.light_linking.receiver_collection.objects)==(S.objects['BabySister | Head'],)
pm={sl.material for o in prot if o.type=='MESH' for sl in o.material_slots if sl.material}
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def matx(m):return [round(float(v),8)for row in m for v in row]
def fixed_state(f):
 S.frame_set(f);B.context.view_layer.update();dg=B.context.evaluated_depsgraph_get()
 ids={}
 for o in sorted(set(prot)|set(prop_ids)|set(all_cams)|({L} if L else set()),key=lambda q:q.name):
  ev=o.evaluated_get(dg);v=[o.type,matx(ev.matrix_world),bool(ev.hide_render),o.data.name if o.type=='MESH' else None]
  if o.type=='ARMATURE':v.append([matx(z.matrix)for z in ev.pose.bones])
  if o.type=='CAMERA':v.append([ev.data.lens,ev.data.clip_start,ev.data.clip_end])
  if o.type=='LIGHT':v.append([ev.data.energy,ev.data.angle,list(ev.data.color)])
  if o in prot and o.type=='MESH':v.append([m.material.name if m.material else None for m in o.material_slots])
  ids[o.name]=v
 return digest([ids,S.camera.name if S.camera else ''])
def protected_geometry():
 return digest({o.name:[o.data.name,[list(v.co)for v in o.data.vertices],[list(p.vertices)for p in o.data.polygons]]
                for o in sorted(prot,key=lambda q:q.name)if o.type=='MESH'})
def protected_materials():
 out={}
 for m in sorted(pm,key=lambda b:b.name):
  nt=m.node_tree
  if not nt:out[m.name]=list(m.diffuse_color);continue
  nodes=[]
  for n in sorted(nt.nodes,key=lambda q:q.name):
   row=[]
   for x in n.inputs:
    if x.is_linked or not hasattr(x,'default_value'):continue
    v=x.default_value
    if isinstance(v,(str,bool,int,float)):row.append((x.identifier,v))
    else:
     try:row.append((x.identifier,[float(q)for q in v]))
     except (TypeError,ValueError):row.append((x.identifier,type(v).__name__))
   nodes.append((n.name,n.bl_idname,row,getattr(getattr(n,'image',None),'name',None)))
  out[m.name]=[list(m.diffuse_color),nodes,sorted((x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier)for x in nt.links)]
 return digest(out)
frames=range(1,148) if not geometry_only else (1,106,147,185,295,600,900,1386)
before=[fixed_state(f)for f in frames];G0=protected_geometry();S.frame_set(1);B.context.view_layer.update();M0=protected_materials()
roots_before={r.name:matx(r.matrix_world)for r in S.objects if r.name.startswith('Occupied bay supporting car') and r.type=='EMPTY'}
def rgb(s):
 x=[int(s[k:k+2],16)/255 for k in (0,2,4)]
 return tuple(a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4 for a in x)
def rgba(s):return (*rgb(s),1.)
def mat(name,color,rough=.68,spec=.18,metal=0):
 n=B.data.materials.new('R20 '+name);n.use_nodes=True;n.diffuse_color=rgba(color)
 p=n.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgba(color);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=spec;p.inputs['Metallic'].default_value=metal
 return n
def one(o):
 m=o.material_slots[0].material
 assert m and m not in pm,o.name
 return m
def replace_mesh(o,root,vertices,faces,mats,mi=None,smooth=False,source_smooth=None):
 assert o.type=='MESH' and o not in prot and o not in prop_ids
 B.context.view_layer.update()
 M=(root.matrix_world.inverted()@o.matrix_world).inverted()
 mesh=B.data.meshes.new('R20 actual '+o.name)
 mesh.from_pydata([M@V(v) for v in vertices],[],faces);mesh.update()
 assert len(mesh.polygons)==len(faces)
 for m in mats:mesh.materials.append(m)
 for i,p in enumerate(mesh.polygons):
  if mi is not None:p.material_index=mi[i]
  p.use_smooth=bool(smooth if source_smooth is None else source_smooth[i] or smooth)
 if smooth and hasattr(mesh,'set_sharp_from_angle'):
  mesh.set_sharp_from_angle(angle=math.radians(43))
 o.modifiers.clear();o.data=mesh
 for s in o.material_slots:s.link='DATA'
 return mesh
def gen_loft(rings):
 n=len(rings[0]);vertices=[v for r in rings for v in r]
 faces=[tuple(reversed(range(n)))]
 for k in range(len(rings)-1):
  for i in range(n):faces.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
 faces.append(tuple((len(rings)-1)*n+i for i in range(n)))
 return vertices,faces
def orient_faces(verts,faces):
 import bmesh
 bm=bmesh.new()
 for v in verts:bm.verts.new(v)
 bm.verts.ensure_lookup_table()
 for f in faces:
  try:bm.faces.new([bm.verts[i]for i in f])
  except ValueError:pass
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.verts.index_update()
 f=[tuple(v.index for v in x.verts)for x in bm.faces];bm.free();return f
def named(prefix):return sorted([o for o in S.objects if o.name==prefix or o.name.startswith(prefix+'.')],key=lambda o:o.name)
def toy_mesh(o,verts,faces):
 f=orient_faces(verts,faces)
 return replace_mesh(o,toy,verts,f,[one(o)],smooth=True)
# Source rounded tub, real open cockpit. Geometry uses only old bounded outer
# envelopes and moves inner faces outward from seated baby (no new solid body).
toy_changes=[]
for o in named('Toy rounded pink outer threshold'):
 sg=-1 if o.location.x<0 else 1
 rings=[]
 for y,xout,top in [(-1.205,.765,.78),(-1.15,.835,.84),(-1.02,.885,.90),(-.78,.905,.935),(-.44,.91,.948),(.0,.91,.952),(.45,.91,.95),(.80,.902,.936),(1.08,.88,.90),(1.22,.83,.865),(1.275,.755,.79)]:
  xin=min(.72,xout-.06);low=.423
  cross=[(xin,low+.035),(xin+.025,low),(xout-.027,low+.012),(xout,low+.09),(xout,top-.13),(xout-.035,top-.016),(xin+.024,top),(xin,top-.045)]
  rings.append([(sg*x,y,z)for x,z in cross])
 v,f=gen_loft(rings);toy_mesh(o,v,f);toy_changes.append(o.name)
for o in named('Toy side molded shoulder'):
 sg=-1 if o.location.x<0 else 1;rings=[]
 for y,r,z in [(-.635,.84,.925),(-.58,.885,.964),(-.38,.939,1.01),(0,.947,1.04),(.4,.947,1.035),(.7,.906,1.0),(.815,.842,.938)]:
  inn=max(.725,r-.185)
  cross=[(inn,z-.115),(inn+.013,z-.16),(r-.03,z-.16),(r,z-.104),(r-.012,z-.025),(r-.05,z),(inn+.035,z),(inn,z-.025)]
  rings.append([(sg*x,y,w)for x,w in cross])
 v,f=gen_loft(rings);toy_mesh(o,v,f);toy_changes.append(o.name)
for name,front in [('Toy blush front beam',True),('Toy rear bright panel',False)]:
 o=S.objects[name];rings=[]
 for x,amount,z in [(-.858,.22,.80),(-.82,.45,.85),(-.72,.73,.905),(-.55,.94,.948),(-.25,1,.958),(0,1,.959),(.25,1,.958),(.55,.94,.948),(.72,.73,.905),(.82,.45,.85),(.858,.22,.8)]:
  edge=1.23+.22*amount if front else 1.15+.235*amount
  inside=1.13 if front else 1.095
  low=.435;sg=-1 if front else 1
  cross=[(inside,low+.045),(inside+.018,low),(edge-.022,low+.015),(edge,low+.094),(edge,z-.115),(edge-.035,z-.02),(inside+.025,z),(inside,z-.045)]
  rings.append([(x,sg*y,w)for y,w in cross])
 v,f=gen_loft(rings);toy_mesh(o,v,f);toy_changes.append(o.name)
# Actual narrow curved pillar tubes and elliptical molded roof. A true 3D
# cover same maximum envelope, no moved child, camera, seat, rim or wheel pivot.
def tube_path(points,radii,steps=16):
 rings=[]
 for i,(p,r) in enumerate(zip(points,radii)):
  p=V(p);a=V(points[max(i-1,0)]);b=V(points[min(i+1,len(points)-1)]);t=(b-a).normalized();u=t.cross(V((0,1,0))).normalized();w=t.cross(u).normalized()
  rings.append([tuple(p+r*(math.cos(2*math.pi*h/steps)*u+math.sin(2*math.pi*h/steps)*w))for h in range(steps)])
 return gen_loft(rings)
for name,front in [('Front warm ivory pillar',True),('Rear warm ivory pillar',False)]:
 for o in named(name):
  sg=-1 if o.location.x<0 else 1
  if front:points=[(sg*.72,-.605,.92),(sg*.724,-.64,1.11),(sg*.726,-.66,1.37),(sg*.725,-.65,1.65),(sg*.71,-.61,1.9),(sg*.685,-.55,2.11),(sg*.66,-.48,2.18)]
  else:points=[(sg*.72,.665,.92),(sg*.728,.697,1.17),(sg*.728,.72,1.48),(sg*.719,.70,1.72),(sg*.704,.66,1.94),(sg*.68,.61,2.12),(sg*.65,.56,2.18)]
  v,f=tube_path(points,[.074,.078,.078,.08,.082,.09,.085]);toy_mesh(o,v,f);toy_changes.append(o.name)
o=S.objects['Warm ivory molded toy canopy'];N=64;rings=[]
# broad, pill-like silhouette; keep child interior underside ≥2.11, original
# maximum2.34. Crown has real gentle dome and rolled edge.
def roof_ring(r,z):
 a=[]
 for i in range(N):
  t=2*math.pi*i/N;cs=math.cos(t);sn=math.sin(t);p=2/3.6
  x=.85*r*math.copysign(abs(cs)**p,cs)
  y=.045+.76*r*math.copysign(abs(sn)**p,sn)
  a.append((x,y,z))
 return a
for r,z in [(0.035,2.165),(.25,2.162),(.55,2.151),(.83,2.138),(.95,2.122),(.985,2.13),(1,2.184),(.97,2.232),(.88,2.266),(.66,2.303),(.37,2.328),(.035,2.337)]:rings.append(roof_ring(r,z))
v,f=gen_loft(rings);toy_mesh(o,v,f);toy_changes.append(o.name)
# Iconic eyes and tiny genuinely red axle pins (not a hidden procedural mask).
for i,sg in enumerate((-1,1)):
 suf='' if i==0 else '.001';center=V((sg*.47,-1.446,.91));newcenter=V((sg*.235,-1.444,1.016))
 for key in ('Toy big white face eye','Toy round dark pupil','Toy eye catchlight'):
  o=S.objects[key+suf];old=o.location.copy();scale=.78
  o.location=newcenter+(old-center)*scale;o.scale*=scale;toy_changes.append(o.name)
redpin=mat('toy true small red axle pin','C32936',.44,.23)
for o in named('Toy cream axle cap'):
 o.scale.y*=.42;o.scale.z*=.42
 assert o not in prot
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=redpin;toy_changes.append(o.name)
if not geometry_only:
 for o in named('Toy actual rubber wheel'):
  m=one(o);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.47;p.inputs['Specular IOR Level'].default_value=.25
# Passive source-like right amber corner marker, actual box physically attached
# to rounded nose (left original blinker and its exact active control remain).
amber=mat('toy passive source amber marker','C48936',.49,.19)
v=[(x,y,z) for z in (.515,.685) for y in (-1.465,-1.332) for x in (.574,.758)]
f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
mesh=B.data.meshes.new('R20 genuine passive amber marker');mesh.from_pydata(v,[],f);mesh.update();mesh.materials.append(amber)
marker=B.data.objects.new('Toy source passive amber marker',mesh);S.collection.objects.link(marker);marker.parent=toy
mod=marker.modifiers.new('Source molded rounded marker edges','BEVEL');mod.width=.018;mod.segments=3
B.context.view_layer.update()
# Real CC0 source five differentiated vehicles. All source vertices/faces and
# authored material assignments imported, normalized within previous envelope.
old_scene=set(S.objects);vehicle={}
for kind in R['vehicles']['variants']:
 path=assets/(kind+'.fbx');before_import=set(B.data.objects)
 B.ops.import_scene.fbx(filepath=str(path),use_anim=False)
 B.context.view_layer.update()
 added=[o for o in B.data.objects if o not in before_import];meshes=[o for o in added if o.type=='MESH']
 assert len(meshes)==5 and sum('wheel' in o.name.lower()for o in meshes)==4,(kind,[o.name for o in meshes])
 body=next(o for o in meshes if 'wheel' not in o.name.lower())
 rows={}
 for o in meshes:
  pts=[o.matrix_world@v.co for v in o.data.vertices]
  key='body' if o==body else ('rear' if sum(v.y for v in pts)/len(pts)>0 else 'front')+'_'+('left' if sum(v.x for v in pts)/len(pts)>0 else 'right')
  rows[key]={'verts':[tuple(v)for v in pts],'faces':[tuple(p.vertices)for p in o.data.polygons],'mat_idx':[p.material_index for p in o.data.polygons],'materials':[m.name.split('.')[0]for m in o.data.materials],'smooth':[p.use_smooth for p in o.data.polygons]}
 points=[V(v)for r in rows.values()for v in r['verts']];lo=tuple(min(v[i]for v in points)for i in range(3));hi=tuple(max(v[i]for v in points)for i in range(3))
 assert set(rows)=={'body','rear_left','rear_right','front_left','front_right'}
 vehicle[kind]={'rows':rows,'lo':lo,'hi':hi,'sha256':H(path)}
 for o in sorted(added,key=lambda q:q.name,reverse=True):B.data.objects.remove(o,do_unlink=True)
assert set(S.objects)==old_scene
global_mats={'windows':mat('deep real auto glass','263B50',.32,.37,.06),
 'headlights':mat('clear pale auto lamp','DCE3E8',.32,.42,.12),
 'rear lights':mat('real garnet lamp','BA2431',.36,.28),
 'body black':mat('black charcoal trim','242A2D',.58,.24),
 'body white':mat('subtle brushed silver badge','DEE2E0',.42,.32,.15),
 'wheels':mat('brushed wheel alloy','AAB2B6',.40,.32,.22),
 'tires':mat('road vehicle tire','202328',.78,.16)}
colors=R['vehicles']['paint_palette'];paint_mats={}
def paint(c):
 if c not in paint_mats:paint_mats[c]=mat('source auto paint '+c,c,.39,.31,.12)
 return paint_mats[c]
def material_key(source,c):
 if source in global_mats:return global_mats[source]
 if source.startswith('body '):return paint(c)
 raise ValueError('Unexpected licensed source material '+source)
def wheel_key(root,o):
 inv=root.matrix_world.inverted()
 pts=[inv@o.matrix_world@v.co for v in o.data.vertices];x=sum(v.x for v in pts)/len(pts);y=sum(v.y for v in pts)/len(pts)
 return ('rear' if y>0 else 'front')+'_'+('left' if x>0 else 'right')
parked_roots=sorted([o for o in S.objects if o.name.startswith('Occupied bay supporting car')and o.type=='EMPTY'],key=lambda o:o.name)
chosen=[]
for i,root in enumerate([blue,*parked_roots]):
 meshes=[o for o in root.children_recursive if o.type=='MESH']
 if root==blue:
  body=next(o for o in meshes if o.name=='Blue sedan mesh body')
  wheels=[o for o in meshes if o.name.startswith('Blue sedan mesh wheel-')]
  kind='Sedan';color='286BC6';dims=[2.62,5.43,2.12]
 else:
  body=next(o for o in meshes if o.name.startswith('Parked car body'))
  wheels=[o for o in meshes if o.name.startswith('Parked wheel')]
  # Deterministic based on existing immutable root name suffix so same variant
  # selected in scoped and full source native, not list-index drift.
  idx=int(root.name.split('.')[-1]) if '.' in root.name else 0
  kind=R['vehicles']['variants'][idx%len(R['vehicles']['variants'])]
  color=colors[idx%len(colors)];dims=R['vehicles']['target_vehicle_dimensions'][kind]
 assert len(wheels)==4
 old_by={'body':body,**{wheel_key(root,o):o for o in wheels}}
 assert set(old_by)==set(vehicle[kind]['rows'])
 raw=vehicle[kind];lo=raw['lo'];hi=raw['hi'];center=((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]);fit=[dims[i]/(hi[i]-lo[i])for i in range(3)]
 assert max(dims[i]/[2.62,5.43,2.12][i] for i in range(3))<=1.0001
 for key,o in old_by.items():
  r=raw['rows'][key];v=[tuple((p[i]-center[i])*fit[i]for i in range(3))for p in r['verts']]
  replace_mesh(o,root,v,r['faces'],[material_key(name,color)for name in r['materials']],r['mat_idx'],smooth=True,source_smooth=r['smooth'])
 # Do not leave old duplicate box/glass/lamp art falsely intersecting source
 # geometry. New verified CC0 mesh has true separate original material faces.
 extras=[o for o in meshes if o not in old_by.values()]
 assert all(o.name.startswith(('Parked car side glass','Parked colored taillamp','Parked headlight','Parked shaded rear glass','Parked shaded windshield')) for o in extras),(root.name,[o.name for o in extras])
 for o in extras:B.data.objects.remove(o,do_unlink=True)
 B.context.view_layer.update()
 inv=root.matrix_world.inverted()
 vals=[inv@o.matrix_world@v.co for o in old_by.values()for v in o.data.vertices]
 L0=[min(p[i]for p in vals)for i in range(3)];H0=[max(p[i]for p in vals)for i in range(3)]
 assert all(abs((H0[i]-L0[i])-dims[i])<.00002 for i in range(3)) and abs(L0[2])<.00002
 chosen.append({'root':root.name,'variant':kind,'creator':'RGS_Dev','source_sha256':raw['sha256'],'paint':color,'root_local_true_bounds':[L0,H0],'actual_source_objects':{key:len(raw['rows'][key]['verts'])for key in raw['rows']},'removed_redundant_box_overlays':len(extras)})
# Additional semantic surface styling and authored environment detail, only
# source S01 current actual scene; full prior native geometry-only check uses
# same car/toy physical shapes and no protected stage mutation.
details=[]
if not geometry_only:
 WN=S.world.node_tree;amb=WN.nodes['Background'];sky=WN.nodes['Clear authored sky seen by camera']
 G=R['world'];amp=sky.inputs['Strength'].default_value*2**S.view_settings.exposure
 skycol=lambda h:(*(x/amp for x in rgb(h)),1.)
 ramp=WN.nodes['Source blue sky natural directional gradient'].color_ramp
 ramp.elements[0].color=skycol(G['sky_horizon_srgb']);ramp.elements[-1].color=skycol(G['sky_zenith_srgb'])
 noise=WN.nodes['Soft original non-photographic sky cloud field']
 a=WN.nodes.new('ShaderNodeVectorMath');a.name='R20 broad horizontal irregular cloud field scale';a.operation='MULTIPLY';a.inputs[1].default_value=(1.65,1.65,3.8)
 WN.links.new(WN.nodes['Actual directional source sky coordinates'].outputs['Normal'],a.inputs[0]);WN.links.new(a.outputs['Vector'],noise.inputs['Vector'])
 noise.inputs['Scale'].default_value=2.25;noise.inputs['Detail'].default_value=1.5;noise.inputs['Roughness'].default_value=.55
 c=WN.nodes['Source soft low-contrast sky haze'].color_ramp
 for row,at,k in zip(c.elements,G['cloud_threshold'],G['cloud_mix']):row.position=at;row.color=(k,k,k,1)
 WN.nodes['Shared outdoor source sky and cloud color'].inputs[2].default_value=skycol(G['soft_cloud_srgb'])
 amb.inputs['Strength'].default_value=G['ambient_strength']
 for n,cfg in [('Late morning road-side key',G['key']),('Broad pale outdoor bounce',G['bounce'])]:
  l=S.objects[n].data;l.energy=cfg['energy'];l.angle=math.radians(cfg['angle_degrees'])
 # Actual visible irregular source aggregate, not displaced road geometry.
 o=S.objects['Parking asphalt'];m=one(o);nt=m.node_tree;p=nt.nodes['Principled BSDF']
 pos=nt.nodes['Real source material coordinate position'].outputs['Position']
 v=nt.nodes.new('ShaderNodeTexVoronoi');v.name='R20 irregular rounded mineral aggregate';v.voronoi_dimensions='3D';v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=10.5
 nt.links.new(pos,v.inputs['Vector'])
 cr=nt.nodes.new('ShaderNodeValToRGB');cr.name='R20 true source warm-cool irregular pebble boundaries';cr.color_ramp.interpolation='EASE'
 cr.color_ramp.elements[0].position=0;cr.color_ramp.elements[0].color=rgba('A0A9B5')
 cr.color_ramp.elements[-1].position=.54;cr.color_ramp.elements[-1].color=rgba('526378')
 for at,tone in [(.055,'8D9AA9'),(.13,'68798D'),(.27,'586B80')]:cr.color_ramp.elements.new(at).color=rgba(tone)
 nt.links.new(v.outputs['Distance'],cr.inputs['Fac'])
 mixed=nt.nodes.new('ShaderNodeMixRGB');mixed.name='R20 natural nonuniform mineral diffuse';mixed.blend_type='MIX';mixed.inputs[0].default_value=.64
 old=nt.nodes['Source measured matte pavement range'];nt.links.new(old.outputs['Color'],mixed.inputs[1]);nt.links.new(cr.outputs['Color'],mixed.inputs[2]);nt.links.new(mixed.outputs[0],p.inputs['Base Color'])
 bump=nt.nodes['Subtle actual pavement surface, not displaced geometry'];bump.inputs['Strength'].default_value=.10;bump.inputs['Distance'].default_value=.009
 # Real subtle crown shapes inside previous vox/AABB. No new contact or
 # billboard. Preserve existing trunk and routes, less spherical toy crowns.
 greens=[mat('source dark leaf '+c,c,.91,.1)for c in ('1D6A4B','277A50','348458','3F915E')]
 for i,o in enumerate(named('Style-matched crown cluster')):
  assert o.type=='MESH' and o not in prot
  m=o.data.copy();m.name='R20 organic source foliage '+o.name;o.data=m
  # centered actual mesh deformed only inward, deterministic per native vertex;
  # existing world footprint/height does not grow.
  pts=[v.co.copy()for v in m.vertices];center=sum(pts,V())/len(pts)
  for v in m.vertices:
   q=v.co-center
   if q.length<1e-8:continue
   n=q.normalized();phase=i*.91
   k=.88+.12*(.5+.5*math.sin(5*n.x+phase+2*n.z)*math.cos(4*n.y+phase-3*n.z))
   v.co=center+q*k
  m.materials.clear()
  for x in greens:m.materials.append(x)
  for f in m.polygons:
   q=f.center-center;u=q.normalized()if q.length else V((0,0,1))
   f.material_index=max(0,min(3,int(1.45+1.10*u.z+.63*math.sin(2.4*u.x+1.8*u.y+i*.6))))
   f.use_smooth=False
  if hasattr(m,'set_sharp_from_angle'):m.set_sharp_from_angle(angle=math.radians(50))
  for sl in o.material_slots:sl.link='DATA'
  details.append(o.name)
 # Add actual frame and lower rail on existing authored glazing planes;
 # real small depth variation and doors, not overlaid source images.
 def cube_mesh(name,center,dims,material):
  cx,cy,cz=center;dx,dy,dz=[d/2 for d in dims];v=[(cx+a*dx,cy+b*dy,cz+c*dz) for c in (-1,1)for b in (-1,1)for a in (-1,1)]
  f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
  m=B.data.meshes.new(name);m.from_pydata(v,[],f);m.update();m.materials.append(material)
  o=B.data.objects.new(name,m);S.collection.objects.link(o);return o
 frame=mat('dark storefront architectural mullion','42535E',.72,.17)
 pane_tint=mat('interior muted warm architectural inset','B2A88E',.83,.1)
 for j,o in enumerate(named('Glazed display')):
  x,y,z=o.matrix_world.translation
  if not (-21.6<=x<=10.8):continue
  # front pane y≈20.465; bars are 5cm in front, true volume, away
  # from user routes. Only narrow source-like mullion and lower rail.
  for suffix,center,sz in [('vertical',(x,20.442,z),(.065,.058,4.32)),('lower rail',(x,20.442,z-1.35),(2.36,.058,.075))]:
   q=cube_mesh('R20 actual glass '+suffix+' '+str(j),center,sz,frame);details.append(q.name)
  pm0=one(o);bs=pm0.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.46;bs.inputs['Specular IOR Level'].default_value=.31
  # window mid-to-top source reflection, no full mirror or unphysical glow
  rr=pm0.node_tree.nodes.get('Subtle window tint height, not chrome')
  if rr:
   rr.color_ramp.elements[0].color=rgba('516B81')
   rr.color_ramp.elements[-1].color=rgba('B8CCD2')
 # Existing source-like post positions remain; enrich warm lanterns with
 # actual safe geometry on building side, not in walker or vehicle lane.
 lantern_dark=mat('near-black parking lamp frame','27313A',.72,.13)
 lantern_lit=mat('daytime warm glass parking lamp','DFC77C',.39,.26)
 for j,(x,y) in enumerate(((-20.8,19.7),(8.5,19.7))):
  for name,z,dim,ma in [('post',2.53,(.11,.11,5.06),lantern_dark),('lantern',5.25,(.35,.35,.55),lantern_lit),('top cap',5.57,(.45,.45,.14),lantern_dark),('bottom cap',4.96,(.42,.42,.11),lantern_dark)]:
   q=cube_mesh('R20 source parking lantern '+name+' '+str(j),(x,y,z),dim,ma);details.append(q.name)
after=[fixed_state(f)for f in frames];S.frame_set(1);B.context.view_layer.update()
assert before==after,'Unexpected actor/real prop anchor/camera/local face-linked lights state change'
assert G0==protected_geometry() and M0==protected_materials(),'Protected actor original native meshes/Misc/shaders changed'
assert roots_before=={r.name:matx(r.matrix_world)for r in S.objects if r.name.startswith('Occupied bay supporting car') and r.type=='EMPTY'}
assert not any(o.type=='MESH' and o in prot for o in [S.objects[n]for n in toy_changes])
B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
if not geometry_only:
 target.with_suffix('.native.json').write_bytes(P.with_suffix('.native.json').read_bytes())
audit={'schema':1,'geometry_only_full_occupancy':geometry_only,'actual_input_native_sha256':H(P),'actual_new_native_sha256':H(target),'recipe_sha256':H(recipe),'no_raster_or_stage_approval':True,'tested_actual_frame_count':len(list(frames)),'all_protected_actual_actor_meshes_materials_camera_and_true_source_prop_state_unchanged':True,'protected_local_state_digest':digest(after),'protected_actor_mesh_digest':G0,'protected_actor_material_digest':M0,'fixed_parked_root_count':len(roots_before),'source_toy_geometry_changes':toy_changes+['Toy source passive amber marker'],'actual_source_vehicles':chosen,'authored_set_details':details,'world':R['world'],'source_asset_creator_license_record_sha256':H(assets/'verified-source.json')}
report.write_text(json.dumps(audit,indent=2)+'\n')
print('R20 actual source shape/material/real licensed vehicle authoring, no render. Fixed source state all',len(list(frames)),'rows, actual source vehicles',len(chosen),'toy parts',len(toy_changes),'new set details',len(details),flush=True)
