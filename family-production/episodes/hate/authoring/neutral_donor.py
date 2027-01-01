"""Build genuine untouched actor(s)-only observation. No renders or approval performed."""
from pathlib import Path
from mathutils import Vector as V
import bpy as b,os,json,hashlib
w=Path(os.environ['FAMILY_EPISODE_WORK']).resolve();p=w/'donor';job=w/'S01'
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
iv=json.load(open(job/'inventory.json'));inv={'actors':iv['actors'],'art':{},'cameras':['Neutral audit camera'],'prop_anchors':{},'support_probes':[]}
(p/'inventory.json').write_text(json.dumps(inv,indent=1));b.context.preferences.filepaths.save_version=0
for label in ['Dad','Redhead']:
 f=p/'deps'/f'Family-{label}-Actor-Only.blend'
 with b.data.libraries.load(str(f),link=False)as (a,d):d.objects=[k['object'] for k in inv['actors'][label]['parts']]
 for o in d.objects:
  if o and o.name not in s.collection.objects:s.collection.objects.link(o)
b.ops.object.camera_add(location=(0,-20,6));cam=b.context.object;cam.name='Neutral audit camera';cam.rotation_euler=(V((0,0,5))-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam;s.render.engine='CYCLES';s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1080,1920,100;s.frame_start=s.frame_end=s.render.fps_base=1;s.render.fps=30
for im in b.data.images:
 if not im.packed_file:continue
 blob=bytes(im.packed_file.data);n=hashlib.sha256(blob).hexdigest()+'.png';(p/'deps'/n).write_bytes(blob);im.filepath='//deps/'+n
 for x in im.packed_files:x.filepath='//deps/'+n
sp=json.load(open(job/'spec.json'));sp['output_ordinals']=[0,0];sp['dependencies']=sorted([str(x.relative_to(p))for x in (p/'deps').iterdir()] + ['inventory.json']);(p/'spec.json').write_text(json.dumps(sp,indent=1));b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
