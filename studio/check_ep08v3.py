"""Check contact cues, episode-specific recordings and the single ring."""
from check_pass import verify
from episodes import ep08v3_clock as clock
from pathlib import Path
import json,sys

verify(sys.argv[1],clock,'ep08v3',[(32,'flap'),(300,'flap'),(406,'snack'),(622,'flap'),(944,'sleigh')])
report=json.loads((Path(sys.argv[1])/'audio.json').read_text())
assert [c['frame'] for c in report['cues'] if c['clip']=='sleigh']==[944]
recordings={c['source_sha256'] for c in report['cues'] if c.get('source_episode')=='ep08v3'}
assert len(recordings)==5
