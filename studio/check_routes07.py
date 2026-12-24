"""Check the drop, the shared axis, the plate and the count on the actual clock."""
from episodes.ep07 import *

def verify():
    ys=[float(drop(f)[1,3]) for f in range(18)]
    assert min(ys)>=1.45499 and ys.index(min(ys))==12
    assert abs(ys[-1]-1.455)<1.e-5
    assert 1.78+1.29*slide(496)<2+2.79/2
    assert slide(476)==0 and slide(496)==1
    assert screens(785)[1]==99 and screens(REVEAL-1)[1]==99
    assert screens(855)[0]>1000000
    report=dict(seat_impact=12,book_height=ys,plate_center_z=[1.78+1.29*slide(f) for f in range(475,500)],
                million_frame=next(f for f in range(REVEAL,END) if screens(f)[0]>1000000))
    Path('../out/routes.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
