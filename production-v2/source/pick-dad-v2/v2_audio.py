"""Original Pick Dad V2 score + synchronized Foley. Uses V1 approved original
procedural sound workflow. No waveform/track/reference import. Publish this code,
generated original WAVs and cue notes only; separately analyze private source."""
from pathlib import Path
import os,sys,math,re,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
root=D.parent/'hydrated'/'production-assets'/'source'/'pick-dad-audio-original'
out=D.parent/'work'/'audio';out.mkdir(parents=True,exist_ok=True)
p=json.loads((D/'edit_plan.json').read_text()); dur=p['duration_s'];N=p['frame_count']*1600
raw=json.loads((root/'PICK_DAD_AUDIO_CUE_MAP.json').read_text())['picture_anchors']
source_indices=np.array([r['src'] for r in p['frames']])
v2=[]
for r in raw:
 # nearest causal visible image; render QA should verify exact contacts
 f=int(np.argmin(np.abs(r['source_native_f']-source_indices)))
 r=dict(r,old_ref_native_frame=r['source_native_f'],source_native_f=f*2,time_seconds=f/30,target_output_frame=f)
 v2.append(r)
for f,desc in [(408,'Clock insert: bell-tiny second tick on prolonged late proof'),(1073,'Physical Polaroid paper edge rustle on reveal'),(1370,'Nokia real grip reposition during keypad insert'),(2202,'Lipstick compositional soft handling'),(2244,'Lipstick contact ending soft brush')]:
 k=int(np.argmin(abs(source_indices-f))); v2.append(dict(source_native_f=k*2,target_output_frame=k,old_ref_native_frame=f,time_seconds=k/30,kind='Foley',action=desc))
v2.sort(key=lambda x:x['target_output_frame'])
cues=out/'V2_CUE_MAP.json'
cues.write_text(json.dumps({'status':'retimed from genuine Blender action anchors; actual mux verification is separate; not a source-audio transcription','picture_anchors':v2},indent=2)+'\n')
os.environ['PICK_DAD_AUDIO_CUES']=str(cues);os.environ['PICK_DAD_AUDIO_OUT']=str(out)
source=(root/'create_pick_dad_score_foley.py').read_text()
source=re.sub(r'37\.8\b',str(dur),source)
source=source.replace('37.53',str(dur-.27)).replace('37.55',str(dur-.25)).replace('37.76',str(dur-.04))
source=source.replace('6042268','6712440').replace('beat=60/146','beat=60/142').replace('146 BPM','142 BPM')
source=source.replace("['original algorithm']", "['original algorithm']")
source=source.replace("for lo,hi,a in [(0,.85,.68),(1.18,1.55,.72),(6.36,7.18,.72),(9.48,10.48,.66),(14.95,15.75,.70),(18.5,19.05,.80),(23.90,24.60,.74),(34.0,34.85,.76),(35.45,37.45,.73)]:",f"for lo,hi,a in {[(0,1.14,.65),(.1,.2,.60)] + [(max(0,float(np.argmin(abs(source_indices-x)))/30-.07),float(np.argmin(abs(source_indices-y)))/30+.12,a) for x,y,a in [(67,85,.66),(383,422,.56),(552,615,.66),(1048,1115,.62),(1332,1379,.58),(1948,2067,.72),(2160,2258,.62)]]}:")
code=compile(source,str(root/'create_pick_dad_score_foley.py'),'exec'); obj={'__file__':str(root/'create_pick_dad_score_foley.py'),'__name__':'__main__'}
exec(code,obj)
assert obj['N']==N,(obj['N'],N)
# Each designed clip is isolated and named for reuse. Not extracted copyrighted music.
from scipy.io import wavfile
kit=out/'AUDIO_LIBRARY_ORIGINAL';kit.mkdir(exist_ok=True)
mapping={
 'wood_gavel_modal':('wood_gavel','Judge gavel hardwood contact'),
 'oak_step_short':('wood_step','short oak-floor step'),
 'wood_hinge_mini':('creak','soft wooden hatch hinge'),
 'wood_panel_hit':('wood_step','short closure or foot support'),
 'paper_swipe':('paper','Polaroid/report-card edge rustle'),
 'juice_sip':('sip','gentle dry straw sip'),
 'juice_splash':('splash','brief face reaction splash'),
 'tiny_click':('small_click','small prop, key or clock tick'),
 'fast_air_swish':('whoosh','air movement/camera motion abstraction'),
 'comedy_dry_pop':('soft_pop','dry acoustic comedy accent'),
 'comic_shimmer':('shimmer','glint on head or futuristic handset'),
 'soft_comic_flash':('neutral_pulse','organic neutral final optical punctuation')
}
manifest=[]
for i,(name,(f,desc)) in enumerate(mapping.items()):
 obj['rng']=np.random.default_rng(6712440+i)
 data=obj[f](); path=kit/(name+'.wav');wavfile.write(path,48000,(np.clip(data*.78,-.999,.999)*32767).astype(np.int16))
 manifest.append({'file':path.name,'category':desc,'sample_rate':48000,'channels':1,'samples':len(data),'source':'original deterministic synthesis, no recorded source material','sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest()})
(kit/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Reusable original clips',len(manifest),'duration',dur, 'out',out)
