"""Check the approved shot ledger and, when supplied, the finished MP4."""
import json
import re
import subprocess
import sys
from pathlib import Path

from story import CUTS, FPS

document=Path(__file__).with_name('approved-timeline.md').read_text()
rows=re.findall(r'/ F(\d+)–(\d+) \|',document)
assert len(rows)==18
assert [tuple(map(int,p)) for p in rows]==list(zip(CUTS,CUTS[1:]))
assert FPS==30 and CUTS[-1]==1004
print('18 approved shots, 1004 frames at 30 fps')

if len(sys.argv)>1:
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',sys.argv[1]]))
    vid=next(x for x in info['streams'] if x['codec_type']=='video')
    aud=next(x for x in info['streams'] if x['codec_type']=='audio')
    assert (vid['width'],vid['height'],vid['codec_name'])==(1080,1920,'h264')
    assert vid['r_frame_rate']=='30/1'
    assert int(vid['nb_frames'])==1004
    assert abs(float(vid['duration'])-1004/30)<.0001
    assert (aud['codec_name'],aud['sample_rate'])==('aac','48000')
    assert aud['channels']==2 and abs(float(aud['duration'])-1004/30)<.08
    print('MP4 verified: 1080×1920, exactly 1004 video frames, AAC stereo 48 kHz')
