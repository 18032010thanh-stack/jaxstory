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
