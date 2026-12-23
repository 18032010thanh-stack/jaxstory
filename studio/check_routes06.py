from episodes.ep06 import *
flight_path=np.array([flight(f) for f in range(21,48)])
assert np.allclose(flight_path[0],toss(21)[2]) and abs(flight_path[-1][0])<.001
assert np.all(np.diff(flight_path[:,1],2)<0)
assert abs(flight_path[-1][1]-(3.03+1.5+2.18))<.02
assert np.linalg.norm(point(share_pose(802)[2],-.49,-1,.49)-point(share_phone(),.394,-.842,.054))<.001
Path('../out/routes.json').write_text(json.dumps(dict(launch=21,apex=int(flight_path[:,1].argmax())+21,landing=47,
    share=302,triple=[500,518,536],first_million=next(i for i in range(REVEAL,446) if screens(i)[0]>1000000)),indent=2))
