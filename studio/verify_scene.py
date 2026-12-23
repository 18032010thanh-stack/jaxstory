"""Run on Actions with EGL. Exercise the production functions without rendering the film."""
from unittest.mock import patch
from pathlib import Path
import json
import numpy as np
import engine, stage
from library import actions, poses
from episodes import ep02
import render
from build_motion import TRACKS,capture

stage.setup(144)
actions.portrait_icons()
for name,ep,start,end,key,who,anchor,notes in TRACKS:
    for f in {start,key,end-1}:
        track=poses.sample(name,(f-start)/30)
        current=capture(ep,f,who,anchor)
        assert track==json.loads(json.dumps(current,default=float)),(name,f)
    for code in poses.CAST:
        poses.play(name,(key-start)/30,stage.T(1,0,-2),who=code)
        engine.queue.clear()

def skip(*args,**kw):
    pass

for f in range(580,686):
    with patch.object(ep02,'board') as tv,patch.object(actions,'phone') as mobile, \
         patch.object(ep02,'render',skip),patch.object(ep02,'room_set',skip):
        ep02.frame(f)
        engine.queue.clear()
        tv.assert_called_once()
        mobile.assert_called_once()
        _,count,_,progress,_=tv.call_args.args
        _,n,_,mode=mobile.call_args.args
        if f<660:
            expected=poses.sample('hold_loading_phone',(f-580)/30)['props'][0]['n']
            assert progress==n==expected and mode=='live_load',f
        else:
            assert progress is None and count==n==1000000 and mode=='live_result',f

# Keep the pointer and prompt in the top band, away from either screen.
for f in range(617,660):
    with patch.object(render,'stamp',wraps=render.stamp) as draw:
        buf=render.finish(np.zeros((1920,1080,3),dtype='uint8'),f)
        draw.assert_called_once()
        assert draw.call_args.args[1] is render.cta[0]
        assert not np.any(buf[245:]),f
with patch.object(render,'stamp') as draw:
    render.finish(np.zeros((1920,1080,3),dtype='uint8'),660)
    draw.assert_not_called()
print('Matched source poses, all five rigs, 106 dual-screen frames, and the entire prompt window.')
