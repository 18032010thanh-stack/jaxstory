"""Check real top room closure and actual episode-only skin response; never render."""
from hashlib import sha256
from pathlib import Path
import bpy as b,json,sys,itertools
from mathutils import Vector as V
S=b.context.scene;O=S.objects
scopes={'01C':'Upstairs mint bathroom','01D':'Family mint living room'}
def hit(c,d,dis=60.):
 p=c.matrix_world.translation
 u=d.normalized()
 for _ in range(80):
  yes,pt,_,_,ob,_=S.ray_cast(dp,p,u,distance=dis)
  if not yes:return None
  if not ob.hide_render:return ob.name
  nex=pt+u*.0006;dis-=(p-nex).length
  if dis<.0002:return None
  p=nex
 return None
# Existing lights must stay inside their actual current physical cavity.
rooms={}
for key,n in scopes.items():
 ceil=O[n+' actual enclosing ceiling']
 z=min((ceil.matrix_world@V(v)).z for v in ceil.bound_box)
 q=[o for o in S.objects if o.type=='LIGHT' and o.name.startswith(n)]
 assert len(q)==2 and all(o.matrix_world.translation.z<z for o in q)
 rooms[key]={'roof_object':ceil.name,'true_volume':list(ceil.dimensions),'lower_roof_world_z':z,
             'actor_cavity_lamps_inside':[{'name':o.name,'point':list(o.matrix_world.translation),'energy':o.data.energy,'size':o.data.size} for o in q]}
rows=[]
for f in range(S.frame_start,S.frame_end+1):
 S.frame_set(f);dp=b.context.evaluated_depsgraph_get();c=S.camera
 n=c.name.split()[0]
 if n not in scopes:continue
 cr=c.data.view_frame(scene=S)
 x_lo=min(v.x for v in cr);x_hi=max(v.x for v in cr);y_lo=min(v.y for v in cr);y_hi=max(v.y for v in cr)
 sample=[]
 for u,v in itertools.product((.08,.27,.50,.73,.92),(.80,.89,.96,.985)):
  p=c.matrix_world@V((x_lo+(x_hi-x_lo)*u,y_lo+(y_hi-y_lo)*v,cr[0].z))
  sample.append({'xy':[u,v],'first_hit':hit(c,p-c.matrix_world.translation)})
 seen=[v['first_hit'] for v in sample]
 high=None; roofclear=None
 if n=='01D':
  prop=O['One physical reversible family placard']
  # All actual rotated prop vertices lie inside this conservative bound.
  visible=[z for z in prop.children_recursive if z.type in ('MESH','FONT') and not z.hide_render]
  if visible:
   high=max((z.matrix_world@V(t)).z for z in visible for t in z.bound_box)
   roofclear=rooms[n]['lower_roof_world_z']-high
 rows.append({'out':f-1,'camera':c.name,'results':sample,'actual_roof_hits':seen.count(rooms[n]['roof_object']),'open_none_count':seen.count(None),
              'actual_rotated_sign_world_max_z':high,'roof_clearance_to_actual_sign_top':roofclear})
for k in scopes:
 x=[r for r in rows if r['camera'].startswith(k)]
 assert x
 print(k,'actual native upper rays',len(x)*20,'old void rays now residual',sum(r['open_none_count'] for r in x),'roof direct minimum',min(r['actual_roof_hits'] for r in x))
for q in (63,90,107):
 r=next(z for z in rows if z['out']==q)
 print(q,'roof hits',r['actual_roof_hits'],'actual upper result',[(i['xy'],i['first_hit']) for i in r['results'] if i['first_hit'] is None])
D=O['DAD | R6'];skin={}
for name in ['R6 | Head','Right Arm | sculpt','Right Hand | sculpt']:
 o=O[name];tr=o.active_material.node_tree
 out=next(x for x in tr.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output)
 p=out.inputs['Surface'].links[0].from_node;raw=p.inputs['Base Color'].links[0].from_node
 assert raw.name=='FAM01 original warm skin response' and raw.inputs['Hue'].default_value==.5
 skin[name]={'surface':p.type,'grade':raw.type,'value':raw.inputs['Value'].default_value,'saturation':raw.inputs['Saturation'].default_value,
             'pigment_only_mask_native_image':raw.inputs['Fac'].links[0].from_node.type if raw.inputs['Fac'].is_linked else None,
             'original_inputs':raw.inputs['Color'].links[0].from_node.name if raw.inputs['Color'].is_linked else list(raw.inputs['Color'].default_value)}
 assert (skin[name]['pigment_only_mask_native_image']=='MAP_RANGE')==(name=='R6 | Head')
dst=Path(sys.argv[sys.argv.index('--')+1])
dst.write_text(json.dumps({'method':'actual reopened exact enclosure geometry & named native skin route, NOT a render, A5 or Root approval',
 'native_sha256':sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'scoped_upper_room_rays':rows,'enclosures':rooms,'same_actor_skin_render_response':skin},indent=2)+'\n')
assert not any(r['open_none_count'] for r in rows),[(v['out'],v['open_none_count']) for v in rows if v['open_none_count']]
assert all(r['actual_roof_hits']>=2 for r in rows),[(v['out'],v['actual_roof_hits']) for v in rows if v['actual_roof_hits']<2]
checked=[r for r in rows if r['roof_clearance_to_actual_sign_top'] is not None]
assert [r['out'] for r in checked]==list(range(84,118)) and min(r['roof_clearance_to_actual_sign_top'] for r in checked)>=.18
print('Minimum true ceiling clearance over same physical sign',min(r['roof_clearance_to_actual_sign_top'] for r in checked))
