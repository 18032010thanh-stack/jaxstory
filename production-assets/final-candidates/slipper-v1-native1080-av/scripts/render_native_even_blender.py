#!/usr/bin/env python3
"""Locally replay one pinned original Slipper procedural component at true HD.
No source reference video, screenshot, music or protected texture payload is
shipped here. Rehydrate authorized local original assets using existing
verified portable source packages first. This adapter changes only original
portrait render raster and selects global source-even output ordinals.
Run inside Blender 4.3.2 with --disable-autoexec.
"""
from pathlib import Path
import argparse,json,hashlib,sys,os
import bpy
HERE=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-root',type=Path,required=True,help='Local authorized original/rehydrated staged source tree')
parser.add_argument('--component',required=True,help='Exact source component 01…16 from published source plan')
parser.add_argument('--out',type=Path,required=True,help='Fresh separate generated raw picture output')
parser.add_argument('--sample-native',type=int,nargs='+',help='Optional even source native ordinals in this component; still evaluate all native poses sequentially')
parser.add_argument('--verified-portable-source-sha',help='Explicit checksum of this local portable path-binding variant, only after its published manifest/locks have been independently verified')
parser.add_argument('--approved-local-metadata',type=Path,help='Optional original matching native metadata locally available; exact pose/camera/prop checks before output')
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
p=json.loads((HERE/'SOURCE_EVEN_PLAN.json').read_text());s=next(x for x in p['parts'] if x['tag']==a.component);src=a.source_root.resolve()/s['source'];out=a.out.resolve();assert out!=a.source_root.resolve() and a.source_root.resolve() not in out.parents
actual_sha=sha(src)
if a.verified_portable_source_sha:
 assert actual_sha==a.verified_portable_source_sha
else:assert actual_sha==s['source_sha256'],'Original source SHA changed; use exact original or explicitly verified published portable path-binding source.'
native=s['selected_native'];wanted=set(a.sample_native or native);assert wanted and wanted<=set(native);out.mkdir(exist_ok=False,parents=True)
# Same original native stage setup (432×768 aspect); only output raster HD
# after original imports. Preserve original genuine source stock and pose.
sys.argv=['blender','--','motion'];os.environ['SL_WIDTH']='432';os.environ['S07_PROVISIONAL_ORIGINAL']='1';os.environ['S08_FAST_PACKED']='1';os.environ[s['environment_tag']+'_OUT']=str(out)
g={'__file__':str(src),'__name__':'local_approved_native_even_HD'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),g)
if a.component=='01':g['d']['holdpars'](json.loads((a.source_root/'audit/palmfit_J_selected.json').read_text())['params'])
S=g['S'];assert S.render.engine=='BLENDER_WORKBENCH';S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100;S.render.image_settings.compression=25
def compare(x,y):
 if isinstance(x,dict) and isinstance(y,dict):
  assert set(x)==set(y);return max((compare(v,y[k]) for k,v in x.items()),default=0.)
 if isinstance(x,(list,tuple)) and isinstance(y,(list,tuple)):
  assert len(x)==len(y);return max((compare(q,z) for q,z in zip(x,y)),default=0.)
 if isinstance(x,(int,float)) and isinstance(y,(int,float)) and not isinstance(x,bool) and not isinstance(y,bool):
  d=abs(x-y);assert d<3e-5;return d
 assert x==y;return 0.
old=None
if a.approved_local_metadata:
 assert sha(a.approved_local_metadata)==s['approved_metadata_sha256']
 q=json.loads(a.approved_local_metadata.read_text());old=q if isinstance(q,list) else q['frames'];assert len(old)==s['last_native']-s['first_native']+1
rows=[];renders=[]
for f in range(s['first_native'],s['last_native']+1):
 g[s['pose']](f);g[s['camera']](f);bpy.context.view_layer.update();m=json.loads(json.dumps(g[s['meta']](f)));d=compare(m,old[f-s['first_native']]) if old is not None else None;rows.append(dict(native=f,pose_camera_meta=m,verified_original_metadata_max_delta=d))
 if f not in wanted:continue
 if a.component=='08':
  # Genuine three Blender HD physical depth renders. Apply exact linear
  # alpha water composite on host using bundled compositor (never upscale).
  g['fluid'].fluid_passes(bpy,S,g['water'],out,f)
  files=[out/z/f'f{f:05d}.png' for z in ('fluid_base','fluid_opaque','fluid_mask')]
 else:
  single=out/f'f{f:05d}.png';S.render.filepath=str(single);bpy.ops.render.render(write_still=True);files=[single]
 assert all(v.is_file() for v in files)
 renders.append(dict(source_native=f,output_ordinal=f//2,physical_raw_HD_files=[dict(relative=str(v.relative_to(out)),sha256=sha(v)) for v in files]))
(out/'source_native_even_HD_local_receipt.json').write_text(json.dumps(dict(source_component=s['tag'],source_scene=s['scene'],actual_local_source_SHA256=actual_sha,original_exact_source_match=actual_sha==s['source_sha256'],local_portable_verified_binding=bool(a.verified_portable_source_sha),all_original_native_pose_rows=rows,actual_target_resolution=[1080,1920],actual_output_even_ordinals=renders,approved_original_metadata_compared=old is not None,provisional=True),indent=2)+'\n')
print('Actual local target HD original procedural output rows',len(renders),'native source poses',len(rows))
