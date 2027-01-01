"""Rebuild documented R16 camera delta over durable exact R15, then apply owner bright-cartoon grade.
This Blender authoring/measurement entry point never calls any render routine.
Former local R16 native was lost; output is a deterministic new candidate, not a recovered hash.
"""
from pathlib import Path
import bpy as b
import sys,json,math,hashlib,os
from mathutils import Vector as V

S=b.context.scene
src=Path(b.data.filepath).resolve()
recipe_file, r15_motion, dst, report=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
R=json.loads(recipe_file.read_text())
m=json.loads(r15_motion.read_text())
assert R['source_sha256']==m['exact_reference_clock_sha256']=='4dfc9cb5da47a6c7f92a0f93cca27656bcc2e17a1633163c1e08c6e2124db555'
assert sha(r15_motion)=='bc6266ace154ebabb2e2fb219b42f906c5b5ae02a00471ff03a30ea6fb42738d'
assert S.frame_start==1 and S.frame_end==147 and S.render.fps==30 and S.render.fps_base==1 and (S.render.resolution_x,S.render.resolution_y)==(1080,1920)
assert S.render.engine=='CYCLES' and S.cycles.samples==5 and S.cycles.use_denoising
assert dst.parent==src.parent and not dst.exists() and not report.exists()
if os.environ.get('GITHUB_ACTIONS')=='true':
    assert dst.parent.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
K={a.camera.name[2]:(a.frame,a.camera) for a in S.timeline_markers if a.camera and a.camera.name.startswith('01') and 1<=a.frame<=147}
assert set(K)==set('ABCDEF')
assert [K[k][0]-1 for k in 'ABCDEF']==[0,25,51,70,108,124]
assert [K[k][1].name for k in 'ABCDEF']==[a[1] for a in m['six_source_action_blocks']]
span={k:(K[k][0],K['ABCDEF'[i+1]][0]-1 if i<5 else 147) for i,k in enumerate('ABCDEF')}
T=S.objects['TOY | bubble coupe root'];H=S.objects['BabySister | Head']
roots=[S.objects[x] for x in ('Redhead','DAD | R6','BabySister','KarenDriver')]
assert roots[0]['canonical_actor_id']=='Redhead' and roots[1]['canonical_actor_id']=='DadTank' and roots[2]['source_role']=='baby_sister'
protected={q for o in roots for q in [o,*o.children_recursive]}
tracked=sorted(protected|{T,*T.children_recursive},key=lambda x:x.name)
protect_mats={sl.material for o in protected if o.type=='MESH' for sl in o.material_slots if sl.material}
FPTS=[(-.13,-.50,.09),(.13,-.50,.09),(0,-.50,-.14),(-.13,-.50,-.12),(.13,-.50,-.12),(0,-.51,0),(0,-.50,.20),(0,-.50,-.04)]
def num(x):
    return tuple(float(v) for row in x for v in row)
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode()).hexdigest()
def go(f):
    S.frame_set(f); b.context.view_layer.update()
    return b.context.evaluated_depsgraph_get()
def fixed(f):
    deps=go(f)
    actors={o.name: {'world':num(o.evaluated_get(deps).matrix_world),
                    'geometry':o.data.name if o.type=='MESH' else o.type,
                    'mat':tuple(slot.material.name if slot.material else None for slot in o.material_slots) if o in protected and o.type=='MESH' else (),
                    'visibility':bool(o.evaluated_get(deps).hide_render)} for o in tracked}
    dad={z.name:num(z.matrix) for z in roots[1].pose.bones}
    camera=S.camera
    locked_cam=(num(camera.matrix_world),camera.data.lens) if camera.name[2] in 'AD' else None
    return digest([actors,dad,camera.name,locked_cam])
def recent_material_nodes():
    go(1)
    hold={}
    for mm in sorted(protect_mats,key=lambda m:m.name):
      nt=mm.node_tree
      if not nt:hold[mm.name]=list(mm.diffuse_color);continue
      nodes=[]
      for nd in sorted(nt.nodes,key=lambda n:n.name):
        xs=[]
        for sock in nd.inputs:
          if not hasattr(sock,'default_value') or sock.is_linked:continue
          x=sock.default_value
          if isinstance(x,(str,bool,float,int)):xs.append((sock.identifier,x))
          else:
            try:xs.append((sock.identifier,tuple(float(y) for y in x)))
            except (TypeError,ValueError): xs.append((sock.identifier,type(x).__name__))
        nodes.append((nd.name,nd.type,xs,nd.image.name if getattr(nd,'image',None) else None))
      hold[mm.name]=[list(mm.diffuse_color),nodes,sorted((q.from_node.name,q.from_socket.identifier,q.to_node.name,q.to_socket.identifier) for q in nt.links)]
    return digest(hold)

# Every true source beat and existing protected native state is frozen; the old
# clock/official provider batch proof itself is verified separately before init.
basis_r15=[fixed(f) for f in range(1,148)]
protected_mat_before=recent_material_nodes()
assert [K[k][1].data.lens for k in 'ABCEF']==[15.,20.,22.,26.,19.5]
assert abs(K['D'][1].data.lens-18.8)<1e-5
for key,cfg in R['r16_camera_replay'].items():
    a,z=span[key]; C=K[key][1]
    dx,dy,h,aimz,lens=cfg['view']; dolly=cfg['dolly_delta']
    assert C.data.sensor_fit=='VERTICAL' and C.data.sensor_height==32.0 and C.rotation_mode=='QUATERNION'
    C.data.lens=lens
    paths={'location','rotation_quaternion'}
    for fc in C.animation_data.action.fcurves:
      if fc.data_path not in paths:continue
      for i in reversed(range(len(fc.keyframe_points))):
        if a<=fc.keyframe_points[i].co.x<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
      fc.update()
    for f in range(a,z+1):
      go(f); p=T.matrix_world.translation.copy(); v=(f-a)/(z-a)-.5
      C.location=p+V((dx+v*dolly[0],dy+v*dolly[1],h+v*dolly[2]))
      C.rotation_quaternion=(p+V((-.05,0,aimz))-C.location).to_track_quat('-Z','Y')
      C.keyframe_insert('location',frame=f); C.keyframe_insert('rotation_quaternion',frame=f)
    for fc in C.animation_data.action.fcurves:
      if fc.data_path in paths:
        for kp in fc.keyframe_points:
          if a<=kp.co.x<=z:kp.interpolation='LINEAR'

# Sun on the real face only, aim through the actual camera-visible open side.
old=S.objects['Restrained pavement face bounce']
receiver=old.light_linking.receiver_collection
assert tuple(receiver.objects)==(H,) and old.data.type=='SUN'
F=b.data.lights.new('R17 soft source daylight only on seated baby face','SUN')
F.angle=math.radians(23);F.color=(1,.95,.89)
L=b.data.objects.new('R17 face-linked driver insert bounce',F);S.collection.objects.link(L)
L.rotation_mode='QUATERNION';L.light_linking.receiver_collection=receiver
a,z=span['E']; assert (a,z)==(109,124)
issued={}
def first_face_hits(f,require_all=True):
    d=go(f);cam=S.camera; o=cam.matrix_world.translation; samples=[]
    for pt in FPTS:
      p=H.matrix_world@V(pt); q=p-o
      ok,c,n,_,hit,_=S.ray_cast(d,o,q.normalized(),distance=q.length+.02)
      if ok and hit.name==H.name:samples.append((c,n))
    if require_all:assert len(samples)>=6,(f,len(samples))
    return d,cam,samples
for f,energy in [(1,0.),(a-1,0.),(a,R['grade']['driver_fill']),(z,R['grade']['driver_fill']),(z+1,0.),(147,0.)]:
    F.energy=energy;F.keyframe_insert('energy',frame=f)
for fc in F.animation_data.action.fcurves:
    for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
for f in range(a,z+1):
    d,cam,p=first_face_hits(f)
    at=H.matrix_world@V((0,-.50,-.06)); ray=cam.matrix_world.translation-at;ray.z+=.38
    N=sum((n for x,n in p),V()).normalized(); I=ray.normalized().lerp(N,.024).normalized()
    actual=[]
    for point,n in p:
      blocked,_,_,_,who,_=S.ray_cast(d,point+n*.002,I,distance=150.)
      actual.append({'grade_direct_cosine':n.dot(I),'blocker':who.name if blocked else None})
    assert sum(x['blocker'] is None and x['grade_direct_cosine']>.58 for x in actual)>=5,(f,actual)
    issued[f]=actual
    L.location=at+I*3.15;L.rotation_quaternion=(-I).to_track_quat('-Z','Y')
    L.keyframe_insert('location',frame=f);L.keyframe_insert('rotation_quaternion',frame=f)
for fc in L.animation_data.action.fcurves:
    for p in fc.keyframe_points:p.interpolation='LINEAR'

# Only author-owned set/toy surfaces get the flat clear color changes below, in
# object-level slots, never the protected donor meshes, materials/UV/Misc/outfits.
def rgb_linear(h):
    assert len(h)==6
    a=[int(h[k:k+2],16)/255 for k in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)
g=R['grade']; V0=S.view_settings
assert V0.view_transform=='AgX' and V0.look=='AgX - Medium High Contrast'
old_view={'transform':V0.view_transform,'look':V0.look,'exposure':V0.exposure,'gamma':V0.gamma}
V0.view_transform='Standard';V0.look='None';V0.exposure=g['exposure'];V0.gamma=1
wn=S.world.node_tree; W=wn.nodes['Background'];SK=wn.nodes['Clear authored sky seen by camera']
assert W.bl_idname==SK.bl_idname=='ShaderNodeBackground'
W.inputs[0].default_value=(*g['ambient_linear_rgb'],1.0);W.inputs[1].default_value=g['ambient_strength']
camera_amp=g['camera_sky_strength']*2**g['exposure']
s0=rgb_linear(g['camera_sky_target_srgb'])
SK.inputs[0].default_value=(*(c/camera_amp for c in s0),1.);SK.inputs[1].default_value=g['camera_sky_strength']
for n,k in [('Late morning road-side key','key'),('Broad pale outdoor bounce','bounce')]:
    light=S.objects[n].data;assert light.type=='SUN'
    light.energy=g[k]['energy'];light.color=g[k]['rgb'];light.angle=math.radians(g[k]['angle_degrees'])
changed=[]
for target in g['matte_color_family_overrides']:
    target_prefix=target['object'];matches=[o for o in S.objects if o.name==target_prefix or (target.get('duplicates') and o.name.startswith(target_prefix+'.'))]
    assert matches, target_prefix
    for o in sorted(matches,key=lambda o:o.name):
      assert o.type=='MESH' and o not in protected and len(o.material_slots)==1,(o.name,o.type)
      slot=o.material_slots[0];old_mat=slot.material
      assert old_mat is not None and old_mat not in protect_mats and old_mat.name.startswith(target['old_prefix']),(o.name,old_mat.name)
      nw=old_mat.copy();nw.name='Parking bright matte '+o.name
      node=nw.node_tree.nodes.get('Principled BSDF');assert node
      c=(*rgb_linear(target['new_srgb']),1.0)
      if 'Specular IOR Level' in node.inputs:node.inputs['Specular IOR Level'].default_value=.25
      node.inputs['Base Color'].default_value=c;node.inputs['Roughness'].default_value=target['roughness'];node.inputs['Metallic'].default_value=0
      nw.diffuse_color=c;slot.link='OBJECT';slot.material=nw
      changed.append({'object':o.name,'old_material':old_mat.name,'new_palette_hex':target['new_srgb'],'roughness':target['roughness']})
after=[fixed(f) for f in range(1,148)]
assert after==basis_r15,"changed protected actor/prop/cue, active camera cut, or protected A/D camera"
assert recent_material_nodes()==protected_mat_before,"protected native actor shader or wardrobe changed"
assert [f for f in range(1,148) if go(f) and F.energy>0]==list(range(109,125))
go(1);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
Q={'schema':1,'source_reference_sha256':R['source_sha256'],'r15_motion_table_sha256':sha(r15_motion),'reconstructed_r16_scope':'documented transforms; formerly local bytehash not claimed','actual_input_r15_sha256':sha(src),'actual_new_1080_authoring_native_sha256':sha(dst),'fixed_147_state_semantic_sha256':digest(after),'original_material_network_hash':protected_mat_before,'unchanged_real_147_actor_prop_matrices_and_AD_camera':True,'energy_and_face_only_ray_evidence':issued,'old_view':old_view,'new_view':g,'explicit_scene_matte_materials':changed,'actual_raster_or_visual_approval':False}
report.write_text(json.dumps(Q,indent=2,ensure_ascii=False)+'\n')
print('Rebuilt camera intent, true actor/cast/props/clock invariant, bright style only. No rendering.')
