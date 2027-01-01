import bpy as b,os
from pathlib import Path
s=b.context.scene
print('PART',Path(b.data.filepath).stem)
print('IMAGES',[im.name for im in b.data.images if im.users and not any(k in im.name.lower() for k in ('misc','arm','leg','torso','face','shirt','hair','render result','viewer node'))][:48])
print('SIGNS',[(o.name,o.type) for o in s.objects if any(t in o.name.lower() for t in ('pd_clock','placard','sign','board','numeral','choose','dial','dad audition','poster','clock','sharp'))][:42])
lead=s.objects.get('Lead')
if lead:
    print('HEADS',[(o.name,o.parent.name) for o in lead.children_recursive if 'head' in o.name.lower() and o.type=='MESH'][:14])
roles=[o for o in s.objects if o.get('story_role_id') and o.type=='EMPTY' and s.objects.get(o.name+' Left Leg')]
for o in roles:
    track=[]
    for f in range(s.frame_start,s.frame_end+1,4):
        s.frame_set(f)
        track.append(tuple(round(x,3) for x in o.matrix_world.translation))
    if len(set(track))>2:print('WALK',o.name,s.frame_start,s.frame_end,track[0],track[-1],len(set(track)),[round(max(t)-min(t),3) for t in zip(*track)])
