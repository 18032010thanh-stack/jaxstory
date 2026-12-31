'''Optional after raw upload readback. No final/aggregate authorization.'''
import hashlib,json,os,sys,re,subprocess
from pathlib import Path
raw,meta,out=map(Path,sys.argv[1:]);A=Path(os.environ['A2_PHONE_OFFICIAL_FORK_PATH']).resolve();assert A.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve());sys.path.insert(0,str(A));import v1
p=meta/'r15-phone-raw-receipt-manifest.json';m=json.loads(p.read_text());assert m['resolution']==[432,768] and m['full_ordinals']==[0,146] and m['fps']=='30/1'
parts=m['raw_packets']; assert [x['ordinals']for x in parts]==[[0,36],[37,73],[74,110],[111,146]]
S={};
for row in parts:
 folder=raw/f'motion-raw-{row["packet"]}'
 for k,r in row['files'].items():
  n=int(k);(a,z)=row['ordinals'];assert a<=n<=z and n not in S
  f=folder/r['path'];assert f.is_relative_to(folder) and f.is_file() and v1.digest(f)==r['file_sha256'];S[n]=f
assert set(S)==set(range(147))
recs=[]
for x in ('META_ID','B1_ID','B2_ID','B3_ID','B4_ID'):
 i=int(os.environ[x]);r=json.loads(subprocess.check_output(['gh','api',f'repos/18032010thanh-stack/jaxstory/actions/artifacts/{i}'],timeout=15));
 assert r['workflow_run']['id']==int(os.environ['GITHUB_RUN_ID']) and r['workflow_run']['head_sha']==os.environ['GITHUB_SHA'] and r['id']==i and not r['expired'] and re.fullmatch(r'sha256:[0-9a-f]{64}',r['digest']);recs.append([r['name'],i,r['size_in_bytes'],r['digest']])
assert [r[0]for r in recs]==['ep02-r15-phone-exact-raw-receipts']+[f'ep02-r15-phone-raw-block-{i}'for i in range(1,5)]
out.mkdir(); movie=out/'EP02_S01_R15_PHONE_MUTE_PREVIEW_ONLY.mp4'
with (raw/'optional-encode-private.log').open('wb') as log:v1.encode_picture([S[n]for n in range(147)],movie,log)
size=v1.probe_video(movie);assert size=={'size':[432,768],'frames':147,'fps':'30/1'}
a=v1.cmd_json(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=codec_type','-of','json',str(movie)]);assert not a['streams']
(out/'manifest.json').write_text(json.dumps({'stage':'PHONE_MUTE_PREVIEW_ONLY_NOT_STAGE_LOCK_OR_FINAL','uploaded_raw_provider_artifacts_before_encode':recs,'raw_manifest_sha256':v1.digest(p),'sha256':v1.digest(movie),'decoded_picture_hash':v1.decoded_hash(movie),**size},indent=2)+'\n')
print('Actual GitHub 4.9-second, all147 frame phone preview, mute, no security/visual/stage lock or final claim.')
