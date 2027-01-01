'''Set raster-only review sizing on exact already evaluated R15 native. No rendering, no appearance changes.'''
from pathlib import Path
import bpy as b,json,sys,os
s=b.context.scene;src=Path(b.data.filepath);dst,old_report=map(Path,sys.argv[sys.argv.index('--')+1:]);native=dst.with_suffix('.native.json')
assert dst.name=='Parking_R17_Bright_Cartoon_Witness.blend' and not dst.exists() and not native.exists()
if os.environ.get('GITHUB_ACTIONS')=='true':assert dst.resolve().is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
assert (s.frame_start,s.frame_end,s.render.engine,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.fps,s.render.fps_base)==(1,147,'CYCLES',1080,1920,100,30,1.)
assert s.cycles.samples==5 and s.cycles.use_denoising and s.cycles.device=='CPU'
markers=sorted((m.frame,m.camera.name)for m in s.timeline_markers if m.camera and 1<=m.frame<=147);assert [f for f,m in markers]==[1,26,52,71,109,125]
r=json.loads(old_report.read_text());assert r['frames']==1386
new=[{'id':f'01{chr(65+i)}','camera':m,'frames':[f,markers[i+1][0]-1 if i+1<len(markers) else 147],'truly_reopened_camera':m}for i,(f,m)in enumerate(markers)]
r['cameras']=new+[x for x in r['cameras']if not x['id'].startswith('01')]
s.render.resolution_x=432;s.render.resolution_y=768
s['preview_only_not_transferable']=True;s.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
native.write_text(json.dumps(r,indent=2)+'\n');print('R17 exact six-witness phone raster profile, Cycles five native samples retained; no pixels.')
