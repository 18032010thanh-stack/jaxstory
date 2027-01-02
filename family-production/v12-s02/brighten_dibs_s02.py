"""DIBS S02 V1.2, scene-level matte daytime cartoon art. Keep all actors, prop transforms, fixed camera, paths, native timing untouched. Sole changed node inputs/materials explicitly restricted to existing architecture/lighting. No render."""
import bpy as b,hashlib,json,sys,math
from pathlib import Path
i=sys.argv.index('--');folder,report=map(lambda x:Path(x).resolve(),sys.argv[i+1:i+3]);src=Path(b.data.filepath);s=b.context.scene;inv=json.loads((src.parent/'inventory.json').read_bytes());H=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();folder.mkdir(exist_ok=True,parents=True);b.context.preferences.filepaths.save_version=0
fixed={r['object']for a in inv['actors'].values()for r in a['parts']};cast_materials={m.material for n in fixed for m in s.objects[n].material_slots if m.material};paintlog={};lights={}
def newcolor(n,rgb):
 if n.startswith('Kitchen.Countertop'):return (.33,.125,.043)
 if n.startswith(('Kitchen.CabinetPanel','Kitchen.Counter')):return (.092,.38,.56)
 if n.startswith('Kitchen.DrawerTrim'):return (.42,.20,.068)
 if n.startswith('Kitchen.DrawerPull'):return (.73,.69,.58)
 if n=='Kitchen.Floor':return (.66,.46,.255)
 if n=='Kitchen.Ceiling':return (.83,.82,.66)
 if n.startswith(('Kitchen.BelowWindow','Kitchen.EastWall','Kitchen.WestReturn','Kitchen.SouthReturn','Kitchen.North','Kitchen.EastHigh','Kitchen.WindowLintel','Kitchen.DoorLintel')):return (.80,.685,.305)
 if n=='Kitchen.BeyondWindow':return (.20,.67,.94)
 if n.startswith('Living.Floor'):return (.55,.345,.145)
 if n.startswith('Living.Rug'):return (.70,.50,.25)
 if any(x in n for x in ('Sage','ClockWallPanel','Living.North.pier','BelowWindow','WindowLintel','DoorLintel')):return (.57,.69,.335)
 if n.startswith('Living.Sofa'):return (.65,.115,.075)
 if 'Sky'in n:return (.24,.72,.94)
 if 'TreeCrown'in n:return (.115,.47,.21)
 if n in ('Interior.CreamCeiling','Interior.NorthCoving'):return (.88,.84,.66)
 if 'Trunk'in n:return (.37,.18,.07)
 return None
for nm,a in inv['art'].items():
 o=s.objects[nm]
 if a['category'] not in ('set','environment') or o.type!='MESH':continue
 for idx,slot in enumerate(o.material_slots):
  m=slot.material
  if not m:continue
  proposed=newcolor(nm,m.diffuse_color)
  if not proposed:continue
  # No actor/shared-prop material edit; use genuinely new authored set paint only.
  old=m;m=old.copy();m.name='DIBS cel / '+nm+(' '+str(idx)if idx else'');slot.material=m;assert m not in cast_materials
  before=list(old.diffuse_color[:3]);m.diffuse_color=(*proposed,1);m.roughness=.89;m.metallic=0;m.use_nodes=True;nt=m.node_tree
  bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if bs:
   if not bs.inputs['Base Color'].is_linked:bs.inputs['Base Color'].default_value=(*proposed,1)
   bs.inputs['Roughness'].default_value=.89;bs.inputs['Metallic'].default_value=0;bs.inputs['Specular IOR Level'].default_value=.16
   bs.inputs['Emission Color'].default_value=(*proposed,1);bs.inputs['Emission Strength'].default_value=.105 if 'Sky'not in nm else .17
  paintlog[nm+'#'+str(idx)]=[before,list(proposed)]
for n,(power,size,col)in {'WindowSoft':(960,6.8,(1,.97,.90)),'CameraSoft':(1160,8.2,(.95,.98,1)),'HairRim':(505,4.2,(1,.88,.73)),'Kitchen.ReverseSoft':(1670,8.6,(1,.971,.90)),'Kitchen.WindowBounce':(1110,7.3,(.91,.97,1)),'Kitchen.ObserverFill':(720,6.8,(1,.97,.91))}.items():
 l=s.objects[n].data;lights[n]=[l.energy,l.size,power,size];l.energy=power;l.size=size;l.color=col
w=s.world.node_tree.nodes['Background'];w.inputs['Color'].default_value=(.76,.84,.97,1);w.inputs['Strength'].default_value=.61
s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None';s.view_settings.exposure=-.12;s.view_settings.gamma=1
assert s.render.resolution_x==720 and s.render.resolution_y==1280 and s.frame_end==126 and len(fixed)==136
# Relative paths already closed as //deps, reused byte-for-byte in the new independent stage.
dest=folder/'native.blend';b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False);b.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False);s=b.context.scene
pp=sorted(set(Path(x).resolve()for x in b.utils.blend_paths(absolute=True,packed=True)));assert all(x.is_file()and x.is_relative_to(folder)for x in pp)
report.write_text(json.dumps({'input_sha256':H(src),'output_sha256':H(dest),'stage':'V1.2 art before actual V1.1 lock','resolution':[720,1280],'source_context':'Same-position original source F390 trophy and F440 kitchen opened and sampled. F440 yellow rear wall median RGB (207,188,104), blue lower cabinet (52,115,140); F390 dark orange oak floor (81,18,0). Keep warm kitchen wall, blue front and distinct chocolate counter; broader diffuse fill protects expressions. Parent requested bright saturated cartoon, not photo skin, and not uniform whitening. No new geometry or cast material.','camera_or_cast_changed_by_this_recipe':False,'matte_daytime_set_regions':paintlog,'lighting_was_then_now':lights,'tone_transform':s.view_settings.view_transform,'reopened_dependency_count':len(pp),'scope':'Scene-wide authored art only; actual visual, clipping and source-color comparison pending completed GitHub production scene.'},indent=2)+'\n');print('DAYTIME',len(paintlog),len(lights),H(dest))
