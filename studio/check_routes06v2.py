"""Check the two wrist anchors and the approach to both crossings."""
from episodes.ep06v2 import *
samples={}
for t,who in [(445,'j'),(494,'j'),(622,'n'),(658,'n'),(766,'n')]:
    m,h,p=held(t,who)
    assert np.linalg.norm(point(h,0,-.815,.24)-p)<1e-5
    assert abs(p[2])<.18 and 2.5<p[0]<2.83 and 2.84<p[1]<3.76
    samples[t]=p.round(3).tolist()
assert np.linalg.norm(pick(332)[2]-RIM)<.78
assert abs(-9.89+.081*99+.00012*99**2+.61)<.14
assert abs(-1.58+4.66*phase(767,749,803)+.61)<.25
Path('../out/routes.json').write_text(json.dumps(dict(grip=samples,pickup_gap=float(np.linalg.norm(pick(332)[2]-RIM)),
    crossings=[495,767],first_million=next(i for i in range(REVEAL,END) if screens(i)[0]>1000000)),indent=2))
