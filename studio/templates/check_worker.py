"""Smoke test real template playback at new offsets on the GitHub EGL worker."""
import numpy as np
import story
import render03v2 as module
module.setup(1080)
module.portrait_icons()
shots=story.compile_story(['subscribe_loading','subscriber_goal','live_reveal'])['shots']
for shot,offset in zip(shots,(56,20,2)):
    frame=shot['frames'][0]+offset
    original=shot['source_frame']+offset
    actual=story.sample(shot,frame)
    expected=module.finish(module.frame(original),original)
    assert np.array_equal(actual,expected),shot['template']
    print(shot['template'],frame,original,'matches the original picture')

import render04
shot=story.compile_story(['ep04_sour_face'])['shots'][0]
actual=story.sample(shot,21)
expected=render04.finish(render04.frame(285),285)
assert np.array_equal(actual,expected)
print('ep04_sour_face at frame 21 matches frame 285')

shot['parameters']['zoom']=1.08
assert not np.array_equal(story.sample(shot,21),expected)
assert np.array_equal(render04.finish(render04.frame(285),285),expected)
print('Montage camera responds to a shot edit and resets immediately')
