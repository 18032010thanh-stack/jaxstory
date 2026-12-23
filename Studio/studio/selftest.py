"""Lightweight checks for names, IDs, source links, timing and audio cues."""
import ast,json,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import catalog
from history.timing import estimate
root=Path(__file__).resolve().parent
def constants(src):
 values={}
 for s in ast.parse(src.read_text()).body:
  if not isinstance(s,ast.Assign):continue
  key=s.targets[0].id
  if isinstance(s.value,ast.List):values[key]=[values[t.id] if isinstance(t,ast.Name) else ast.literal_eval(t) for t in s.value.elts]
  else:values[key]=ast.literal_eval(s.value)
 return values
catalog.validate()
with TemporaryDirectory() as d:
 with patch.object(catalog,'CAT',Path(d)):
  catalog.add('actions','tap','studio/library/actions.py','tap_channel','EP02',[551],'Tap the button')
  uid=catalog.lookup('tap')[1]['id']
  with patch.object(sys,'argv',['catalog.py','rename','tap','press']):
   catalog.main()
  assert all(catalog.lookup(key)[1]['id']==uid for key in [uid,'tap','press'])
ep=json.loads((root/'episodes/ep02.json').read_text())
src=constants(root/'episodes/ep02.py')
assert ep['reference_frames']+ep['new_opening_frames']==src['END']==ep['frame_count']==743
assert sorted(set(src['CUTS']))==src['CUTS']
assert len(src['LABELS'])==len(src['CUTS'])-1
assert src['CUTS'][1]==90 and src['CUTS'][-1]==743
assert len(src['BELLS'])==9 and src['BELLS'][-1]<90
assert min(10,sum(r['status']=='success' and r['mode']=='full' for r in json.loads((root/'history/runs.json').read_text())))==estimate(743)['sample_size']
if len(sys.argv)>1:
 audio=json.loads((Path(sys.argv[1])/'audio.json').read_text())
 assert [c['frame'] for c in audio['cues'] if c['clip'].startswith('ding_')][:9]==src['BELLS']
 assert audio['music_start_frame']+next(c['frame'] for c in audio['cues'] if c['clip']=='reveal')==928
 bridge=[(c['frame'],c['clip']) for c in audio['cues'] if 617<=c['frame']<=660]
 assert bridge==[(617,'click_run'),(660,'reveal'),(660,'ding_2093')],bridge
 assert audio['music_speed']==.82 and audio['clip_count']==65
 print('Verified audio cue sheet and approved stem alignment.')
print('Studio checks passed.')
