"""Standard-runner, scene-owned full 1080x1920/60 execution. Current native graph must equal the private approved signature; originals/native never get uploaded."""
import os,sys,subprocess as sp,json,hashlib,shutil,math,struct,time
from pathlib import Path as P
D=P(os.environ['EP_ROOT']);T=P(os.environ['RUNNER_TEMP']);B=T/'exact-native';B.mkdir(exist_ok=True);ROOT=P(os.environ['GITHUB_WORKSPACE']);off={'A':0,'B':383,'C':644,'D':959,'E':1256,'F':1463,'G':2255,'H':2476};length={'A':383,'B':261,'C':315,'D':297,'E':207,'F':792,'G':221,'H':448};s=os.environ.get('EP_SEG');v=int(os.environ['EP_VER']);R7='3e4450f0448fae4de9511a2ba808745c6a4f80c4';R10='a9d1ac9a6db84f739fc4331454fd3e5917c8793e';CAN='3f8b22f7dac51baf77e54a3c35d3d2fab87ea6de';CLOCK=60;CHUNK=120
def h(f):
 q=hashlib.sha256()
 with open(f,'rb') as r:
  for block in iter(lambda:r.read(4194304),b''):q.update(block)
 return q.hexdigest()
def go(a,cwd=None,env=None):sp.run(a,check=True,cwd=cwd,env=env)
def o(a,cwd=None):return sp.check_output(a,cwd=cwd)
def fq(a):
 return [l.split(',')[-1].strip() for l in o(a+['-map','0:v:0','-an','-threads','3','-c:v','rawvideo','-pix_fmt','rgb24','-f','framehash','-hash','sha256','-']).decode().splitlines() if ',' in l and not l.startswith('#')]
def fpscheck(p,n):
 j=json.loads(o(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=width,height,avg_frame_rate,nb_read_frames,pix_fmt','-of','json',str(p)]))['streams'][0];assert (j['width'],j['height'],j['avg_frame_rate'],int(j['nb_read_frames']))==(1080,1920,'60/1',n),j;return j
def bld(py,file=None,env=None):
 cmd=['xvfb-run','-a','blender','-b','-t','4','--disable-autoexec']+([str(file)] if file else [])+['--python-exit-code','1','-P',str(py)];go(cmd,cwd=D,env={**os.environ,**(env or {})})
def prepare():
 assert s in off and v in (1,2)
 # Keep the canonical studio graph generation in its preview settings, then override resolution only when rendering.
 srcdir=str(D.relative_to(ROOT));go(['git','fetch','--no-tags','--depth','1','origin',R10],cwd=ROOT);go(['git','checkout',R10,'--',srcdir+'/code'],cwd=ROOT)
 if s=='C':
  go(['git','fetch','--no-tags','--depth','1','origin',R7],cwd=ROOT);arch=o(['git','show',R7+':'+srcdir+'/code/beats.py'],cwd=ROOT);(D/'code/r7_frozen_riding.py').write_bytes(arch)
 env={'EP_ENGINE':'CYCLES','EP_PERCENT':'25','EP_SAMPLES':'4','EP_QUALITY':'review'}
 base=f'{s}-V{v}';native=D/f'native/TALL_{s}_V{v}.blend';spans=[];paths={}
 if s=='C':
  bld(D/'code/r7_frozen_riding.py',env=env);tag=f'C-prefix-V{v}';dest=B/(tag+'.blend');shutil.copyfile(native,dest);paths[tag]=str(dest);spans.append([1,254,tag])
 bld(D/('code/episode.py' if s=='A' else 'code/beats.py'),env=env);dest=B/(base+'.blend');shutil.copyfile(native,dest);paths[base]=str(dest)
 if s=='C':spans.append([255,length[s],base])
 elif s=='F' or (s=='G' and v==2):
  code='F-memory' if s=='F' else 'G-arrival';tag=f'{code}-V{v}';bld(D/'code/bounded_retake.py',native,{**env,'RETAKE':code});dest=B/(tag+'.blend');shutil.copyfile(D/f'native/bounded/{tag}.blend',dest);paths[tag]=str(dest);spans=([[1,145,base],[146,275,tag],[276,792,base]] if s=='F' else [[1,65,tag],[66,221,base]])
 else:spans=[[1,length[s],base]]
 assert [f for lo,hi,q in spans for f in range(lo,hi+1)]==list(range(1,length[s]+1))
 sigout=T/'signature-verification.json';bld(D/'ci/native_fingerprint.py',env={'SIG_MODE':'verify','SIG_INPUT':json.dumps(paths),'SIG_OUTPUT':str(sigout),'SIG_APPROVED':str(D/'ci/approved-native-signatures.json')})
 (T/'native-edit.json').write_text(json.dumps({'spans':spans,'paths':paths,'semantics':json.load(open(sigout))}));reuse={'verified':False,'reason':'no compatible completed canary requested'}
 if s=='B' and v==2:
  # This is the only prior true 60Hz movie of this scope. Do not assume two standard runners have equivalent pixels.
  try:
   canpath=T/'earlier-candidate';canpath.mkdir();repo=os.environ['GITHUB_REPOSITORY'];obj=json.loads(o(['gh','api',f'repos/{repo}/actions/runs/52869246582']));assert obj['head_sha']==CAN
   go(['gh','run','download','52869246582','-R',repo,'--name','Tall-HD-B-V2-168-223-canary','--dir',str(canpath)]);go(['sha256sum','-c','sha256.txt'],cwd=canpath);actual=list(canpath.glob('*_RGB_LOSSLESS.mkv'))[0];expected=json.loads((canpath/'rendered-native-frames.json').read_text());assert len(expected)==56 and [i['ordinal']+1 for i in expected]==list(range(168,224));digest=fq(['ffmpeg','-nostdin','-v','error','-i',str(actual)]);assert digest==[i['decoded_rgb_sha256'] for i in expected]
   for idx in (0,55):
    p=T/f'can-edge-{idx}';p.mkdir();ff=168+idx;bld(D/'code/motion_review.py',paths[base],{'EP_START':str(ff),'EP_END':str(ff),'EP_STEP':'1','EP_PERCENT':'100','EP_SAMPLES':'2','EP_ENGINE':'BLENDER_EEVEE_NEXT','EP_OUTPUT':str(p),'EP_LOCK':'none'});assert fq(['ffmpeg','-nostdin','-v','error','-i',str(p/'00000.png')])==[digest[idx]]
   unpack=T/'trusted-canary-png';unpack.mkdir();go(['ffmpeg','-nostdin','-v','error','-i',str(actual),'-map','0:v','-an','-vf','format=rgb24','-threads','3','-fps_mode','passthrough','-start_number','168',str(unpack/'%04d.png')]);reuse={'verified':True,'run':52869246582,'commit':CAN,'actual_matching_native_RGB_overlap':[168,223],'same_settings':True,'native_frame_range':[168,223]}
  except Exception as exc:reuse={'verified':False,'reason':str(exc)[:350]}
 (T/'reuse.json').write_text(json.dumps(reuse));print('NATIVE_READY',s,v,spans,reuse)
def chunk(k):
 lo=k*CHUNK+1;hi=min(length[s],lo+CHUNK-1);assert lo<=hi;state=json.load(open(T/'native-edit.json'));reuse=json.load(open(T/'reuse.json'));chunkdir=T/f'shard{k:02d}';chunkdir.mkdir();pixels=T/f'pix{k:02d}';pixels.mkdir();pack=[];retained_count=0
 for a,b,tag in state['spans']:
  a=max(lo,a);b=min(hi,b)
  if a>b:continue
  small=pixels/tag;small.mkdir();keep=[]
  if reuse.get('verified'):
   for kk in range(a,b+1):
    if 168<=kk<=223:os.link(T/f'trusted-canary-png/{kk:04d}.png',small/f'{kk-a:05d}.png');keep.append(kk)
  bld(D/'code/motion_review.py',state['paths'][tag],{'EP_START':str(a),'EP_END':str(b),'EP_STEP':'1','EP_PERCENT':'100','EP_SAMPLES':'2','EP_ENGINE':'BLENDER_EEVEE_NEXT','EP_OUTPUT':str(small),'EP_LOCK':'none'})
  z=json.load(open(small/'hashes.json'));assert [q['ordinal'] for q in z]==list(range(a-1,b));retained_count+=len(keep)
  for j,q in enumerate(z):
   ff=a+j;src=small/q['output'];dest=pixels/f'{ff-lo:05d}.png';os.link(src,dest);assert h(src)==q['sha256']
   with src.open('rb') as dev:dev.seek(16);assert struct.unpack('>II',dev.read(8))==(1080,1920)
   q.update(source_ordinal=off[s]+ff-1,native_frame=ff,exact_native_role=tag,verified_canary_reuse=ff in keep);pack.append(q)
 assert len(pack)==hi-lo+1
 name=f'TALL_{s}_V{v}_{lo:04d}-{hi:04d}';sm=chunkdir/(name+'_SILENT_1080p60.mp4');rgb=chunkdir/(name+'_RGB.mkv');source=['ffmpeg','-nostdin','-v','error','-threads','4','-framerate','60','-start_number','0','-i',str(pixels/'%05d.png')];go(source+['-map','0:v','-an','-c:v','ffv1','-level','3','-coder','1','-context','1','-g','1','-slicecrc','1','-pix_fmt','bgr0','-threads','4',str(rgb)]);pr=fq(source);assert pr==fq(['ffmpeg','-nostdin','-v','error','-i',str(rgb)]) and len(pr)==len(pack)
 go(['ffmpeg','-nostdin','-v','error','-i',str(rgb),'-map','0:v','-an','-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-crf','16','-threads','4','-preset','fast','-r','60','-video_track_timescale','60000','-movflags','+faststart',str(sm)]);probe=fpscheck(sm,len(pr))
 for i,q in enumerate(pack):q['rgb_sha256']=pr[i]
 (chunkdir/'picture-frames.json').write_text(json.dumps(pack,separators=(',',':')));(chunkdir/'proof.json').write_text(json.dumps({'scene':s,'variant':v,'source_0based_inclusive':[off[s]+lo-1,off[s]+hi-1],'native_1based_inclusive':[lo,hi],'verified_RGB_roundtrip':len(pr),'prior_verified_reuse_count':retained_count,'canary_check':reuse,'active_engine':'BLENDER_EEVEE_NEXT','native_size':[1080,1920],'fps':60,'samples':2,'renderer':'Blender 4.3.2','producer_run':os.environ['GITHUB_RUN_ID'],'producer_sha':os.environ['GITHUB_SHA'],'frozen_scene_authoring':R10,'frozen_riding_authoring':R7,'canonical_source_roles':state['semantics'],'review_only_not_release':True,'render_seconds':sum(q['seconds'] for q in pack),'probe':probe},indent=1));(chunkdir/'checksums.txt').write_text(''.join(f'{h(f)}  {f.name}\n' for f in sorted(chunkdir.iterdir())));shutil.rmtree(pixels);print('VERIFIED_NATIVE_SEGMENT',name,len(pr),retained_count)
def assemble():
 repo=os.environ['GITHUB_REPOSITORY'];run=os.environ['GITHUB_RUN_ID'];dirs=[];frames=[];sources=[];expected=[]
 for sk,n in length.items():
  for k in range((n+CHUNK-1)//CHUNK):
   tar=T/f'{sk}{v}-{k}';tar.mkdir();artifact=f'Tall-True60-{sk}-V{v}-chunk{k}'
   authority={'run':run,'sha':os.environ['GITHUB_SHA']}
   if os.getenv('VERIFIED_RERUN_SOURCE_MAP'):authority=json.load(open(os.environ['VERIFIED_RERUN_SOURCE_MAP']))[f'{sk}:{v}:{k}']
   go(['gh','run','download',authority['run'],'-R',repo,'--name',artifact,'--dir',str(tar)]);go(['sha256sum','-c','checksums.txt'],cwd=tar)
   proof=json.load(open(tar/'proof.json'));assert proof['producer_run']==authority['run'] and proof['producer_sha']==authority['sha'] and proof['scene']==sk and proof['variant']==v
   imgs=json.load(open(tar/'picture-frames.json'));frames.extend(q['source_ordinal'] for q in imgs);expected.extend(q['rgb_sha256'] for q in imgs);dirs.append((tar,len(imgs)));sources.append({'scene':sk,'artifact':artifact,'actual_producer':authority,'range':proof['source_0based_inclusive'],'source_proof_sha':h(tar/'proof.json'),'previously_verified_frames_reused':proof['prior_verified_reuse_count']})
 assert frames==list(range(2924));delivery=T/'program';delivery.mkdir();rgbdir=T/'lossless';rgbdir.mkdir()
 for patt,outfile in [('*_RGB.mkv',rgbdir/f'TALL_V{v}_TRUE1080p60_RGB_LOSSLESS.mkv'),('*_SILENT_1080p60.mp4',delivery/f'TALL_V{v}_TRUE1080p60_SILENT.mp4')]:
  ed=T/f'{outfile.suffix[1:]}.ffconcat';lines=['ffconcat version 1.0']
  for fld,n in dirs:
   ff=list(fld.glob(patt));assert len(ff)==1;lines+=[f"file '{ff[0]}'",'duration %.9f'%(n/60)]
  ed.write_text('\n'.join(lines)+'\n');args=['ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',str(ed),'-map','0:v','-an','-c:v','copy']
  if outfile.suffix=='.mp4':args+=['-video_track_timescale','60000','-movflags','+faststart']
  go(args+[str(outfile)]);p=fpscheck(outfile,2924)
  if outfile.suffix=='.mkv':assert fq(['ffmpeg','-nostdin','-v','error','-i',str(outfile)])==expected
  else:go(['ffmpeg','-nostdin','-v','error','-i',str(outfile),'-f','null','-'])
  (outfile.parent/'sha256.txt').write_text(h(outfile)+'  '+outfile.name+'\n')
 audit={'variant':v,'scope':'Actual authored native-rendered 1080p60 candidate, soundless, not artistically signed off or approved for publication','source_exact_coverage':[0,2923],'decoded_frames':2924,'seconds':2924/60,'lossless_all_RGB_hashes_checked':True,'verified_program_sources':sources,'run':run,'commit':os.environ['GITHUB_SHA']};(delivery/'proof.json').write_text(json.dumps(audit,indent=1));(rgbdir/'per_frame_RGB_sha256.json').write_text(json.dumps(expected));print('COMPLETE_NATIVE_PROGRAM',v,2924)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='chunk':chunk(int(sys.argv[2]))
 elif sys.argv[1]=='assemble':assemble()
