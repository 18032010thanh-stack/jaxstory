"""GitHub Actions only. Render a compact index of independently staged assets."""
import json
from pathlib import Path
import engine
from engine import T,Y,S,setup,render,Image,ImageDraw,box,camera,np
from art import font
from library import tabletop,materials,awards,access,furnishings as props,home
from library.party_room import goal
from library.actions import portrait_icons
from episodes import ep04,ep03v2
from PIL import ImageOps

OUT=Path('../out/kit')
OUT.mkdir(parents=True,exist_ok=True)
setup(360)
portrait_icons()
tiles=[]
def sample(name,at=(0,0,0),width=4,yaw=14,elev=8):
    camera(at,width,yaw,elev,0,.7)
    im=Image.fromarray(render()).crop((0,140,360,500))
    assert np.array(im).std()>8,name
    im.save(OUT/(name+'.jpg'),quality=91)
    tile=ImageOps.expand(im.resize((224,224)),(2,2,2,32),'#162039')
    ImageDraw.Draw(tile).text((114,241),name.replace('_',' '),font=font(12),anchor='mm',fill='white')
    tiles.append(tile)

for n in awards.TIERS:
    awards.award(T(),n)
    sample('award_'+str(n))
for n in [10,100,2500,100000000]:
    goal(0,n)
    sample('goal_'+str(n),(0,11.48,-3.88),9,0,0)
for obj,y,w in [(props.sofa,1.78,9),(props.floor_lamp,3,8),(props.bookcase,4,10),
                (props.gift,.7,2.6),(props.plant,1.35,4),(props.rug,0,17),(props.console,1.4,11)]:
    if obj==props.gift:obj(T(0,.56,0),'ee4848')
    elif obj==props.console:obj(T(0,0,3.51))
    else:obj(T())
    sample(obj.__name__,(0,y,0),w,22,33 if obj==props.rug else 12)
access.barrier(T(),0)
sample('club_gate',(0,1.65,2.68),10)
tabletop.tripod(T(2.39,-2.52,-3.33))
sample('tripod',(0,1,0),3.2,160)
tabletop.cone(T())
sample('triple_cone',(0,1.2,0),3.1)
for p in sorted(tabletop.ASSETS.glob('*/*.glb')):
    b=p.read_bytes()
    doc=json.loads(b[20:20+int.from_bytes(b[12:16],'little')])
    positions=[doc['accessors'][item['attributes']['POSITION']] for item in doc['meshes'][0]['primitives']]
    low=np.min([v['min'] for v in positions],axis=0)
    high=np.max([v['max'] for v in positions],axis=0)
    tabletop.prop(p.stem,S(2/max(high-low))@T(*(-(low+high)/2)))
    sample(p.stem.replace('-','_'),width=3,yaw=38,elev=29)
for key in materials.SWATCHES:
    materials.paint('box',Y(-34)@S(1.37,1.37,1.37),key)
    materials.paint('ball',T(.61,-.36,1.16)@S(.92),key)
    sample('mat_'+key,width=3.5,elev=18)
# Stage the sofa in two coordinate systems. Check the original transform still occurs.
props.sofa(T(-10.86,0,4.41)@Y(90))
expected=list(engine.queue)
engine.queue.clear()
home.interior(0)
assert any(engine.queue[i:i+len(expected)]==expected for i in range(len(engine.queue)))
engine.queue.clear()
setup(1080)
portrait_icons()
for episode,frames in [(ep03v2,[0,102,286]),(ep04,[14,36,168,285,379,510,704,994])]:
    for f in frames:
        im=episode.frame(f)
        assert im.shape==(1920,1080,3) and im.std()>12
sheet=Image.new('RGB',(6*228,258*((len(tiles)+5)//6)),'#162039')
for j,t in enumerate(tiles):sheet.paste(t,(228*(j%6),258*(j//6)))
sheet.save(OUT/'contact.jpg',quality=94)
print('Checked',len(tiles),'library samples, original sofa placement and 11 episode frames')

# The archived review is an 8-column grid of frame numbers from the same run.
history=Path('../studio/history/ep04_v31')
picks=json.loads((history/'timing.json').read_text())['review_frames']
shots=json.loads(Path('../studio/episodes/ep04.scenes.json').read_text())['scenes']
with Image.open(history/'review.jpg') as sheet:
    assert sheet.size==(8*216,384*((len(picks)+7)//8))
    for name,shot in shots.items():
        i=picks.index(sum(shot['frames'])//2)
        x,y=216*(i%8),384*(i//8)
        tile=sheet.crop((x,y,x+216,y+384))
        tile.save(OUT/('scene_ep04_'+name+'.jpg'),quality=94)
print('Indexed',len(shots),'midpoints from the approved EP04 sheet')
