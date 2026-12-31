"""Technical picture acceptance for already-completed native GitHub movies: all RGB source frames, all independently decoded mobile-frame identities, per-frame full-resolution picture quality, and exact PTS. No Blender, no outside media. Never calls technical proof a creative approval."""
import hashlib,json,os,sys,shutil,statistics,subprocess as sp,tempfile,re
from fractions import Fraction as F
from pathlib import Path as P
def H(f):
 with P(f).open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def go(a,cwd=None):sp.run(a,cwd=cwd,check=True)
def o(a):return sp.check_output(a,stderr=sp.PIPE)
def frames(f,fmt):
 zz=o(['ffmpeg','-nostdin','-v','error','-threads','4','-i',str(f),'-map','0:v:0','-an','-threads','4','-pix_fmt',fmt,'-c:v','rawvideo','-fps_mode','passthrough','-f','framehash','-hash','sha256','-']).decode();return [x.rsplit(',',1)[-1].strip() for x in zz.splitlines() if x and x[0]!='#']
def clock(f,n):
 j=json.loads(o(['ffprobe','-v','error','-threads','4','-select_streams','v:0','-show_frames','-show_entries','stream=width,height,avg_frame_rate,time_base:frame=best_effort_timestamp','-of','json',str(f)]));st=j['streams'][0];assert (st['width'],st['height'],st['avg_frame_rate'])==(1080,1920,'60/1');assert [F(st['time_base'])*int(x['best_effort_timestamp']) for x in j['frames']]==[F(k,60) for k in range(n)]
def quality(native,small,report,n,offset=0):
 # Common integer clock: source Matroska uses milliseconds, mobile uses 1/60000. No floor/nearest-time misalignment.
 native_chain=(f'trim=start_frame={offset}:end_frame={offset+n},' if offset or n!=2924 else '')+'format=yuv420p,settb=1/60,setpts=N'
 fs=f'[0:v]{native_chain}[r];[1:v]format=yuv420p,settb=1/60,setpts=N[m];[r][m]ssim=shortest=1:stats_file={report}'
 go(['ffmpeg','-nostdin','-v','error','-threads','4','-i',str(native),'-threads','4','-i',str(small),'-filter_complex_threads','4','-filter_complex',fs,'-an','-f','null','-']);sc=[float(re.search(r'All:([.0-9]+)',l)[1]) for l in P(report).read_text().splitlines()];assert len(sc)==n;return dict(n=n,min=min(sc),mean=statistics.mean(sc),below_0955=[i for i,x in enumerate(sc) if x<.955],sha256_of_all_scores=H(report))
def copies(parts,output,idx):
 ed=output.parent.parent/f'assembly-{idx}.ffconcat';lt=['ffconcat version 1.0']
 for p,n in parts:lt+=["file '"+str(p.resolve())+"'",'duration %.12f'%(n/60)]
 ed.write_text('\n'.join(lt)+'\n');go(['ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',str(ed),'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','60000','-movflags','+faststart',str(output)])
def native_encode(f,output,start,n):
 chain=(f'trim=start_frame={start}:end_frame={start+n},' if start or n!=2924 else '')+'settb=1/60,setpts=N'
 go(['ffmpeg','-y','-nostdin','-v','error','-threads','4','-i',str(f),'-map','0:v','-vf',chain,'-an','-r','60','-threads','4','-c:v','libx264','-preset','fast','-profile:v','high','-pix_fmt','yuv420p','-crf','16','-video_track_timescale','60000','-movflags','+faststart',str(output)])
def hashes_for_list(x):return hashlib.sha256(('\n'.join(x)+'\n').encode()).hexdigest()
def join_rgb(parts,out,ed):
 lines=['ffconcat version 1.0']
 for p,n in parts:lines+=["file '"+str(p.resolve())+"'",'duration %.12f'%(n/60)]
 ed.write_text('\n'.join(lines)+'\n');go(['ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',str(ed),'-map','0:v:0','-an','-c:v','copy',str(out)])
def official():
 T=P(os.environ['RUNNER_TEMP']);repo=os.environ['GITHUB_REPOSITORY'];assert repo=='18032010thanh-stack/jaxstory';v=int(os.environ['V']);assert v in (1,2);rid=52871053559;sha='3311b97d42cbec0b98486c8e02d81395e3d865db';request=json.loads(P(sys.argv[1]).read_text());assert request['producer_run']==rid and request['producer_commit']==sha and v in request['variants'];mode=request.get('mode','completed-program');assert mode in ('completed-program','early-complete-28')
 obj=json.loads(o(['gh','api',f'repos/{repo}/actions/runs/{rid}']));assert obj['head_sha']==sha and obj['head_branch']=='episode/20261231-tall-v1-v2'
 pages=json.loads(o(['gh','api','--paginate','--slurp',f'repos/{repo}/actions/runs/{rid}/artifacts?per_page=100']));reg={}
 for page in pages:
  for a in page['artifacts']:
   if a['expired']:continue
   who=a.get('workflow_run') or {};assert who.get('id')==rid and who.get('head_sha')==sha
   name=a['name'];assert name not in reg,('ambiguous artifact name',name);reg[name]=a
 cuts=[0,383,644,959,1256,1463,2255,2476,2924];nms=[f'Tall-True60-{tag}-V{v}-chunk{k}' for j,tag in enumerate('ABCDEFGH') for k in range((cuts[j+1]-cuts[j]+119)//120)]
 assert len(nms)==28 and all(n in reg for n in nms),'Not all original scene packets of this version are saved. Do not spend a runner waiting; trigger only when the exact set exists.'
 official_name=f'Tall-TRUE-1080p60-V{v}-COMPLETE-SILENT-CANDIDATE';have_program=official_name in reg
 if mode=='completed-program':assert have_program and f'Tall-TRUE-1080p60-V{v}-COMPLETE-LOSSLESS-RGB' in reg,'Required original whole not yet published.'
 original=T/'source-whole';rp=T/'source-rgb-packets';mp=T/'source-mobile-packets';deliver=T/'certified-whole';scenes=T/'certified-scenes'
 for p in (original,rp,mp,deliver,scenes):p.mkdir()
 existing=None;upstream=None
 if have_program:
  go(['gh','run','download',str(rid),'-R',repo,'--name',official_name,'--dir',str(original)]);go(['sha256sum','-c','sha256.txt'],cwd=original);existing=next(original.glob('*.mp4'));upstream=json.load(open(original/'proof.json'));assert(upstream['run'],upstream['commit'],upstream['variant'],upstream['decoded_frames'])==(str(rid),sha,v,2924)
 expected_sem=json.loads((P(sys.argv[1]).parent/'approved-native-signatures.json').read_text());all_expected=[];allrgb=[];sourcerows=[];packets=[];by_scene=[];rrparts=[];moparts=[]
 for j,tag in enumerate('ABCDEFGH'):
  off,hi=cuts[j:j+2];ed=[];y=[]
  for k in range((hi-off+119)//120):
   name=f'Tall-True60-{tag}-V{v}-chunk{k}';a=reg[name];p=T/f'one-transport-{tag}-{k}';p.mkdir();go(['gh','run','download',str(rid),'-R',repo,'--name',name,'--dir',str(p)]);go(['sha256sum','-c','checksums.txt'],cwd=p)
   cp=json.load(open(p/'proof.json'));fr=json.load(open(p/'picture-frames.json'));start=off+k*120;end=min(hi,start+120);n=end-start;assert (cp['producer_run'],cp['producer_sha'],cp['scene'],cp['variant'],cp['verified_RGB_roundtrip'])==(str(rid),sha,tag,v,n) and cp['source_0based_inclusive']==[start,end-1]
   assert cp['active_engine']=='BLENDER_EEVEE_NEXT' and cp['native_size']==[1080,1920] and cp['fps']==60 and [x['source_ordinal'] for x in fr]==list(range(start,end))
   for role,g in cp['canonical_source_roles'].items():assert g['categories']==expected_sem[role]['categories']
   raw=next(p.glob('*_RGB.mkv'));look=next(p.glob('*_SILENT_1080p60.mp4'));rr=rp/raw.name;mo=mp/look.name;raw.rename(rr);look.rename(mo);ys=frames(mo,'yuv420p');assert len(ys)==n;rrparts.append((rr,n));moparts.append((mo,n));ed.append((mo,n));y+=ys;allrgb+=[x['rgb_sha256'] for x in fr]
   auth={'run':str(rid),'sha':sha};ps=H(p/'proof.json');row=dict(scene=tag,artifact=name,actual_producer=auth,range=[start,end-1],source_proof_sha=ps,previously_verified_frames_reused=cp['prior_verified_reuse_count'])
   if upstream:
    ur=next(x for x in upstream['verified_program_sources'] if x['artifact']==name);assert ur['scene']==tag and ur['source_proof_sha']==ps and ur['range']==[start,end-1]
    # Original homogeneous 3311b97 manifest records its producer at program level. Later/heterogeneous rows bind it per input. In both cases independently authenticated archive run/SHA and its signed proof above must match.
    asserted_source=ur['actual_producer'] if 'actual_producer' in ur else {'run':upstream['run'],'sha':upstream['commit']};assert asserted_source==auth and (cp['producer_run'],cp['producer_sha'])==(asserted_source['run'],asserted_source['sha'])
   sourcerows.append(row);packets.append(dict(name=name,id=a['id'],original_archive_digest=a.get('digest'),range=[start,end-1],original_mobile_sha=H(mo),source_mobile_decoded_YUV_hash_root=hashes_for_list(ys),source_receipt_sha256=ps))
   shutil.rmtree(p)
  assert len(y)==hi-off;by_scene.append((tag,off,hi,ed,y));all_expected+=y
 assert len(all_expected)==len(allrgb)==2924 and len(sourcerows)==28 and [i for q in sourcerows for i in range(q['range'][0],q['range'][1]+1)]==list(range(2924))
 rgb=T/f'TALL_V{v}_definitive_reconstructed_RGB_LOSSLESS.mkv';join_rgb(rrparts,rgb,T/'original-native-frames.ffconcat');assert frames(rgb,'rgb24')==allrgb,'FFV1 master must match all 2924 original Blender RGB hashes before any mobile acceptance.';shutil.rmtree(rp)
 scene_data=[]
 for tag,off,hi,ed,y in by_scene:
  n=hi-off;sm=scenes/f'TALL_V{v}_{tag}_NATIVE_1080p60_SILENT.mp4'
  try:copies(ed,sm,tag);clock(sm,n);observed=frames(sm,'yuv420p')
  except (sp.CalledProcessError,AssertionError):observed=[]
  unchanged=observed==y;qc=None
  if not unchanged:
   native_encode(rgb,sm,off,n);clock(sm,n);qc=quality(rgb,sm,T/f'{tag}-native-fallback.ssim',n,off);assert qc['min']>.955 and qc['mean']>.98,(tag,qc)
  scene_data.append(dict(scene=tag,source_0based=[off,hi-1],native_samples=n,decoded_YUV_matches_all_original_mobile_chunks=unchanged,reencoded_from_true_native_RGB=not unchanged,fallback_quality=qc,file=sm.name,sha256=H(sm),bytes=sm.stat().st_size))
 candidate=existing if existing else original/f'TALL_V{v}_EARLY_SOURCE_PACKET_JOIN.mp4'
 try:
  if not existing:copies(moparts,candidate,'all-original-mobile')
  clock(candidate,2924);yc=frames(candidate,'yuv420p');initial=quality(rgb,candidate,T/'before.ssim',2924)
 except (sp.CalledProcessError,AssertionError) as e:yc=[];initial={'n':0,'min':0,'mean':0,'needs_repair':type(e).__name__}
 exact=yc==all_expected;out=deliver/f'TALL_V{v}_TRUE1080p60_SILENT.mp4'
 if exact and initial['min']>.955 and initial['mean']>.98:
  shutil.copyfile(candidate,out);final=initial;method='packet-copy intact: all 2924 decoded mobile YUV images exactly equal separately decoded original H.264 source packets'
 else:
  native_encode(rgb,out,0,2924);clock(out,2924);final=quality(rgb,out,T/'after.ssim',2924);assert final['min']>.955 and final['mean']>.98,('Do not publish or certify; inspect actual frames',final);method='one uninterrupted H.264 encode directly from verified native Blender RGB; no Blender rerender'
 # Distinguish actual assembly from original standard machines. An early edition is assembled by this job, not the still-running underlying matrix.
 cert_run=os.environ['GITHUB_RUN_ID'];cert_sha=os.environ['GITHUB_SHA'];certificate=dict(source_native_run=rid,source_native_sha=sha,certificate_run=cert_run,certificate_sha=cert_sha,original_whole_was_available=have_program,variant=v,true_native_samples=2924,original_28_RGBs_and_complete_index_verified=True,accepted_whole_method=method,input_candidate_sha256=H(candidate) if candidate.exists() else None,accepted_mobile_sha256=H(out),locally_joined_lossless_sha256=H(rgb),rgb_frame_hash_root=hashes_for_list(allrgb),original_mobile_equals_all_separately_decoded_packets=exact,original_mobile_mismatch_ordinals=[i for i,b in enumerate(all_expected) if i>=len(yc) or yc[i]!=b],source_decoded_YUV_hash_root=hashes_for_list(all_expected),original_mobile_vs_native_per_frame=initial,accepted_mobile_vs_native_per_frame=final,validated_scenes=scene_data,source_packets=packets,independent_artistic_signoff=False)
 proof=dict(variant=v,scope='Actual original 1080p60 standard GitHub Blender pictures; silent technical review candidate, not artistic approval. This file was assembled/certified by this workflow.',source_exact_coverage=[0,2923],decoded_frames=2924,seconds=2924/60,lossless_all_RGB_hashes_checked=True,verified_program_sources=sourcerows,run=cert_run,commit=cert_sha,source_picture_render_run=str(rid),source_picture_render_commit=sha,post_assembly_certificate=certificate)
 (deliver/'proof.json').write_text(json.dumps(proof,indent=1));(deliver/'sha256.txt').write_text(H(out)+'  '+out.name+'\n');(scenes/'scenes-proof.json').write_text(json.dumps(certificate,indent=1));(scenes/'sha256.txt').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(scenes.glob('*.mp4'))));print('CERTIFIED ORIGINAL 28 INPUTS AND EIGHT FULL SCENES',v,have_program,method,final,[(x['scene'],x['decoded_YUV_matches_all_original_mobile_chunks']) for x in scene_data])
if __name__=='__main__':official()
