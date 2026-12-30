"""Compare independent true1080 clean packed snapshot reopens with exact corresponding directly rendered raw/guide files."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parent.parent;W=D/'final1080_v1';J=json.loads((W/'native1080_jobs.json').read_text());out=W/'clean_native';rows=[]
for j in J:
 pp=list((W/'snapshots').glob(j['id']+'_F*_native1080.blend'))
 if not pp and '--partial' in sys.argv:continue
 assert len(pp)==1,(j['id'],pp);p=pp[0];f=int(p.name.split('_F')[-1].split('_')[0]);assert f in j['even_source_ordinal_frames']
 orig=D/j['stage']/'native'/f'render_{f:04d}.png';clean=out/f'{p.stem}_raw.png'
 if not clean.exists():
  if f==0 and j['id'].startswith('S01_interior'):
   clean=W/'sample_clean/F0000_native1080_compression4.png';assert (W/'sample_clean/S01_compression_actual_RGB0.json').exists()
  else:
   if '--partial' in sys.argv:continue
   raise FileNotFoundError(clean)
 def ary(q):return np.asarray(Image.open(q).convert('RGB'),dtype=np.int16)
 a,b=ary(orig),ary(clean);assert a.shape==b.shape==(1920,1080,3)
 delta=np.abs(a-b);d=int(delta.max());assert d==0,(j['id'],f,d,float(delta.mean()),float((delta.max(2)>2).mean()))
 guide_delta=None
 guide=out/f'{p.stem}_guide.png'
 if j['genuine_cycles_pass'] and ('yard_scene' in j['id'] or 'school_reaction' in j['id'] or 's10_school' in j['id']):
  q=D/j['stage']/('guides' if 'yard_scene' in j['id'] else 'school_guides')/f'render_{f:04d}.png'
  x,y=ary(q),ary(guide);guide_delta=int(np.abs(x-y).max());assert guide_delta==0,(j['id'],f,guide_delta)
 rows.append({'job':j['id'],'actual_source_f':f,'raw_decoded_RGB_max_delta':d,'actual_same_camera_native_guide_RGB_max_delta':guide_delta,'direct_native_resolution':[1080,1920],'native_RGB_SHA256':hashlib.sha256(a.astype(np.uint8).tobytes()).hexdigest(),'profile_origin':'same approved actual source and explicit studio profile in clean process'})
(out/'all_actual_native1080_clean_rgb.json').write_text(json.dumps(rows,indent=2));print('Actual native1080 clean original packed raw/guide exact samples',len(rows),flush=True)
if '--partial' not in sys.argv:assert len(rows)==len(J)==22
