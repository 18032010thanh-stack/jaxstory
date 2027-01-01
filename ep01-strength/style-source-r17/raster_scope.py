"""Direct current actual full S01 source-look nonrender proof; fresh provider gate still required."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
# Keep this summary module importable in ordinary Python for final numeric admission.
# Blender-only module import belongs inside stage(), never at module import.
PROFILE='owner_source_matched_20270101_A1-S01-r17'
PREVIOUS='owner_bright_cartoon_20270101_A1-S01-r16'
SOURCE='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2'
WITNESSES=[25,63,90,136]
PURPOSE='ep01_s01_r17_source_look_witness_only'; N='Strength_V11_WORKING.blend'; SCOPE=[0,148]
def r(p):return json.loads(p.read_bytes())
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def w(p,d):assert not p.exists();p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def stage(job):
 import bpy
 import source_look_r17 as style
 assert (style.PROFILE,style.PREVIOUS,style.SOURCE,style.WITNESSES)==(PROFILE,PREVIOUS,SOURCE,WITNESSES)
 from source_look_r17 import H,node_graph,protected_materials,structure
 s=bpy.context.scene;j=job.resolve();nf=j/N;R=s.render
 assert Path(bpy.data.filepath).resolve()==nf and (s.frame_start,s.frame_end)==(1,149) and list(s['exact_existing_source_output_ordinal_range'])==SCOPE and len(s.timeline_markers)==6
 assert R.engine=='CYCLES' and (R.resolution_x,R.resolution_y,R.resolution_percentage,R.fps,R.fps_base)==(1080,1920,100,30,1.0)
 assert r(j/'source-clock.json')['source_sha256']==SOURCE
 author=r(j/'source-look-r17-author-proof.json')
 authored_hash_record=dict(author)
 authored_hash_record['actual_nonlight_pose_camera_prop_frame_signatures_unchanged']={int(k):v for k,v in author['actual_nonlight_pose_camera_prop_frame_signatures_unchanged'].items()}
 assert author['profile']==s['owner_style_profile_applied']==PROFILE and author['previous_profile']==PREVIOUS and H(authored_hash_record)==s['owner_source_look_r17_proof_sha256'] and author['actual_requested_witnesses']==WITNESSES
 assert s.view_settings.view_transform=='Khronos PBR Neutral' and s.view_settings.look=='None' and abs(s.view_settings.exposure)<1e-6
 a=protected_materials(s);assert len(a)==146 and H(a)==author['protected_material_mapping_sha256']
 g,f=structure(s);assert g==author['original_geometry_and_meshUV_shape_signature_unchanged'] and {str(k):v for k,v in f.items()}==author['actual_nonlight_pose_camera_prop_frame_signatures_unchanged']
 assert len(author['authored_source_surface_materials'])==139
 for name,x in author['authored_source_surface_materials'].items():
  obj=s.objects[name];assert obj.material_slots[0].material.name==x['to'] and H(node_graph(obj.material_slots[0].material.node_tree))==x['graph_sha256']
 for name,x in author['source_key_fill_lighting'].items():
  obj=s.objects[name];q=x['after'];assert sum(abs(a-b)for a,b in zip(obj.location,q[0]))<.0001 and abs(obj.data.energy-q[1])<1e-4 and abs(obj.data.size-q[2])<1e-4
 lamp=s.objects[author['source_practical']['object']]
 rows=[];start=s.frame_current
 for n,v in author['source_practical']['door_open_source_only']:
  s.frame_set(n+1);bpy.context.view_layer.update();assert abs(lamp.data.energy-v)<.0001;rows.append([n,lamp.data.energy])
 s.frame_set(start);bpy.context.view_layer.update()
 native=h(nf)
 w(j/'owner-palette-proof.json',{'actual_native_sha256':native,'reference_sha256':SOURCE,'only_rendered_witness_clock':WITNESSES,'applied':author,'post_reopen_mode':'actual Blender native material, geometry, all149 pose-camera and original actor graph binding verified; no pixels/style approval','fresh_reopened_practical_actual':rows,'author_proof_sha256':h(j/'source-look-r17-author-proof.json')})
 w(j/'preview-raster-contract.json',{'source_1080_native_sha256':native,'preview_native_sha256':native,'preview_native':N,'purpose':PURPOSE,'scope':SCOPE,'fps':'30/1','resolutions':{'source':[1080,1920],'preview':[1080,1920]},'preview_only':True,'eligible_for_stage_lock':False,'actual_blender_reopen':True})
 p=j/'spec.json';d=r(p);assert d['native_blend']==N and d['output_ordinals']==SCOPE and d['blender_first_frame']==1 and d['episode']=='ep01-strength' and d['scene']=='s01-home' and d['resolution']==[1080,1920]
 d.update(attempt='r17-owner-source-matched-bounded-witness-only',production_trial_kind=PURPOSE,preview_only=True,no_final_artifact=True)
 extra=['source-look-r17-author-proof.json','source-look-art-delta.json','fresh-donor.json','owner-palette-proof.json','preview-raster-contract.json','causal-frame-native.json','causal-subframe-native.json','grounded-gait-probe.json','preview-actual-admission.json']
 assert not set(extra)&set(d['dependencies']);d['dependencies']+=extra;p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':stage(Path(sys.argv[sys.argv.index('--')+1]))
