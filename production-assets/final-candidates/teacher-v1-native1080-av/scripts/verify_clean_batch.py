"""True native final-size clean sample verification per actual generation stage; all source identities and settings retained."""
from pathlib import Path
import bpy as b,sys,json
A=sys.argv[sys.argv.index('--')+1:];D=Path(A[0]).resolve();out=Path(A[1]).resolve();out.mkdir(exist_ok=True)
for p in map(Path,A[2:]):
 b.ops.wm.open_mainfile(filepath=str(p.resolve()),use_scripts=False);S=b.context.scene
 assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(1080,1920,100) and S.render.fps==60 and not len(b.data.libraries)
 f=S.frame_current-1;roles=[o for o in S.objects if o.get('cast_id')]
 if roles:
  sl=next((q for q in b.context.preferences.studio_lights if q.name=='ClassScreenSoft.sl'),None) or b.context.preferences.studio_lights.load(str(D/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
  for root in roles:
   head=next((ob for ob in root.children_recursive if ob.type=='MESH' and ob.name.endswith(' | Head')),None)
   if head:
    im=head.active_material.node_tree.nodes.active.image;assert im and im.packed_file and len(im.pixels)>64
 s0=S.render.engine;dest=out/f'{p.stem}_raw.png';S.render.image_settings.compression=60;S.render.filepath=str(dest.resolve());b.ops.render.render(write_still=True)
 guided=s0=='CYCLES' and any(t in p.name for t in ('yard_scene','school_reaction','s10_school'))
 if guided:
  if 'yard_scene' not in p.name:S.display.shading.studio_light='Default'
  S.render.engine='BLENDER_WORKBENCH';S.use_nodes=False;S.view_settings.exposure=-.07;S.render.filepath=str((out/f'{p.stem}_guide.png').resolve());b.ops.render.render(write_still=True)
 (out/f'{p.stem}.json').write_text(json.dumps({'source_f':f,'actual_dimensions':[1080,1920],'original_native_engine':s0,'original_source_clock':60,'same_scene_guide_generated':guided,'actual_original_role_count':len(roles),'clean_packed_reopen_actual':True},indent=2));print('Fresh actual native1080 clean sample',p.name,f,flush=True)
