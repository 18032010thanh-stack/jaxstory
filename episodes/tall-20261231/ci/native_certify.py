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
def official():
 T=P(os.environ['RUNNER_TEMP']);repo=os.environ['GITHUB_REPOSITORY'];assert repo=='18032010thanh-stack/jaxstory';v=int(os.environ['V']);assert v in (1,2);rid=52871053559;sha='3311b97d42cbec0b98486c8e02d81395e3d865db';request=json.loads(P(sys.argv[1]).read_text());assert request['producer_run']==rid and request['producer_commit']==sha and v in request['variants']
 actual=json.loads(o(['gh','api',f'repos/{repo}/actions/runs/{rid}']));assert actual['head_sha']==sha and actual['head_branch']=='episode/20261231-tall-v1-v2';whole=T/'source-whole';rgbdir=T/'source-native';pieces=T/'source-mobile';deliver=T/'certified-whole';scenes=T/'certified-scenes'
 for p in (whole,rgbdir,pieces,deliver,scenes):p.mkdir()
 for folder,artifact in ((whole,f'Tall-TRUE-1080p60-V{v}-COMPLETE-SILENT-CANDIDATE'),(rgbdir,f'Tall-TRUE-1080p60-V{v}-COMPLETE-LOSSLESS-RGB')):
  go(['gh','run','download',str(rid),'-R',repo,'--name',artifact,'--dir',str(folder)]);go(['sha256sum','-c','sha256.txt'],cwd=folder)
 rgb=next(rgbdir.glob('*.mkv'));candidate=next(whole.glob('*.mp4'));origproof=json.load(open(whole/'proof.json'));assert (origproof['run'],origproof['commit'],origproof['variant'],origproof['decoded_frames'])==(str(rid),sha,v,2924);raw_index=json.load(open(rgbdir/'per_frame_RGB_sha256.json'));assert len(raw_index)==2924 and frames(rgb,'rgb24')==raw_index
 cuts=[0,383,644,959,1256,1463,2255,2476,2924];all_expected=[];allrgb=[];items=[];original_receipts=[];srcrows=origproof['verified_program_sources'];assert len(srcrows)==28
 for j,tag in enumerate('ABCDEFGH'):
  off,hi=cuts[j:j+2];n=hi-off;parts=[];ef=[]
  for k in range((n+119)//120):
   name=f'Tall-True60-{tag}-V{v}-chunk{k}';p=T/f'transport-{tag}-{k}';p.mkdir();go(['gh','run','download',str(rid),'-R',repo,'--name',name,'--dir',str(p)]);go(['sha256sum','-c','checksums.txt'],cwd=p)
   cp=json.load(open(p/'proof.json'));fr=json.load(open(p/'picture-frames.json'));start=off+k*120;end=min(hi,start+120);assert(cp['producer_run'],cp['producer_sha'],cp['scene'],cp['variant'],cp['verified_RGB_roundtrip'])==(str(rid),sha,tag,v,end-start);assert [x['source_ordinal'] for x in fr]==list(range(start,end));assert [x['rgb_sha256'] for x in fr]==raw_index[start:end]
   authority=next(x for x in srcrows if x['artifact']==name);assert authority['source_proof_sha']==H(p/'proof.json') and authority['actual_producer']=={'run':str(rid),'sha':sha}
   src=next(p.glob('*_SILENT_1080p60.mp4'));dst=pieces/src.name;src.rename(dst);ys=frames(dst,'yuv420p');assert len(ys)==end-start;ef+=ys;allrgb+=[x['rgb_sha256'] for x in fr];parts.append((dst,end-start));original_receipts.append({'artifact':name,'range':[start,end-1],'mobile_sha256':H(dst),'authoritative_original_mobile_decoded_YUV_hash_root':hashes_for_list(ys),'signed_source_proof_sha256':H(p/'proof.json')});shutil.rmtree(p)
  sm=scenes/f'TALL_V{v}_{tag}_NATIVE_1080p60_SILENT.mp4';assert len(ef)==n
  try:copies(parts,sm,tag);clock(sm,n);yy=frames(sm,'yuv420p')
  except (sp.CalledProcessError,AssertionError):yy=[]
  same=yy==ef;test=None
  if not same:
   # A seam can decode successfully yet corrupt pixels. Replace only that scene from its authoritative original native RGB; no Blender re-render.
   native_encode(rgb,sm,off,n);clock(sm,n);test=quality(rgb,sm,T/f'{tag}-native-fallback.ssim',n,off);assert test['min']>.955 and test['mean']>.98, (tag,test)
  all_expected+=ef;items.append(dict(scene=tag,source_0based=[off,hi-1],native_samples=n,decoded_YUV_matches_original_mobile_chunks_exactly=same,reencoded_once_from_original_native_RGB=not same,RGB_fallback_quality=test,file=sm.name,sha256=H(sm),bytes=sm.stat().st_size))
 assert allrgb==raw_index and len(all_expected)==len(allrgb)==2924
 try:clock(candidate,2924);yc=frames(candidate,'yuv420p');initial=quality(rgb,candidate,T/'before.ssim',2924)
 except (sp.CalledProcessError,AssertionError) as e:yc=[];initial={'n':0,'min':0,'mean':0,'needs_repair':type(e).__name__}
 matches=yc==all_expected;out=deliver/f'TALL_V{v}_TRUE1080p60_SILENT.mp4'
 if matches and initial['min']>.955 and initial['mean']>.98:
  shutil.copyfile(candidate,out);final=initial;method='verified existing GitHub mobile, byte-identical'
 else:
  native_encode(rgb,out,0,2924);clock(out,2924);final=quality(rgb,out,T/'after.ssim',2924);assert final['min']>.955 and final['mean']>.98,('Needs human/native quality review; do not sign',final);method='single continuous mobile encode from all 2924 verified original RGB frames; no Blender rerender'
 certificate=dict(original_producer_run=rid,original_producer_sha=sha,certificate_runner=os.environ['GITHUB_RUN_ID'],certificate_sha=os.environ['GITHUB_SHA'],variant=v,all_original_RGB_verified=2924,exact_source_ordinal_range=[0,2923],accepted_whole_method=method,original_mobile_sha256=H(candidate),accepted_mobile_sha256=H(out),native_lossless_sha256=H(rgb),original_mobile_equals_separately_decoded_28_inputs=matches,original_mobile_mismatch_ordinals=[i for i,b in enumerate(all_expected) if i>=len(yc) or yc[i]!=b],original_input_decoded_YUV_hash_root=hashes_for_list(all_expected),original_mobile_vs_native_per_frame=initial,accepted_mobile_vs_native_per_frame=final,validated_scenes=items,source_packets=original_receipts,independent_artistic_signoff=False)
 origproof['post_assembly_certificate']=certificate;(deliver/'proof.json').write_text(json.dumps(origproof,indent=1));(deliver/'sha256.txt').write_text(H(out)+'  '+out.name+'\n');(scenes/'scenes-proof.json').write_text(json.dumps(certificate,indent=1));(scenes/'sha256.txt').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(scenes.glob('*.mp4'))));print('MOBILE AND 8 COMPLETE SCENES VERIFIED',v,method,final,[(x['scene'],x['decoded_YUV_matches_original_mobile_chunks_exactly']) for x in items])
if __name__=='__main__':official()
