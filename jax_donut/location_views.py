"""Vietnamese V3. Static story beats and clean location plates only."""
from benmay import *
import props_cc as props
from cast_profile import CAST,verify
import town3 as film, locks3 as locks, score_sets as sets, feature_stage as stage3, takes, json
from atlas import window,room as newroom,shelves,table
from diem_assets import kit,sofa,rug
def locations(plate):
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
