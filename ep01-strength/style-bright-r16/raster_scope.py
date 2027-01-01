"""Only attest the actual complete 1080/native R16 color witness basis; no render."""
from hashlib import sha256
from pathlib import Path
import json,sys

PURPOSE='ep01_s01_r16_bright_cartoon_witness_only'
SOURCE='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2'
N='Strength_V11_WORKING.blend'
SCOPE=[0,148]
def rd(p):return json.loads(p.read_text())
def wr(p,data):
 assert not p.exists()
 p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def h(p):
 with p.open('rb')as f:return __import__('hashlib').file_digest(f,'sha256').hexdigest()
def stage(job):
 import bpy
 s=bpy.context.scene;r=s.render
 J=job.resolve();P=J/N
 assert P==Path(bpy.data.filepath).resolve() and r.engine=='CYCLES' and (s.frame_start,s.frame_end)==(1,149)
 assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(1080,1920,100,30,1.0)
 assert list(s["exact_existing_source_output_ordinal_range"])==SCOPE and len(s.timeline_markers)==6 and len([x for x in s.objects if x.get('family_actor_id')])==8
 assert rd(J/'source-clock.json')['source_sha256']==SOURCE
 pal=json.loads(s['owner_bright_cartoon_authoring_proof'])
 assert pal['profile']=='owner_bright_cartoon_20270101_A1-S01-r16' and pal['bounded_only_requested_out_ordinals']==[25,63,90,136]
 assert pal['not_stage_or_color_approval'] is True and len(pal['static_light_changes'])==6 and pal['protected_actor_and_toothbrush_slots']>15
 assert s.view_settings.view_transform=='Standard' and s.view_settings.look=='None' and abs(s.view_settings.exposure+.23)<1e-6
 assert pal['selective_material_modes']['soft_ceiling']==3 and pal['selective_material_modes']['contrast_ink']==1
 for n,a in pal['static_light_changes'].items():
  actual=s.objects[n].data
  assert abs(actual.energy-a['after'][0])<1e-5 and abs(actual.size-a['after'][1])<1e-5
  assert max(abs(x-y)for x,y in zip(actual.color,a['after'][2]))<1e-6
 common=h(P)
 wr(J/'owner-palette-proof.json',{'actual_native_sha256':common,'reference_sha256':SOURCE,'only_rendered_witness_clock':[25,63,90,136],
   'applied':pal,'post_reopen_mode':'actual Blender scene data only; no pixel or style pass'})
 wr(J/'preview-raster-contract.json',{'source_1080_native_sha256':common,'preview_native_sha256':common,
   'preview_native':N,'purpose':PURPOSE,'scope':SCOPE,'fps':'30/1','resolutions':{'source':[1080,1920],'preview':[1080,1920]},
   'preview_only':True,'eligible_for_stage_lock':False,'actual_blender_reopen':True})
 p=J/'spec.json';d=rd(p)
 assert d['native_blend']==N and d['output_ordinals']==SCOPE and d['blender_first_frame']==1
 assert d['episode']=='ep01-strength' and d['scene']=='s01-home' and d['resolution']==[1080,1920]
 d.update(attempt='r16-owner-bright-cartoon-bounded-witness-only', production_trial_kind=PURPOSE,preview_only=True,no_final_artifact=True)
 extras=['owner-palette-proof.json','preview-raster-contract.json','causal-frame-native.json','causal-subframe-native.json','grounded-gait-probe.json','preview-actual-admission.json']
 assert not set(extras)&set(d['dependencies'])
 d['dependencies']+=extras
 p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
 stage(Path(sys.argv[sys.argv.index('--')+1]))
