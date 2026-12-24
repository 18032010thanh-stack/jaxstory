"""Extract reusable R6 tracks from the two locked sources and draw previews on Actions."""
import inspect
import json
from contextlib import ExitStack
from unittest.mock import patch
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import story, stage, engine
from episodes import ep02
from library import actions, poses
from library.party_room import hat

# Source interval [start, stop), review frame, actor and a shared floor anchor.
# The striker and the falling actor intentionally have the same origin and clock.
TRACKS = [
 ('lower_head',1,102,138,124,'j',(0,.99,.09),'Seated, head down. Align the chair with the seat.'),
 ('cry_at_desk',1,138,177,159,'j',(0,.99,.09),'Face close-up. Tears begin under both eyes.'),
 ('slump_over_desk',1,177,213,198,'j',(0,.99,.09),'Lean into the desk. Match desk height before reuse.'),
 ('fall_back',1,985,1024,1005,'b',(0,0,-.53),'Keep the landing area clear behind the feet.'),
 ('turn_and_stumble',1,1024,1087,1052,'a',(0,0,-2.69),'Turn and pitch forward. Leave space ahead.'),
 ('fold_arms_wink',1,1123,1168,1164,'j',(0,0,-2.32),'Cross the sleeves at chest level, then wink.'),
 ('party_countdown',2,0,90,63,'j',(-.08,.04,.64),'Keep the hat below the score. Lower arms before impact.'),
 ('shoulder_strike',2,90,133,94,'b',(0,.04,0),'Pair with fall_and_drop_hat. Left hand hits at local frame 4.'),
 ('fall_and_drop_hat',2,90,133,101,'j',(0,.04,0),'Strike at 4, lose the hat, land seated. Keep the hat clear of the face.'),
 ('sit_in_disbelief',2,133,162,145,'j',(-1.24,.04,1.23),'Look up from a seated landing. Hat on the floor.'),
 ('laugh_at_rival',2,162,191,180,'a',(2.04,.04,0),'Laugh with alternating arm swings.'),
 ('show_subscriber_count',2,191,218,211,'b',(0,.04,0),'Raise both arms. The case stays below the mouth.'),
 ('cancel_subscription',2,244,271,258,'b',(0,.04,0),'Right hand at the glass. Count goes from nine to eight.'),
 ('cry_on_floor',2,296,328,311,'j',(-1.24,.04,1.23),'Seated with tears and raised arms.'),
 ('run_to_help',2,328,375,351,'n',(-2.12,.04,.78),'Anchor at the finish line. Left approach.'),
 ('run_from_right',2,328,375,353,'k',(2.12,.04,.78),'Anchor at the finish line. Right approach.'),
 ('stand_up',2,410,453,437,'j',(0,.04,.69),'Rise from sitting and look between friends.'),
 ('surprised_turn',2,518,540,530,'j',(0,.04,.67),'Look both ways before smiling.'),
 ('press_subscribe',2,540,560,551,'n',(0,.04,0),'Touch the right edge of the button at frame 11.'),
 ('reach_ten',2,560,580,571,'k',(0,.04,0),'Second press. Counter reaches ten on contact.'),
 ('hold_loading_phone',2,580,660,614,'j',(0,.04,.76),'Phone runs from zero to 99 percent. Match the TV.'),
 ('jump_with_phone',2,660,686,675,'j',(0,.04,.76),'Show the result on the first frame. Keep the screen legible.'),
 ('shocked_reaction',2,686,710,693,'a',(2.04,.04,0),'Wide eyes, raised arms and recoil.'),
 ('kneel_and_bow',2,710,743,723,'b',(-2.13,.04,4.35),'Rear view. Knees on the floor. Pair with opposite_bow.'),
 ('opposite_bow',2,710,743,714,'a',(2.13,.04,4.35),'Rear view. Opposite phase of kneel_and_bow.'),
 ('party_victory',2,710,743,725,'j',(0,.04,.94),'Celebrate with a wink and the recovered hat.'),
]


def capture(episode, f, who, anchor):
    scene = story if episode == 1 else ep02
    origin = stage.T(*(-np.asarray(anchor)))
    record = {'props':[]}
    def local(mat):
        return (origin @ mat).tolist()
    def actor(*args, **kwargs):
        params = dict(inspect.signature(stage.actor).bind(*args, **kwargs).arguments)
        if params.pop('who') == who:
            assert 'm' not in record
            params['m'] = local(params['m'])
            if 'arm_pose' in params:
                params['arm_pose'] = {str(k):local(v) for k,v in params['arm_pose'].items()}
            if 'kneel' in params:
                params['kneel'] = local(params['kneel'])
            record.update(params)
        return stage.actor(*args, **kwargs)
    def phone(m,n=0,name='Jax',mode='stats',w=.98):
        if episode == 2:
            record['props'].append(dict(kind='phone',m=local(m),n=n,name=name,mode=mode,w=w))
    def cone(m):
        if who == 'j':
            record['props'].append(dict(kind='hat',m=local(m)))
    def skip(*args, **kwargs):
        pass
    with ExitStack() as stack:
        for mod in (scene, actions):
            for key, fn in [('actor',actor),('phone',phone),('hat',cone),('render',skip),
                            ('board',skip),('room_set',skip),('school',skip)]:
                if hasattr(mod,key):
                    stack.enter_context(patch.object(mod,key,fn))
        scene.frame(f)
    engine.queue.clear()
    assert 'm' in record, (episode,f,who)
    return record


def preview(name, frame):
    stage.box(stage.T(0,-.105,0),36,.2,36,'cedfec')
    poses.play(name, frame/30)
    x = 3.0 if name == 'shoulder_strike' else -.55 if name=='fall_and_drop_hat' else 0
    if name in ('lower_head','cry_at_desk','slump_over_desk'):
        stage.box(stage.T(0,.36,-.15),2.20,.16,1.7,'3887a7')
        stage.box(stage.T(0,.14,-.15),1.35,.4,1.25,'2e5375')
    stage.camera((x,2.79,0),6.7,28 if name=='fall_back' else 0,19 if name=='fall_back' else 7)
    return Image.fromarray(stage.render()).crop((0,48,252,400))


def build():
    stage.setup(252)
    actions.portrait_icons()
    poses.BASE.mkdir(exist_ok=True)
    sheet = Image.new('RGB',(6*252,5*395),'#142136')
    pen = ImageDraw.Draw(sheet)
    for i,(name,ep,start,end,key,who,anchor,notes) in enumerate(TRACKS):
        frames = [capture(ep,f,who,anchor) for f in range(start,end)]
        data = dict(actor=who,episode=f'EP{ep:02}',fps=30,start=start,key=key,notes=notes,frames=frames)
        path = poses.BASE / (name+'.json')
        path.write_text(json.dumps(data,allow_nan=False,separators=(',',':'),default=float)+'\n')
        for j in range(len(frames)):
            assert poses.sample(name,j/30) == json.loads(json.dumps(frames[j],default=float)), (name,j)
        times = list(range(0,len(frames),3))
        imgs = [preview(name,j) for j in times]
        imgs[0].save(path.with_suffix('.webp'),save_all=True,append_images=imgs[1:],loop=0,quality=82,
                     duration=[100]*(len(times)-1)+[round((len(frames)-times[-1])*1000/30)+300])
        x,y=(i%6)*252,(i//6)*395
        sheet.paste(preview(name,key-start),(x,y))
        pen.text((x+126,y+372),name,font=stage.font(15),fill='white',anchor='mm')
        for code in poses.CAST:
            poses.play(name,(key-start)/30,stage.T(3,0,-2),who=code)
            engine.queue.clear()
        print(name,len(frames),flush=True)
    for col,title,left,right,f,spread in [
        (2,'Impact and recoil','shoulder_strike','fall_and_drop_hat',7,0),
        (4,'Alternating apology','kneel_and_bow','opposite_bow',6,2.1)
    ]:
        stage.setup(504)
        stage.box(stage.T(0,-.105,0),36,.2,36,'cedfec')
        poses.play(left,f/30,stage.T(-spread,0,0))
        poses.play(right,f/30,stage.T(spread,0,0))
        stage.camera((1.27 if col==2 else 0,2.97 if col==2 else 1.95,.8),10.9,0,9 if col==2 else 29)
        pair = Image.fromarray(stage.render()).crop((0,272,504,624))
        sheet.paste(pair,(col*252,4*395))
        pen.text((col*252+252,4*395+372),title,font=stage.font(16),fill='white',anchor='mm')
    sheet.save(poses.BASE/'poses.jpg',quality=91)


if __name__ == '__main__':
    build()
