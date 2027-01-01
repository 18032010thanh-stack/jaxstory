import bpy as b,sys,json,hashlib
from pathlib import Path
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);S.frame_set(90);b.context.view_layer.update()
roles={}
for n in ('stranger','Grandma'):
 a=O[n];roles[n]={'actual_role_metadata':{k:str(a[k])for k in a.keys()},'parts':[]}
 for o in [a,*a.children_recursive]:
  row={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'matrix':list(map(list,o.matrix_world)),'slots':[]}
  if o.type=='MESH':row.update(verts=len(o.data.vertices),polygons=len(o.data.polygons),uv_layers=[u.name for u in o.data.uv_layers])
  for sl in o.material_slots:
   if sl.material:
    m=sl.material;nodes=m.node_tree.nodes if m.node_tree else [];bs=next((z for z in nodes if z.type=='BSDF_PRINCIPLED'),None)
    row['slots'].append({'name':m.name,'nodes':[z.bl_idname for z in nodes],'base':list(bs.inputs['Base Color'].default_value)if bs else None,'base_linked':bs.inputs['Base Color'].is_linked if bs else None,'images':[z.image.name for z in nodes if hasattr(z,'image')and z.image]})
  roles[n]['parts'].append(row)
S.frame_set(148);b.context.view_layer.update();cal=[]
for o in S.objects:
 if 'calendar' not in o.name.lower() and not o.name.startswith('December'):continue
 m=[sl.material.name if sl.material else None for sl in o.material_slots]
 cal.append({'name':o.name,'type':o.type,'hide_render':o.hide_render,'shadow':getattr(o,'visible_shadow',None),'slots':m,'dimensions':list(o.dimensions),'location':list(o.location),'matrix':list(map(list,o.matrix_world)),'extrude':getattr(o.data,'extrude',None),'bevel_depth':getattr(o.data,'bevel_depth',None)})
S.frame_set(49);b.context.view_layer.update();roll=[]
for o in S.objects:
 if 'roll' not in o.name.lower() or o.type!='MESH':continue
 roll.append({'name':o.name,'slots':[sl.material.name for sl in o.material_slots if sl.material],'vertices':len(o.data.vertices),'uv_layers':[x.name for x in o.data.uv_layers],'uv_range':[[min(float(u.uv[i])for u in x.data),max(float(u.uv[i])for u in x.data)]for x in o.data.uv_layers for i in(0,1)]})
m=b.data.materials['Original warming botanical wrap pattern'];tree=m.node_tree
paper={'nodes':[{'name':z.name,'type':z.bl_idname,'inputs':[{ 'name':q.name,'default':list(q.default_value)if hasattr(q,'default_value')and not isinstance(q.default_value,(str,float,int,bool)) else (q.default_value if hasattr(q,'default_value')else None),'links':[[l.from_node.name,l.from_socket.name]for l in q.links]}for q in z.inputs if hasattr(q,'default_value')]}for z in tree.nodes]}
q={'actual_loaded_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'support_roles':roles,'calendar_objects':cal,'actual_roll_meshes':roll,'paper_material':paper};out.write_text(json.dumps(q,indent=2)+'\n')
print('Actual source support actors',[(k,len(v['parts']))for k,v in roles.items()],'calendar',len(cal),'roll meshes',len(roll),'paper nodes',len(paper['nodes']))
