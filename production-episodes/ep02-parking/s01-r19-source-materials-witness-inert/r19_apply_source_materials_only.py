"""Exact R18 authored scene, source-specific R19 material/light correction only. Never renders."""
import bpy as B,sys,json,hashlib,math
from pathlib import Path
S=B.context.scene;P=Path(B.data.filepath).resolve()
recipe_path,author,target,report=map(lambda q:Path(q).resolve(),sys.argv[sys.argv.index('--')+1:])
H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
R=json.loads(recipe_path.read_text());A=json.loads(author.read_text())
assert P.name=='Parking_R18_E115_Face_Clear_Witness.blend' and H(P)==A['actual_current_R18_native_sha256']
assert R['actual_R18_accepted_camera_driver_geometry_invariant']==A['protected_actual_all147_geometry_other_active_cameras_and_lights_exact_evaluations_sha256']
assert R['allowed_new_witness_ordinals']==[16,37,105,115] and R['owner_style_revision_commit']=='cf5ac1c485ed5d98295b61f7bd7e11994fe6680d'
assert target.name=='Parking_R19_Source_Materials_Witness.blend' and target.parent==P.parent and not target.exists() and not report.exists()
assert (S.frame_start,S.frame_end,S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.fps,S.render.fps_base)==(1,147,432,768,100,30,1.)
assert S.render.engine=='CYCLES' and S.cycles.samples==5 and S.cycles.use_denoising
assert S.view_settings.view_transform=='Standard' and abs(S.view_settings.exposure+.17)<1e-5
roots=[S.objects[o]for o in ('Redhead','DAD | R6','BabySister','KarenDriver')]
protected={q for o in roots for q in [o,*o.children_recursive]}
pm={sl.material for o in protected if o.type=='MESH' for sl in o.material_slots if sl.material}
L=S.objects['R17 face-linked driver insert bounce'];assert tuple(L.light_linking.receiver_collection.objects)==(S.objects['BabySister | Head'],)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def matx(m):return [round(float(v),8)for row in m for v in row]
def state(f):
 S.frame_set(f);B.context.view_layer.update();d=B.context.evaluated_depsgraph_get()
 ids={}
 for o in sorted(S.objects,key=lambda k:k.name):
  if o.type=='LIGHT':continue
  q=o.evaluated_get(d);extra=[matx(z.matrix)for z in q.pose.bones]if o.type=='ARMATURE' else []
  ids[o.name]=[o.type,matx(q.matrix_world),bool(q.hide_render),o.data.name if o.type=='MESH'else None,extra,
     [z.material.name if z.material else None for z in o.material_slots]if o in protected and o.type=='MESH' else None]
 C=S.camera
 face=[matx(L.matrix_world),round(L.data.energy,8),round(L.data.angle,8),list(L.data.color)]
 return digest([ids,C.name,matx(C.matrix_world),C.data.lens,face])
def meshes():
 d={}
 for o in S.objects:
  if o.type!='MESH' or o.data.name in d:continue
  m=o.data;d[m.name]=digest([[list(v.co)for v in m.vertices],[list(p.vertices)for p in m.polygons],[list(e.vertices)for e in m.edges]])
 return digest(d)
def protected_mats():
 S.frame_set(1);B.context.view_layer.update()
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
before=[state(f)for f in range(1,148)];geo_before=meshes();protected_before=protected_mats()
assert [m.frame for m in sorted(S.timeline_markers,key=lambda m:m.frame)if m.camera and 1<=m.frame<=147]==[1,26,52,71,109,125]
def rgb(s):
 assert len(s)==6
 x=[int(s[k:k+2],16)/255 for k in (0,2,4)]
 return tuple(a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4 for a in x)
def rgba(s):return (*rgb(s),1.)
def unlink_input(tree,s):
 for l in list(s.links):tree.links.remove(l)
def new(tree,typ,name):
 n=tree.nodes.new(typ);n.name=name;n.label=name;return n
def ramp(tree,node,output,stops,name,interp='LINEAR'):
 r=new(tree,'ShaderNodeValToRGB',name);c=r.color_ramp;c.interpolation=interp
 c.elements[0].position=stops[0][0];c.elements[0].color=stops[0][1]
 c.elements[1].position=stops[-1][0];c.elements[1].color=stops[-1][1]
 for at,col in stops[1:-1]:c.elements.new(at).color=col
 tree.links.new(output,r.inputs['Fac']);return r
def mul(tree,out,value,name):
 q=new(tree,'ShaderNodeMath',name);q.operation='MULTIPLY';tree.links.new(out,q.inputs[0]);q.inputs[1].default_value=value;return q.outputs[0]
def matches(n,duplicates=False):
 got=sorted([o for o in S.objects if o.name==n or (duplicates and o.name.startswith(n+'.'))],key=lambda q:q.name)
 assert got, n
 return got
changed=[]
def clone(o,expected,tone,rough,spec):
 assert o.type=='MESH' and o not in protected and len(o.material_slots)==1,o.name
 slot=o.material_slots[0];old=slot.material
 assert old and old not in pm and old.name.startswith(expected),(o.name,old.name if old else None,expected)
 m=old.copy();m.name='R19 source material '+o.name;slot.link='OBJECT';slot.material=m;nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF');assert bs and not bs.inputs['Metallic'].is_linked
 if tone is not None:
  unlink_input(nt,bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=rgba(tone);m.diffuse_color=rgba(tone)
 for key,val in [('Roughness',rough),('Metallic',0.),('Specular IOR Level',spec)]:
  assert key in bs.inputs
  unlink_input(nt,bs.inputs[key]);bs.inputs[key].default_value=val
 m.roughness=rough;m.metallic=0
 changed.append({'object':o.name,'old':old.name,'new':m.name,'tone':tone,'roughness':rough,'specular':spec})
 return m,nt,bs
def texture_surface(cfg):
 o=matches(cfg['object'])[0];m,t,p=clone(o,cfg['expected'],cfg['tone_mid'],cfg['roughness'],cfg['specular'])
 geom=new(t,'ShaderNodeNewGeometry','Real source material coordinate position')
 def noise(scale,name,detail=2.0):
  n=new(t,'ShaderNodeTexNoise',name);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.62;t.links.new(geom.outputs['Position'],n.inputs['Vector']);return n.outputs['Fac']
 a=noise(cfg['coarse_noise_scale'],'Muted coherent pavement mottling')
 b=noise(cfg['fine_noise_scale'],'Fine original granular diffuse pavement')
 c=new(t,'ShaderNodeMath','Source scale restrained diffuse blend');c.operation='ADD';t.links.new(mul(t,a,.27,'Low-frequency surface contribution'),c.inputs[0]);t.links.new(mul(t,b,.73,'Fine semantic grain contribution'),c.inputs[1])
 color=ramp(t,c,c.outputs[0],[(.20,rgba(cfg['tone_low'])),(.52,rgba(cfg['tone_mid'])),(.81,rgba(cfg['tone_high']))],'Source measured matte pavement range')
 t.links.new(color.outputs['Color'],p.inputs['Base Color'])
 bump=new(t,'ShaderNodeBump','Subtle actual pavement surface, not displaced geometry')
 bump.inputs['Strength'].default_value=cfg['bump_strength'];bump.inputs['Distance'].default_value=cfg['bump_distance'];t.links.new(noise(cfg['bump_scale'],'Fine non-photoreal mineral surface',1.5),bump.inputs['Height'])
 assert not p.inputs['Normal'].is_linked
 t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 changed[-1]['surface']='Actual world-position diffuse mottling + subtle shader micro-bump, no geometry change'
M=R['materials']
texture_surface(M['asphalt']);texture_surface(M['walk'])
c=M['curb'];clone(matches(c['object'])[0],c['expected'],c['tone'],c['roughness'],c['specular'])
for c in M['authored_set']:
 clone(matches(c['object'])[0],c['expected'],c['tone'],c['roughness'],c['specular'])
w=M['windows']
for o in matches(w['prefix'],True):
 m,nt,p=clone(o,w['expected_prefix'],w['dark'],w['roughness'],w['specular'])
 uv=new(nt,'ShaderNodeTexCoord','Actual authored window plane coordinates');sep=new(nt,'ShaderNodeSeparateXYZ','Vertical tinted glass depth');nt.links.new(uv.outputs['Generated'],sep.inputs[0])
 r=ramp(nt,sep,sep.outputs['Z'],[(.02,rgba(w['dark'])),(.98,rgba(w['upper']))],'Subtle window tint height, not chrome')
 g=new(nt,'ShaderNodeLayerWeight','Subtle grazing source glazing response')
 m1=new(nt,'ShaderNodeMixRGB','Very restrained glancing reflection tint');m1.blend_type='MIX';nt.links.new(mul(nt,g.outputs['Facing'],.13,'Glass edge tint limited'),m1.inputs[0]);nt.links.new(r.outputs['Color'],m1.inputs[1]);m1.inputs[2].default_value=rgba(w['grazing'])
 nt.links.new(m1.outputs[0],p.inputs['Base Color'])
 changed[-1]['surface']='Subtle pane depth; no giant mirror or transparent empty interior'
for c in M['toy']:
 for o in matches(c['object'],c.get('duplicates',False)):
  clone(o,c['expected_prefix'],c['tone'],c['roughness'],c['specular'])
cap=M['caps']
for o in matches(cap['object'],True):
 m,nt,p=clone(o,cap['expected_prefix'],cap['dark'],cap['roughness'],cap['specular'])
 uv=new(nt,'ShaderNodeTexCoord','Existing wheel cap normalized native coordinates');s0=new(nt,'ShaderNodeSeparateXYZ','Actual axle side coordinates Y Z')
 nt.links.new(uv.outputs['Generated'],s0.inputs[0]);c=new(nt,'ShaderNodeCombineXYZ','Axle face center aperture')
 nt.links.new(s0.outputs['Y'],c.inputs['X']);nt.links.new(s0.outputs['Z'],c.inputs['Y'])
 dist=new(nt,'ShaderNodeVectorMath','Tiny authentic source-red axle center only');dist.operation='DISTANCE';nt.links.new(c.outputs['Vector'],dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,0.)
 q=ramp(nt,dist,dist.outputs['Value'],[(0.,rgba(cap['tiny_center_red'])),(cap['radius_fade'][0],rgba(cap['tiny_center_red'])),(cap['radius_fade'][1],rgba(cap['dark'])),(1.,rgba(cap['dark']))],'Small red pin on otherwise matte black cap','EASE')
 nt.links.new(q.outputs['Color'],p.inputs['Base Color']);changed[-1]['surface']='Existing axle cap red center color mask; no hub geometry'
# Source-specific shared directional sky and actual lights. No surface emission or
# character/emission substitution. The same cloud/gradient field contributes to actual
# diffuse ambient as well as present sky (restricted subtle neutralized sky contribution).
G=R['world'];WN=S.world.node_tree;amb=WN.nodes['Background'];sky=WN.nodes['Clear authored sky seen by camera']
assert amb.bl_idname==sky.bl_idname=='ShaderNodeBackground'
c0=new(WN,'ShaderNodeTexCoord','Actual directional source sky coordinates');z0=new(WN,'ShaderNodeSeparateXYZ','True sky direction vertical')
WN.links.new(c0.outputs['Normal'],z0.inputs['Vector'])
map0=new(WN,'ShaderNodeMapRange','Outdoor source horizon to upper sky');map0.clamp=True
map0.inputs['From Min'].default_value=G['directional_gradient_range'][0];map0.inputs['From Max'].default_value=G['directional_gradient_range'][1]
WN.links.new(z0.outputs['Z'],map0.inputs['Value'])
amplitude=G['camera_sky_intensity']*2**S.view_settings.exposure
skycol=lambda h:(*(x/amplitude for x in rgb(h)),1.)
r0=ramp(WN,map0,map0.outputs['Result'],[(0.,skycol(G['sky_horizon_srgb'])),(1.,skycol(G['sky_zenith_srgb']))],'Source blue sky natural directional gradient')
n0=new(WN,'ShaderNodeTexNoise','Soft original non-photographic sky cloud field');n0.inputs['Scale'].default_value=G['cloud_noise_scale'];n0.inputs['Detail'].default_value=2;n0.inputs['Roughness'].default_value=.48
WN.links.new(c0.outputs['Normal'],n0.inputs['Vector'])
cloud=ramp(WN,n0,n0.outputs['Fac'],[(a,(b,b,b,1.))for a,b in zip(G['cloud_threshold'],G['cloud_mix'])],'Source soft low-contrast sky haze','EASE')
blend=new(WN,'ShaderNodeMixRGB','Shared outdoor source sky and cloud color');blend.blend_type='MIX';WN.links.new(cloud.outputs['Color'],blend.inputs[0]);WN.links.new(r0.outputs['Color'],blend.inputs[1]);blend.inputs[2].default_value=skycol(G['soft_cloud_srgb'])
unlink_input(WN,sky.inputs['Color']);WN.links.new(blend.outputs[0],sky.inputs['Color']);sky.inputs['Strength'].default_value=G['camera_sky_intensity']
a0=new(WN,'ShaderNodeMixRGB','Shared sky contribution with neutral diffuse environment');a0.blend_type='MIX';a0.inputs[0].default_value=G['ambient_source_field_mix'];a0.inputs[1].default_value=(*G['ambient_neutral_linear'],1.)
WN.links.new(blend.outputs[0],a0.inputs[2]);unlink_input(WN,amb.inputs['Color']);WN.links.new(a0.outputs[0],amb.inputs['Color']);amb.inputs['Strength'].default_value=G['ambient_strength']
for n,k in [('Late morning road-side key','key'),('Broad pale outdoor bounce','bounce')]:
 l=S.objects[n].data;cfg=G[k];assert l.type=='SUN'
 l.energy=cfg['energy'];l.color=cfg['rgb'];l.angle=math.radians(cfg['angle_degrees'])
assert S.view_settings.view_transform==G['unchanged_view'] and abs(S.view_settings.exposure-G['unchanged_exposure'])<1e-5
after=[state(f)for f in range(1,148)];assert before==after,'unexpected geometry, facing, source clock, camera or genuine local driver shade change'
assert meshes()==geo_before and protected_mats()==protected_before,'protected actor source geometry, materials, MISC, texture or topology changed'
S.frame_set(1);B.context.view_layer.update();B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
target.with_suffix('.native.json').write_bytes(P.with_suffix('.native.json').read_bytes())
D={'schema':1,'source_style_revision_commit':R['owner_style_revision_commit'],'actual_input_R18_native_sha256':H(P),'actual_new_R19_native_sha256':H(target),'recipe_sha256':H(recipe_path),'whole147_actor_prop_camera_and_local_driver_light_state_exact':True,
'actual_native_state_semantic_hash':digest(after),'all_mesh_topologies_exact':geo_before,'protected_actor_shader_material_slots_exact':protected_before,'changed_authored_surface_materials':changed,'source_specific_real_outdoor_world':G,'only_actual_material_world_and_two_source_sun_values_changed':True,'no_visual_or_stage_approval':True}
report.write_text(json.dumps(D,indent=2,ensure_ascii=False)+'\n')
print('Exact R19 source-specific material and shared directional sky correction, all147 actor/prop/camera/geo/local driver shade invariant. No raster.')
