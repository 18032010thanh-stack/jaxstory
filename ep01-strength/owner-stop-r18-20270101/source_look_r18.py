"""A1 R18 narrowly motivated source-match lighting, stone and real fridge magnet.
No local rendering, no protected cast/rig/wardrobe/Misc/prop mesh redesign.
Independent source and actual provider approval required before any pixels.
"""
from pathlib import Path
import json,math,hashlib,sys
import bpy
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source_look_r17 import H,srgb,protected_materials,material_binding,node_graph,object_geometry
PROFILE='owner_source_matched_20270101_A1-S01-r18'
PREVIOUS='owner_source_matched_20270101_A1-S01-r17'
MAGNET='Tiny family fridge magnet'
HINGE='Fridge lower authentic hinge'
DOOR='Fridge lower heavy steel door'
SOURCE='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2'
WITNESSES=[25,63,90,136]
def mat(o):return [[round(float(v),8)for v in r]for r in o]
def maxdiff(a,b):return max(abs(a[i][j]-b[i][j])for i in range(4)for j in range(4))
def static_geometry(scene):
 return {o.name:H([o.type,o.parent.name if o.parent else None,object_geometry(o),[(m.name,m.type) for m in o.modifiers],o.rotation_mode])for o in scene.objects if o.type!='LIGHT' and o.name!=MAGNET}
def frame_state(scene,source_poses=False):
 out={};mag={};o=scene.objects[MAGNET];d=scene.objects[DOOR];old=scene.frame_current
 names=sorted(x.name for x in scene.objects if x.type!='LIGHT'and x.name!=MAGNET)
 for f in range(1,150):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  out[f]=H([scene.camera.name,[(n,scene.objects[n].hide_render,mat(scene.objects[n].evaluated_get(dg).matrix_world),int(scene.objects[n].get('canonical_misc',-1))if 'canonical_misc'in scene.objects[n]else None)for n in names],
  [(a.name,[(b.name,mat(b.matrix))for b in a.pose.bones])for a in scene.objects if a.type=='ARMATURE'],
  [(a.name,a.data.lens,a.data.shift_x,a.data.shift_y,a.data.clip_start,a.data.clip_end)for a in scene.objects if a.type=='CAMERA']])
  ob=o.evaluated_get(dg);door=d.evaluated_get(dg);local=door.matrix_world.inverted()@ob.matrix_world
  xyz=ob.matrix_world.translation; c=scene.camera; q=world_to_camera_view(scene,c,xyz); normal=ob.matrix_world.to_3x3()@V((0,0,1));normal.normalize(); face=normal.dot((c.matrix_world.translation-xyz).normalized())
  # True scene ray at actual magnet center. The original heart font center
  # may legitimately miss a glyph hole; local rigid ownership is primary.
  origin=c.matrix_world.translation;direction=xyz-origin; dist=direction.length
  hit,_,_,_,hit_obj,_=scene.ray_cast(dg,origin,direction.normalized(),distance=dist+.12)
  mag[f-1]={'world_matrix':mat(ob.matrix_world),'door_relative':mat(local),'camera':[float(x)for x in q],'outward_facing_dot':float(face),
   'center_first_hit':hit_obj.name if hit and hit_obj else None}
 scene.frame_set(old);bpy.context.view_layer.update()
 return out,mag
def apply_magnet(scene):
 o=scene.objects[MAGNET];h=scene.objects[HINGE];d=scene.objects[DOOR];old=scene.frame_current
 assert o.type=='FONT' and o.data.body=='♥' and o.parent.name=='Actual two-door refrigerator' and d.parent==h and not o.animation_data
 scene.frame_set(1);bpy.context.view_layer.update(); orig=o.matrix_world.copy(); mhash=H(material_binding(o)); glyph=[o.data.body,o.data.size,o.data.extrude,o.data.bevel_depth,tuple(o.dimensions)]
 o.parent=h;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_world=orig
 bpy.context.view_layer.update(); assert maxdiff(orig,o.matrix_world)<2e-6 and H(material_binding(o))==mhash and glyph==[o.data.body,o.data.size,o.data.extrude,o.data.bevel_depth,tuple(o.dimensions)]
 relative=mat(d.matrix_world.inverted()@o.matrix_world)
 scene.frame_set(old);bpy.context.view_layer.update()
 return relative,mhash,glyph
def receiver(scene,tag,objects):
 c=bpy.data.collections.new('EP01 R18 source-local receiver | '+tag)
 for o in sorted(set(objects),key=lambda x:x.name):
  assert o.type in ('MESH','FONT','CURVE') and o.name not in protected_materials_map
  c.objects.link(o)
 assert len(c.objects)
 return c,sorted(o.name for o in c.objects)
def area(scene,parent,tag,pos,aim,energy,sizex,sizey,tint,objects,spread=135,opening=False):
 l=bpy.data.lights.new('EP01 R18 '+tag,'AREA');l.shape='RECTANGLE';l.size=sizex;l.size_y=sizey;l.color=tint;l.spread=math.radians(spread);l.energy=energy
 o=bpy.data.objects.new(l.name,l);scene.collection.objects.link(o);o.parent=parent;o.location=pos;o.rotation_mode='QUATERNION';o.rotation_quaternion=(V(aim)-o.location).to_track_quat('-Z','Y')
 c,receivers=receiver(scene,tag,objects);o.light_linking.receiver_collection=c
 if opening:
  for n,ratio in [(0,0.),(120,0.),(121,0.),(123,.22),(126,.8),(128,1.),(148,1.)]:l.energy=energy*ratio;l.keyframe_insert('energy',frame=n+1)
  for fc in l.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation='LINEAR'
 return {'object':o.name,'room_parent':parent.name,'pos':list(pos),'aim':list(aim),'energy':energy,'size':[sizex,sizey],'color':list(tint),'spread_degrees':spread,'linked_receivers':receivers,'only_after_actual_open':opening}
def tweak_materials(scene):
 o=scene.objects['Kitchen stone service counter'];ma=o.material_slots[0].material
 assert ma.name.startswith('EP01 R17 source surface blue gray source marble')
 N=ma.node_tree.nodes;edge=next(n for n in N if n.type=='TEX_VORONOI');noise=next(n for n in N if n.type=='TEX_NOISE');ramp=next(n for n in N if n.type=='VALTORGB')
 before=H(node_graph(ma.node_tree));edge.inputs['Scale'].default_value=3.18;noise.inputs['Scale'].default_value=2.12
 warp=next(n for n in N if n.type=='VECT_MATH'and n.operation=='SCALE');warp.inputs['Scale'].default_value=.24
 rr=ramp.color_ramp
 for item,pp,cc in zip(rr.elements,[.004,.013,.042],['B2C2CD','90A5B4','6C8799']):item.position=pp;item.color=srgb(cc)
 rr.interpolation='EASE'
 return {o.name:{'from_graph':before,'to_graph':H(node_graph(ma.node_tree)),'motive':'fine restrained organic blue stone veins, less coarse cracked grid, source actual same-time n25'}}
def apply_source_r18(scene,output_native=None,output_proof=None):
 global protected_materials_map
 assert scene.name=='EP01 Strength | V1.1 | native portrait' and scene['owner_style_profile_applied']==PREVIOUS and scene.render.engine=='CYCLES' and (scene.frame_start,scene.frame_end)==(1,149)
 assert list(scene['exact_existing_source_output_ordinal_range'])==[0,148]
 old=scene.frame_current; protected_materials_map=protected_materials(scene); static0=static_geometry(scene); frames0,mag0=frame_state(scene)
 global_grade=[scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma, list(scene.world.node_tree.nodes['Background'].inputs['Color'].default_value),scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value]
 wood=scene.objects['Family mint living room floor'];wood_graph=H(material_binding(wood));all_before={o.name:H(material_binding(o))for o in scene.objects if o.type in ('MESH','FONT','CURVE')}
 relative,mag_material,glyph=apply_magnet(scene)
 materials=tweak_materials(scene)
 # Keep source actor directional shade; only moderate the three room keys and fills.
 specs={
  'Morning kitchen key': (1550,104,(1.,.99,.972)),
  'Morning kitchen fill':(610,115,(.98,.99,1.)),
  'Upstairs mint bathroom key':(1980,110,(1.,.994,.98)),
  'Upstairs mint bathroom fill':(620,115,(.98,.992,1.)),
  'Family mint living room key':(1780,112,(1.,.98,.94)),
  'Family mint living room fill':(245,115,(.97,.99,1.))}
 adjusted={}
 for n,(power,deg,tint)in specs.items():
  a=scene.objects[n];assert a.type=='LIGHT' and a.data.type=='AREA' and a.animation_data is None
  previous=[a.data.energy,a.data.spread,list(a.data.color)]
  a.data.energy=power;a.data.spread=math.radians(deg);a.data.color=tint
  adjusted[n]={'before':previous,'after':[power,math.radians(deg),list(tint)],'source_motive':'Broad directional source daylight, reduced direct ceiling scatter, neutral peach response without touching protected cast material.'}
 fills=[]
 def room_geo(rt):return [a for a in rt.children_recursive if a.name not in protected_materials_map and a.type in ('MESH','FONT','CURVE')]
 def subset(rt,include,exclude=()):return [a for a in room_geo(rt) if any(t.lower() in a.name.lower()for t in include)and not any(t.lower() in a.name.lower()for t in exclude)]
 K=scene.objects['Morning kitchen'];B=scene.objects['Upstairs mint bathroom'];L=scene.objects['Family mint living room'];F=scene.objects['Actual two-door refrigerator']
 # Off-camera large diffuse local sources. Cycles native light linking keeps
 # background motivation from flattening the deliberately shaded weak Dad.
 for root,tag,power,sz,include in [
   (K,'kitchen window diffuse backdrop',980,(11.,8.),('far wall','side return','crown','skirting','Kitchen blue','Kitchen inset','Kitchen stone')),
   (B,'bath diffuse source backdrop',2380,(12.,8.),('far wall','side return','crown','skirting','Bathroom mirror','Basin','toilet')),
   (L,'living window diffuse backdrop',3180,(13.,8.),('far wall','side return','joining upper','crown','skirting','window','television','coffee table','sofa','credenza'))]:
  fill=area(scene,root,tag,(0.,3.2,6.6),(0.,13.,6.8),power,sz[0],sz[1],(.99,.998,1.),subset(root,include),spread=120)
  fills.append(fill)
 # A very broad soft overhead return rather than the harsh small hot ceiling pool.
 for root,tag,power,h in [(K,'kitchen broad ceiling return',1100,11.9),(B,'bath broad ceiling return',1430,11.9),(L,'living broad ceiling return',1600,13.2)]:
  fills.append(area(scene,root,tag,(0.,2.2,3.5),(0.,2.2,h),power,17.,12.,(1.,.996,.98),subset(root,('ceiling',)),spread=125))
 # Real room-object daylight soft fill, no artificial emission or direct cast flood.
 fills.append(area(scene,B,'bath neutral tile and fixture return',(-4.8,-3.6,7.1),(1.,2.,.4),760,12.7,8.1,(.99,1.,1.),subset(B,('floor','porcelain check','Basin','toilet')),spread=102))
 # Fix positional typo-safe explicit second room group.
 exterior=[a for a in F.children_recursive if a.type in ('MESH','FONT') and a.name not in (MAGNET,) and not any(k in a.name for k in ('rear liner','empty blue glass shelf','divider'))]
 fills.append(area(scene,K,'kitchen ivory fridge surface daylight',(-6.5,-3.2,6.4),(2.,.3,4.3),620,10.,7.,(1.,.996,.985),exterior,spread=110))
 fills.append(area(scene,L,'living soft rug timber ambient',(-4.,-4.,6.7),(0.,1.,.2),410,12.,8.,(1.,.98,.945),subset(L,('floor','rug cyan','coffee table','credenza')),spread=108))
 placard=scene.objects['One physical reversible family placard']
 card=[a for a in placard.children_recursive if a.type in ('MESH','FONT','CURVE')and a.name in ('Two-sided ivory sign plate','Reverse help')]
 assert len(card)==2
 fills.append(area(scene,L,'living source pale placard frontal bounce',(0.,-6.9,9.5),(-1.2,-2.4,8.8),385,6.,3.8,(.99,.997,1.),card,spread=110))
 # The source lamp is present on the opening and lights the whole bare liner,
 # with separate physically localized compartment return so opaque shelf layers
 # do not strand the lower source shelf. Receiver sets are actual real cavity.
 inside=[a for a in F.children_recursive if a.type=='MESH' and any(k in a.name for k in ('rear liner','empty blue glass shelf','real divider','continuous side','structural cap'))]
 assert len(inside)>=7
 existing=scene.objects['Source refrigerator interior practical R17'];e=existing.data
 assert e.animation_data and len(e.animation_data.action.fcurves)==1
 for fc in e.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.co.y*=.76;p.handle_left.y*=.76;p.handle_right.y*=.76
 for idx,z,power in [(1,.62,112),(2,1.93,128),(3,3.48,138)]:
  fills.append(area(scene,F,'fridge open warm compartment return '+str(idx),(-1.41,0.,z),(1.55,0.,z),power,2.65,.58,(1.,.955,.82),inside,spread=119,opening=True))
 scene.frame_set(old);bpy.context.view_layer.update()
 assert global_grade==[scene.view_settings.view_transform,scene.view_settings.look,scene.view_settings.exposure,scene.view_settings.gamma, list(scene.world.node_tree.nodes['Background'].inputs['Color'].default_value),scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value]
 assert protected_materials(scene)==protected_materials_map and H(material_binding(wood))==wood_graph
 assert static_geometry(scene)==static0
 all_after={o.name:H(material_binding(o))for o in scene.objects if o.type in ('MESH','FONT','CURVE')}
 assert all_before.keys()==all_after.keys()
 assert {n for n in all_before if all_before[n]!=all_after[n]}==set(materials)
 frames1,mag1=frame_state(scene)
 assert frames0==frames1
 assert all(maxdiff(mag0[n]['world_matrix'],mag1[n]['world_matrix'])<3e-6 for n in range(122)), 'closed magnet world pose changed'
 assert all(maxdiff(relative,x['door_relative'])<4e-6 for x in mag1.values()), 'door-relative magnet attachment drift'
 assert H(material_binding(scene.objects[MAGNET]))==mag_material
 assert all(mag1[n]['outward_facing_dot']<0 for n in range(128,149)), 'open door magnet incorrectly faces source camera'
 proof={'schema':1,'profile':PROFILE,'previous':PREVIOUS,'source_sha256':SOURCE,'requested_ordinals':WITNESSES,'all_renderables_nonmagnet_static_same':len(static0),'all_149_nonmagnet_frames_exact_sha256':H(frames1),'protected_cast_brush_material_count':len(protected_materials_map),'protected_cast_brush_material_hash':H(protected_materials_map),'original_wood_material_exact':wood_graph,'global_view_world_unchanged':global_grade,'material_changes_only':materials,'light_adjustments_only':adjusted,'new_source_local_light_fills':fills,
 'magnet_source_continuity_only':{'font_geometry_and_material_preserved':glyph+[mag_material],'actual_root_old':'Actual two-door refrigerator','new_hinge':HINGE,'original_closed_first_122_ordinals_exact_max_error':max(maxdiff(mag0[n]['world_matrix'],mag1[n]['world_matrix'])for n in range(122)),'all149_world_animated_door_relative_max_error':max(maxdiff(relative,x['door_relative'])for x in mag1.values()),'new_open_camera_outward_facing_dot_range':[min(mag1[n]['outward_facing_dot']for n in range(128,149)),max(mag1[n]['outward_facing_dot']for n in range(128,149))],'source_private_observed_closed118-122_open123-124_disappears125-148':True,'before':mag0,'after':mag1},
 'status':'nonrender authored source-local room soft light plus verified magnet ownership; actual independent new GitHub witness approval required; no stage lock'}
 scene['owner_style_profile_applied']=PROFILE;scene['owner_source_look_r18_proof_sha256']=H(proof)
 if output_native:
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(output_native),copy=True,compress=True);proof['private_new_actual_native_sha256']=hashlib.sha256(Path(output_native).read_bytes()).hexdigest()
 if output_proof:Path(output_proof).write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
 return proof
if __name__=='__main__':
 out,p=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()and not p.exists()
 a=apply_source_r18(bpy.context.scene,out,p);print('R18 nonrender native source correction verified.',len(a['new_source_local_light_fills']),a['protected_cast_brush_material_count'],'No pixels.')

