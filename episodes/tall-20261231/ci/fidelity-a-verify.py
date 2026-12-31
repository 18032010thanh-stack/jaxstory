import hashlib,json,os,subprocess as sp
from fractions import Fraction
from pathlib import Path as P
D=P(os.environ['FIDELITY_D']);src=D/'A1i-full-scene-15hz';out=P(os.environ['RUNNER_TEMP'])/'fidelity-a-deliver';out.mkdir()
j=json.load(open(src/'picture-receipts.json'));assert len(j)==96 and [x['source_ordinal']for x in j]==list(range(0,383,4))
for i,x in enumerate(j):assert hashlib.sha256((src/'pictures'/f'{i:04d}.png').read_bytes()).hexdigest()==x['sha256']
assert all(x['actual_render_s']>0 for x in j);o=out/'TALL_R12_A1_TRUE_LOGICAL_SCENE_15Hz_SILENT.mp4'
sp.run(['ffmpeg','-nostdin','-v','error','-framerate','15','-i',str(src/'pictures/%04d.png'),'-an','-c:v','libx264','-threads','4','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(o)],check=True)
s=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','stream=width,height,time_base,avg_frame_rate:frame=best_effort_timestamp','-of','json',str(o)]));v=s['streams'][0];assert(v['width'],v['height'],v['avg_frame_rate'])==(216,384,'15/1');assert [Fraction(v['time_base'])*int(q['best_effort_timestamp'])for q in s['frames']]==[Fraction(i,15)for i in range(96)]
digest=hashlib.sha256(o.read_bytes()).hexdigest();(out/'proof.json').write_text(json.dumps({'scope':'True independently sampled logical scene A1, no duplicate frames to fake native 60, silent review not approved final','run':os.environ['GITHUB_RUN_ID'],'sha':os.environ['GITHUB_SHA'],'source_ordinals':[0,382],'sampled_source_ordinals':[x['source_ordinal']for x in j],'actual_n':96,'resolution':[216,384],'sample_hz':15,'picture_sha256':digest,'render_seconds_sum':sum(x['actual_render_s']for x in j),'upstream_procedure':'original studio pinned generation, exact source hair, original locked body hierarchy retained; reference footage and audio never enter runner','picturereceipts':j},indent=1));(out/'sha256.txt').write_text(digest+'  '+o.name+'\n')
