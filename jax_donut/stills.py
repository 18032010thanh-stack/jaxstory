"""Vietnamese V3. Static story beats and clean location plates only."""
from benmay import *
from shorts import r6
from cast_profile import CAST,verify
import town3 as film, locks3 as locks, score_sets as sets, feature_stage as stage3, takes, json
from atlas import window,room as newroom,shelves,table
from diem_assets import kit,sofa,rug
verify(CAST)
setup(720)
faces=dict(smile=0,happy=2,wow=17,laugh=3,cry=24,yum=5,cool=8,wink=4,panic=19,sad=23,shut=26)
def still(path):
    for i,(va,m,c,t,k,cast) in enumerate(queue):
        if k==3:
            queue[i]=(va,m,c,r6.hd(faces[t[4:]]),k,cast)
    im=Image.fromarray(render(water_height=-1.225 if any(row[4]==-4 for row in queue) else None))
    assert im.size==(720,1280) and np.std(im)>9,path
    im.save(path,quality=95,subsampling=0)
    return im.resize((144,256),Image.Resampling.LANCZOS)
def grid(rows,key):
    for j in range(0,len(rows),24):
        part=rows[j:j+24]
        page=Image.new('RGB',(864,276*((len(part)+5)//6)),'#142638')
        for n,(caption,image) in enumerate(part):
            x,y=n%6*144,n//6*276
            page.paste(image,(x,y));ImageDraw.Draw(page).text((x+4,y+257),caption,font=font(11),fill='white')
        page.save(out/f'{key}-{1+j//24}.jpg',quality=94)
samples=[0,9,24,39,47,66,89,121,150,198,244,273,331,357,407,451,462,503,555,635,658,684,723,766,809,833,859,904,934,956,1017,1067,1095,1138,1163,1209,1252]
samples += [1302,1397,1440,1501,1539,1569,1654,1681,1735,1786,1860,1957,1993,2013,2030,2107,2167,2208,2256,2313,2366,2427,2459,2526,2575,2633,2687,2734,2770,2839,2884,2936,2967,3019,3038,3094,3137,3226,3265,3311,3372,3485]
samples += [3564,3624,3653,3706,3739,3818,3867,3911,3947,3983,4054,4106,4162,4236,4273,4301,4387,4434,4485,4541,4587,4612,4644,4719,4779,4821,4868,4902,4935,4959,5009,5060,5073,5097,5117,5138,5164,5179,5225,5252,5289,5310,5324,5365]
samples=sorted(set(samples+[1040,983,139,288,738,1112,1482,3086,3186,3578,129,187,276,621,733,777,1024,1031,1260,1349,1413,1540,1901,2201,2292,2601,2806,3031,3129,3449,3781,4088,4318,4581,5023,5154,5218,5347]))
cuts=sorted(locks.START+locks.EXTRA)
assert all(any(a<=f<b for f in samples) for a,b in zip(cuts,cuts[1:]))
shots=[]; index=[]
for f in samples:
    j,u=locks.segment(f)
    film.scene(f)
    if f in (733,738):
        camera((0,3.73,.7),6.2,-13,16,lens=.71)
    if f==983:
        camera((1.63,4.27,0),8.1,6,10,lens=.78)
    if f==3739:
        camera((.14,3.95,-1.43),8.96,-4,6,lens=.84)
    if f==3564 or f==3578:
        camera((0,3.51,-.2),7.4,-9,-1,lens=.7)
    name=f'{j+1:02}-{f:04}'
    print('shot',name,flush=True)
    shots.append((name,still(out/(name+'.jpg'))))
    index.append(dict(scene=j+1,frame=f,file=name+'.jpg',eye=e.eye.tolist()))
grid(shots,'sheet')
(out/'shots.json').write_text(json.dumps(index,indent=1))
plates=[]
def plate(title,view):
    camera(*view)
    key=f'P{len(plates)+1:02}'
    plates.append((key+' '+title,still(out/(key+'.jpg'))))
for title,v in zip(['Toàn cảnh','Phố chợ','Bến thuyền'],views):
    queue.extend(scene);plate(title,v)
for title,kind in [('Rau quả','veg'),('Phở bò','pho'),('Trà sữa','tea'),('Bánh mì','bread')]:
    if kind!="pho":sets.outlet(kind)
    if kind!='pho':film.counter()
    else:
        takes.pho(0,plate=True)
    plate(title,((0,4.2,0),13,8,7,0,.84))
for title,kind in [('Phòng khách','living'),('Nhà hàng','rest'),('Tiệm tóc','hair'),('Bàn học','study'),('Phòng ăn','dine'),('Lớp bổ túc','class')]:
    sets.home(kind)
    if kind in ('rest','dine'):film.meal(6 if kind=='rest' else 45,False)
    if kind=='class':desk(0,2)
    plate(title,((0,4,0),13,-11,9,0,.92))
sets.campus(False);plate('Trung tâm',((0,6,-4),20,5,6,0,.9))
film.doorway();plate('Cửa nhà',((0,4,0),11,-12,5,0,.93))
stage3.bathroom();plate('Phòng tắm',((0,4,0),9,-10,6,0,.89))
film.bed_set()
film.duck(T(-.63,2.16,-1.57))
plate('Phòng ngủ',((0,3,-1.5),11,-14,13,0,.89))
film.night_street()
plate('Đường đêm',((0,4,-6),14,-4,6,0,.88))
takes.dish_set();plate('Bếp nhà hàng',((0,3.61,1.5),12,0,10,0,.85))
grid(plates,'places')
(out/'places.json').write_text(json.dumps([k for k,_ in plates],ensure_ascii=False))
