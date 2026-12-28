from location_views import *
from landmarks import home,light_set,populate
from score_story import meal
import hashlib
verify(CAST)
props.materials()
setup(720)
root=Path('proof');root.mkdir(exist_ok=True)
records=[]
def pair(code,place,view):
    camera(*view)
    actors=[t for _,_,_,t,k,_ in queue if k==3]
    assert actors and all(t.startswith('face') for t in actors)
    saved=queue.copy()
    mapped=sorted({t for _,_,_,t,_,_ in saved if t in e.pbr_maps})
    assert mapped
    for mode in ['day','night']:
        queue[:]=saved
        count=light_set(place,mode)
        im=Image.fromarray(render(water_height=-1.225 if place=='town' else None))
        key=code+'-'+mode+'.jpg'
        assert im.size==(720,1280) and np.std(im)>10
        im.save(root/key,quality=95,subsampling=0)
        records.append(dict(file=key,lights=count,mapped=mapped,faces=actors,eye=e.eye.tolist(),mean=round(float(np.mean(im)),1)))
    assert records[-1]['mean']<records[-2]['mean']
for code,view in zip(['01','02','03'],views):
    queue.extend(scene);populate()
    pair(code,'town',view)
sets.home('living')
home.actor('left','jax','happy',seat=True,look=14)
home.actor('right','ben','smile',seat=True,look=-17,held='notebook',side=1,raiseby=.6)
from props_cc import place
box(T(5.25,1.09,1.16),2,2.18,2,'fff0dc','oak',2)
place('desk_lamp_arm_01',T(5.25,2.19,1.16)@Y(-90),2.4)
pair('04','living',((0,4,-1.1),11.25,-13,8,0,.89))
sets.home('dine');meal(45,False)
home.actor('dining_left','dad','smile',seat=True,look=13)
home.actor('dining_middle','jax','wow',seat=True,look=25)
home.actor('dining_right','mom','happy',seat=True,gesture=.42,look=-9)
pair('05','dining',((0,4,.62),12.55,10,9,0,.88))
assert len(records)==10
(root/'metrics.json').write_text(json.dumps(records,indent=2))
sheet=Image.new('RGB',(1080,960),'#122133')
for i,r in enumerate(records):
    with Image.open(root/r['file']) as im:
        sheet.paste(im.resize((216,384),Image.Resampling.LANCZOS),(216*(i//2),64+433*(i%2)))
    ImageDraw.Draw(sheet).text((216*(i//2)+8,33+433*(i%2)),r['file'][:-4],font=font(19),fill='#ffeec4')
sheet.save(root/'preview.jpg',quality=95)
(root/'summary.txt').write_text('\n'.join(f"{r['file']} • {len(r['mapped'])} mapped • {r['lights']} local lights • mean {r['mean']}" for r in records))
