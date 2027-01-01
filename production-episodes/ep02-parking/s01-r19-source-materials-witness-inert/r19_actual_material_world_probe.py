"""Read-only loaded native source-style shader/light graph proof; not pixel QA."""
from pathlib import Path
import bpy as B,sys,json,hashlib,math
S=B.context.scene;P=Path(B.data.filepath).resolve();out=Path(sys.argv[sys.argv.index('--')+1])
assert P.name=='Parking_R19_Stock1080_Witness.blend' and S.render.resolution_x==1080 and S.render.resolution_y==1920
assert S.view_settings.view_transform=='Standard' and abs(S.view_settings.exposure+.17)<1e-5
def val(x):
 if isinstance(x,(str,bool,int)):return x
 if isinstance(x,float):return round(x,8)
 try:return [val(q)for q in x]
 except TypeError:return str(type(x).__name__)
def graph(t):
 rows=[]
 for n in sorted(t.nodes,key=lambda x:x.name):
  props={k:val(getattr(n,k))for k in ('operation','blend_type','clamp','interpolation','noise_dimensions','noise_type','normalize') if hasattr(n,k)}
  for k in ('color_ramp',):
   if hasattr(n,k):props[k]=[getattr(n,k).interpolation,[[round(float(e.position),8),val(e.color)]for e in getattr(n,k).elements]]
  nodes=[(i.identifier,val(i.default_value))for i in n.inputs if not i.is_linked and hasattr(i,'default_value')]
  rows.append([n.name,n.bl_idname,props,nodes])
 links=sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier]for l in t.links)
 return [rows,links]
def source(s):return s.links[0].from_node.name if len(s.links)==1 else None
t=S.world.node_tree;sky=t.nodes['Clear authored sky seen by camera'];ambient=t.nodes['Background']
sh=t.nodes['Shared outdoor source sky and cloud color'];m=t.nodes['Shared sky contribution with neutral diffuse environment']
assert source(sky.inputs['Color'])==sh.name and source(ambient.inputs['Color'])==m.name and source(m.inputs[2])==sh.name
assert source(t.nodes['True sky direction vertical'].inputs['Vector'])=='Actual directional source sky coordinates'
assert source(t.nodes['Soft original non-photographic sky cloud field'].inputs['Vector'])=='Actual directional source sky coordinates'
assert abs(ambient.inputs['Strength'].default_value-.88)<1e-6 and abs(sky.inputs['Strength'].default_value-1.18)<1e-6
roles={}
for name in ['Parking asphalt','Store walk','Glazed display','Toy actual rubber wheel','Toy baby pink hub','Toy cream axle cap','Warm ivory molded toy canopy','Toy blush front beam','Toy side molded shoulder']:
 o=S.objects[name];ma=o.material_slots[0].material;assert ma.name.startswith('R19 source material ')
 nt=ma.node_tree;p=nt.nodes['Principled BSDF'];rough=p.inputs['Roughness'].default_value;spec=p.inputs['Specular IOR Level'].default_value
 assert p.inputs['Metallic'].default_value==0
 roles[name]={'material':ma.name,'roughness':rough,'specular_ior':spec,'graph':graph(nt)}
 if name in ('Parking asphalt','Store walk'):
  assert p.inputs['Normal'].is_linked and p.inputs['Base Color'].is_linked and 'Source measured matte pavement range' in nt.nodes
 elif name=='Toy cream axle cap':assert 'Tiny authentic source-red axle center only'in nt.nodes and p.inputs['Base Color'].is_linked
 elif name=='Glazed display':assert p.inputs['Base Color'].is_linked
 elif name=='Toy actual rubber wheel':assert max(p.inputs['Base Color'].default_value[:3])<.01 and rough>.8
lights={o.name:{'energy':o.data.energy,'angle_degrees':math.degrees(o.data.angle),'color':list(o.data.color),'rotation':list(o.matrix_world.to_quaternion())}for o in (S.objects['Late morning road-side key'],S.objects['Broad pale outdoor bounce'])}
L=S.objects['R17 face-linked driver insert bounce'];assert tuple(L.light_linking.receiver_collection.objects)==(S.objects['BabySister | Head'],)
local=[]
for f in (1,108,109,116,124,125,147):
 S.frame_set(f);B.context.view_layer.update();local.append({'frame':f,'energy':L.data.energy,'light_angle':L.data.angle,'rotation':list(L.matrix_world.to_quaternion())})
for q in local:assert abs(q['energy']-(1.6 if 109<=q['frame']<=124 else 0))<1e-6
D={'schema':1,'actual_native_sha256':hashlib.file_digest(P.open('rb'),'sha256').hexdigest(),'real_shared_directional_sky_field':True,'world':graph(t),'actual_source_specific_material_graphs':roles,'actual_actual_light_values':lights,'actual_existing_genuine_E_face_sun':local,'view':['Standard',S.view_settings.exposure],'no_render_or_visual_approval':True}
out.write_text(json.dumps(D,indent=2,sort_keys=True)+'\n')
