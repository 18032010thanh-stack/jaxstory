"""Check EP04 V3 contacts against the transforms used in the shot."""
from episodes.ep04_montage import *

def verify():
    record={}
    for f in (14,994):
        x,z=club_pos(f,-1)
        palm=point(controls(f,T(x,3.018,z)@Y(180)),0,-1,-.49)
        gap=np.linalg.norm(palm-[POST,2.785-.084*press(f),3.78])
        assert gap<.015 and (gate_degrees(f)>80 if f==14 else gate_degrees(f)<.001)
        record['switch_'+str(f)]=float(gap)
    crossing=[f for f in range(999,END) if abs(hero_z(f)-2.68)<1.4]
    assert crossing and all(gate_degrees(f)>79 for f in crossing)
    record['crossing']=crossing
    for s in [-1,1]:
        path=np.array([club_pos(f,s) for f in range(999,END)])
        assert np.max(np.linalg.norm(np.diff(path,axis=0),axis=1))<.13
        assert all(abs(club_pos(f,s)[0])>=3.8 for f in range(999,END) if abs(hero_z(f)-club_pos(f,s)[1])<1.8)
    m=T(0,3.04,0)
    lip=point(m,0,1.256,.62)
    lemon=point(lemon_pose(253,m)[1],0,.235,0)
    record['lemon_gap']=float(np.linalg.norm(lemon-lip))
    assert record['lemon_gap']<.02
    record['scoop_centers_to_lips']=[]
    for f,y in [(370,1.97),(377,1.56),(384,1.16)]:
        gap=np.linalg.norm(point(cone_pose(f,m)[1],0,y,0)-lip)
        assert gap<.36
        record['scoop_centers_to_lips'].append(float(gap))
    floor=min(point(can_pose(f,m)[1],.393,-.614,0)[1] for f in range(455,RETURN))
    assert 2.52<floor<2.55
    record['can_clearance']=float(floor-2.52)
    _,can,_,amount,kick=can_pose(510,m)
    tab=point(np.linalg.inv(opening_hand(m,amount,kick))@can,.11,.62,0)
    assert abs(tab[0])<.49 and abs(tab[2])<.49 and abs(tab[1]+1)<.025
    record['tab_in_palm']=tab.tolist()
    q,_,_,support,free=watch_pose()
    assert abs(point(support,.49,-1,0)[0]+.52)<.02
    assert point(np.linalg.inv(q)@free,0,-1,0)[2]>.5
    assert swelling(265)==swelling(329)==0 and swelling(284)>=20
    record['sour_peak']=max(swelling(f) for f in range(264,329))
    Path('../out/routes.json').write_text(json.dumps(record))
if __name__=='__main__':verify()
