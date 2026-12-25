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

# Archived EP02 uses the top band. New episodes follow the lower placement tested below.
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

from episodes import ep03
import render03
for f in range(ep03.LOAD,1062):
    with patch.object(ep03,'board') as tv,patch.object(actions,'phone') as mobile, \
         patch.object(ep03,'render',skip),patch.object(ep03,'room_set',skip):
        ep03.frame(f)
        engine.queue.clear()
        tv.assert_called_once()
        mobile.assert_called_once()
        _,count,_,progress,_,goal=tv.call_args.args
        _,n,name,mode=mobile.call_args.args
        assert goal==100 and name=='Jax'
        if f<ep03.REVEAL:
            expected=poses.sample('hold_loading_phone',(f-ep03.LOAD)/30)['props'][0]['n']
            assert count==100 and progress==n==expected and mode=='live_load',f
        else:
            assert progress is None and count==n==1000000 and mode=='live_result',f
for f in range(ep03.CLICK,ep03.REVEAL):
    with patch.object(render03,'stamp',wraps=render03.stamp) as draw:
        buf=render03.finish(np.zeros((1920,1080,3),dtype='uint8'),f)
        draw.assert_called_once()
        assert draw.call_args.args[1] is render03.cta[0]
        assert not np.any(buf[245:]),f
with patch.object(render03,'stamp') as draw:
    render03.finish(np.zeros((1920,1080,3),dtype='uint8'),ep03.REVEAL)
    draw.assert_not_called()
print('EP03 matched both screens across 118 frames and cleared the prompt on reveal.')

# Verify travel across the door plane even when a shot changes mid-stride.
from library import street
from contextlib import ExitStack
positions={k:{} for k in ('a','b','c')}
def record_guest(code,x,z,*args):
    if code in positions:positions[code][frame_no]=np.array([x,z])
def record_rival(code,transform,*args,**kwargs):
    if code in positions:positions[code][frame_no]=transform[[0,2],3].copy()
with ExitStack() as stack:
    for name in ('facade','city','foyer','room_set','board','play','hat','popper','phone','camera','render'):
        stack.enter_context(patch.object(street,name,skip))
    stack.enter_context(patch.object(street,'walk',record_guest))
    stack.enter_context(patch.object(street,'actor',record_rival))
    for frame_no in range(379,591):
        street.through_door(frame_no)
for code,points in positions.items():
    assert len(points)==(181 if code=='c' else 160)
    for f,xy in points.items():
        if f-1 in points:
            assert np.linalg.norm(xy-points[f-1]) < .55,(code,f)
        if abs(xy[1]-5.06)<.35:
            assert 8.00<=xy[0]<=13.00,(code,f,xy)
    if code=='c':
        assert points[430][1]>9 and points[462][1]>9 and points[540][1]>9 and points[590][1]<0
    else:
        assert points[431][1]<0 and points[490][1]<5 and points[510][1]>8
print('Both rivals went out to the porch before Ace walked inside.')

from library.subscribe import bottom_prompt
canvas = np.zeros((1920,1080,3),dtype=np.uint8)
for index in range(884,929):
    canvas.fill(0)
    bottom_prompt(canvas,index,885,928)
    assert not canvas[:1150].any()
    assert bool(canvas[1250:1480].any()) == (885 <= index < 928)
    if 891 <= index < 928:
        assert tuple(canvas[1290,475]) == (245,27,49)
        assert canvas[1330:1490,690:825].max() == 255
print('Verified lower Subscribe button, cursor and reveal timing.')

# Rapid CTA for delegated cuts. The plate under the button must stay clean.
for index in range(878,909):
    canvas.fill(0)
    bottom_prompt(canvas,index,879,908,rapid=True)
    assert not canvas[:1150].any() and not canvas[1510:].any()
    assert bool(canvas[1250:1480].any())==(879<=index<908)
    if 879<=index<908:
        assert tuple(canvas[1290,475])==(245,27,49)
        assert canvas[1330:1490,690:825].max()==255
print('Verified all 29 rapid CTA frames and clean footer.')

# The shared legacy helpers must draw the same AI1 look as direct calls in new work.
from library.jax20 import actor as current_actor
from library.jax20.AI1.cast.actors import SKINS
from library.jax20.sets import backdrop

garment_keys = {'ai1_'+name for name in SKINS.values()}
stage.select_cast('jax20_ai1')
try:
    for role, garment in SKINS.items():
        engine.queue.clear()
        root = stage.T(0,3,0)
        stage.actor(role, root, sit=False)
        assert sum(item[3]=='ai1_'+garment for item in engine.queue)==5, role
        expected = list(engine.queue)
        engine.queue.clear()
        current_actor(role, root, sit=False)
        assert engine.queue == expected
    for who in ('a','b'):
        engine.queue.clear()
        with patch.object(actions,'phone'):
            actions.raise_phone(who, root, 0, 10000)
        assert sum(item[3]=='ai1_'+SKINS[who] for item in engine.queue)==5
    for who in ('j','d'):
        engine.queue.clear()
        current_actor(who, root, sit=False)
        assert not any(item[3] in garment_keys for item in engine.queue)
    for i in range(1,16):
        engine.queue.clear()
        engine.camera((0,3,0),11,4,6)
        original_vp = engine.VP.copy()
        with patch('library.jax20.actor',side_effect=AssertionError('Actor inside static set')):
            backdrop(f'S{i:02}')
        assert engine.queue and np.array_equal(engine.VP,original_vp), i
        textures = {item[3] for item in engine.queue}
        assert not textures & garment_keys and not any(str(key).startswith('face') for key in textures), (i, textures)
finally:
    stage.select_cast(None)
    engine.queue.clear()
stage.actor('a',root,sit=False)
assert not any(item[3]=='ai1_mimi' for item in engine.queue)
engine.queue.clear()
print('Verified AI1 wardrobe, legacy isolation, phone helper and all 15 static set queues.')
