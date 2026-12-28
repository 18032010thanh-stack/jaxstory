from location_views import *
from landmarks import home,light_set,populate
from score_story import meal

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
    mapped=sorted({e.material_key(t,k) for _,_,_,t,k,_ in saved if e.material_key(t,k) in e.pbr_maps})
    if place=='town':
        assert all(any(t.startswith('fleet-'+r+'-') for t in mapped) for r in ['taxi','truck','scooter','boat'])
    else:
        for r in (['side_table_01'] if place=='living' else ['painted_wooden_table','painted_wooden_chair_01']):
            assert any(t.startswith('cc-'+r) for t in mapped)
    assert mapped
    for mode in ['day','night']:
        queue[:]=saved
        count=light_set(place,mode)
        im=Image.fromarray(render(water_height=-1.225 if place=='town' else None))
        occupancy=[]
        if count:
            shadow=e.atlas_depth
            w,h=shadow.size
            size=w//12
            depth=np.frombuffer(shadow.depth.read(),np.float32).reshape(h,w)
            occupancy=[int(np.count_nonzero(depth[(i//2)*size:(i//2+1)*size,(i%2)*6*size:(i%2+1)*6*size]<.99999)) for i in range(count)]
            assert min(occupancy)>0,occupancy
        key=code+'-'+mode+'.jpg'
        assert im.size==(720,1280) and np.std(im)>10
        im.save(root/key,quality=95,subsampling=0)
        records.append(dict(file=key,shadow_pixels=occupancy,lights=count,mapped=mapped,faces=actors,eye=e.eye.tolist(),mean=round(float(np.mean(im)),1)))
    assert records[-1]['mean']<records[-2]['mean']
for code,view in zip(['01','02','03'],views):
    queue.extend(scene);populate()
    pair(code,'town',view)
sets.home('living')
home.actor('left','jax','happy',gesture=.45,look=12)
home.actor('right','ben','smile',look=-12,held='notebook',side=-1,raiseby=.91)
props.place('side_table_01',T(5.25,0,1.16),height=2.18)
home.prop('reading_lamp','desk_lamp_arm_01',height=2.4)
pair('04','living',((0,3.9,.55),11.73,-8,7,0,.82))
sets.home('dine');meal(45,False)
home.actor('dining_left','dad','smile',seat=True,look=13)
home.actor('dining_middle','jax','wow',seat=True,look=25)
home.actor('dining_right','mom','happy',seat=True,gesture=.42,look=-9)
pair('05','dining',((0,4,.45),11.58,7,11,0,.80))
assert len(records)==10
(root/'metrics.json').write_text(json.dumps(records,indent=2))
sheet=Image.new('RGB',(1080,960),'#122133')
for i,r in enumerate(records):
    with Image.open(root/r['file']) as im:
        sheet.paste(im.resize((216,384),Image.Resampling.LANCZOS),(216*(i//2),64+433*(i%2)))
    ImageDraw.Draw(sheet).text((216*(i//2)+8,33+433*(i%2)),r['file'][:-4],font=font(19),fill='#ffeec4')
sheet.save(root/'preview.jpg',quality=95)
(root/'summary.txt').write_text('\n'.join(f"{r['file']} • {len(r['mapped'])} mapped • {r['lights']} local lights • mean {r['mean']}" for r in records))
