"""Render an already-approved exact source generator at actual 1080x1920. 
Same source-frame world state (source f+1 at original 60Hz), only true render dimensions/compression/output changed.
Evaluate every original source frame, render selected even source ordinals only. No media upscale.
"""
import bpy as b,sys,os,re,json,hashlib,struct,time
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:]
root=Path(A[0]).resolve();job=json.loads(Path(A[1]).read_text());script=root/job['script'];stage=root/job['stage'];receipt=root/'final1080_v1/worker_receipts'/f"{job['id']}.jsonl";receipt.parent.mkdir(exist_ok=True,parents=True)
limit=int(A[2]) if len(A)>2 else 0
def sha(p):
 with p.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
assert sha(script)==job['script_sha256']
for filename,h in job['frozen_stage_inputs'].items():assert sha(stage/filename)==h,(filename,h)
for filename,h in job['frozen_source_dependency_sha256'].items():assert sha(root/filename)==h,(filename,h)
# Exact job manifest identity; a resume cannot cross revision, source file or output/raster policy.
jobsha=hashlib.sha256(json.dumps(job,sort_keys=True,separators=(',',':')).encode()).hexdigest()
old={}
if receipt.exists():
 for line in receipt.read_text().splitlines():
  q=json.loads(line);assert q['job_sha256']==jobsha,(job['id'],'old job differs');assert q['file'] not in old;old[q['file']]=q
def dimensions(p):
 with p.open('rb') as fd:
  a=fd.read(24)
 assert a[:8]==b'\x89PNG\r\n\x1a\n' and a[12:16]==b'IHDR';return struct.unpack('>II',a[16:24])
def state(s):
 # Exact current world state including transform/visibility and active face texture; generator source and initial assets pinned separately.
 fields=[]
 for ob in sorted(s.objects,key=lambda q:q.name):
  if ob.hide_render:continue
  data=ob.data
  material=[]
  if ob.type=='MESH':
   for m in data.materials:
    if not m:continue
    im=m.node_tree.nodes.active.image.name if m.use_nodes and m.node_tree.nodes.active and m.node_tree.nodes.active.type=='TEX_IMAGE' and m.node_tree.nodes.active.image else None
    material.append((m.name,im,tuple(round(v,7) for v in m.diffuse_color)))
  fields.append((ob.name,ob.type,tuple(tuple(round(v,7) for v in q) for q in ob.matrix_world),len(data.vertices) if ob.type=='MESH' else None,material))
 return hashlib.sha256(repr((s.frame_current,s.camera.name,s.camera.data.lens,fields)).encode()).hexdigest()
count=0;first_actual=False
def _native_render(bb,**kwargs):
 global count,first_actual
 S=bb.context.scene;f=S.frame_current-1
 # Never silently infer target ordinal from a filename or synthesize intermediate motion.
 dest=Path(S.render.filepath).resolve()
 if f%2 or f<job['first'] or f>job['last']:return {'FINISHED'}
 assert dest.stem==f'render_{f:04d}',(f,str(dest));assert dest.is_relative_to(stage),dest
 rel=str(dest.relative_to(stage));engine=S.render.engine
 # While evaluating source algorithm keep existing camera/source clock. Only real Blender raster dimensions change.
 oldwh=(S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)
 S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.compression=60
 hashstate=state(S)
 if rel in old and dest.exists():
  r=old[rel];assert r['state_sha256']==hashstate and r['engine']==engine,(rel,'same source state mismatch')
  assert dimensions(dest)==(1080,1920) and sha(dest)==r['png_sha256'],(rel,'existing frame checkpoint corrupt/mutated')
  if '/native/' in dest.as_posix():first_actual=True
  S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=oldwh
  return {'FINISHED'}
 free=os.statvfs(stage);assert free.f_bavail*free.f_frsize>=2*1024**3,('pause insufficient disk',free.f_bavail*free.f_frsize)
 # Save one representative exact genuine native 1080 render state per generator to support clean-frame reopens.
 if not first_actual and '/native/' in dest.as_posix():
  snap=root/'final1080_v1/snapshots';snap.mkdir(exist_ok=True)
  p=snap/f"{job['id']}_F{f:04d}_native1080.blend"
  if not p.exists():
   for im in b.data.images:
    if im.has_data and not im.packed_file and im.type not in ('RENDER_RESULT','COMPOSITING'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//native1080_clean.png';b.ops.wm.save_as_mainfile(filepath=str(p),compress=True);S.render.filepath=str(dest)
  first_actual=True
 start=time.monotonic();res=bb.ops.render.render(**kwargs);assert dimensions(dest)==(1080,1920)
 r={'job_id':job['id'],'job_sha256':jobsha,'source_native_ordinal':f,'final_frame_index':f//2,'file':rel,'engine':engine,'dimensions':[1080,1920],'png_sha256':sha(dest),'state_sha256':hashstate,'render_elapsed_s':time.monotonic()-start,'bytes':dest.stat().st_size,'actual_blender_render':True}
 with receipt.open('a') as fd:fd.write(json.dumps(r,separators=(',',':'))+'\n');fd.flush();os.fsync(fd.fileno())
 count+=1
 S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=oldwh
 print('FINAL1080 ACTUAL',job['id'],f,engine,r['bytes'],r['render_elapsed_s'],flush=True)
 if limit and count>=limit:raise SystemExit(0)
 return res
def _suppress_review_snap(**kwargs):return {'FINISHED'}
code=script.read_text()
assert code.count('b.ops.render.render(')>0
# Only alter rendering and duplicate stored review snapshots. No original pose, geometry, timing, materials, VFX, or original arm mapping changed.
code=code.replace('b.ops.render.render(', '_native_render(b,').replace('b.ops.wm.save_as_mainfile(', '_suppress_review_snap(')
sys.argv=sys.argv[:sys.argv.index('--')+1]+['full',stage.name]
exec(compile(code,str(script),'exec'),{'__name__':'__main__','__file__':str(script),'_native_render':_native_render,'_suppress_review_snap':_suppress_review_snap})
