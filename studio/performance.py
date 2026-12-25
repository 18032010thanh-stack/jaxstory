"""Direction evidence from rendered poses. Pure Python, without GL or video decoding."""
from math import atan2, degrees, hypot, isfinite
import re

CODES = ('BUG_053','BUG_054','BUG_055')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def plan(brief, selected):
    shots = {s['name']:s for s in brief['shots']}
    for code in CODES:
        require(brief['prevention'].get(code,{}).get('shot') in selected, 'Cover '+code+' in preview')
    p = brief.get('performance', {})
    for key in ('walk','turn','pair','camera'):
        names = p.get(key, [])
        require(isinstance(names,list) and names and all(n in selected and n in shots and
                len(shots[n]['contacts']) >= 2 for n in names), 'Sample the '+key+' in critical shots')
    require(all(isinstance(p.get(k),str) and p[k].strip() for k in ('traveler','partner'))
            and p['traveler'] != p['partner'], 'Identify the two performers')
    return p


def findings(notes):
    observations = set()
    for code in CODES:
        m = re.search(r'\b'+code+r'\b(.*?)(?=\bBUG_\d+\b|$)',notes or '',re.S)
        require(m and len(m[1].split())>=5,'Give a specific normal-speed observation for '+code)
        observations.add(m[1].strip().lower())
    require(len(observations)==3,'Review body, limbs and camera separately')


def angle(a,b):
    return abs((a-b+180)%360-180)


def verify(p,spec,rows,required):
    # camera yaw/elevation, worst limb error, checked bones and cast.
    # Per actor: body yaw, absolute face yaw, root X/Z, leg swing.
    for f in required:
        r=rows.get(str(f))
        require(isinstance(r,list) and len(r)==5,'Missing pose evidence at '+str(f))
        yaw,elev,err,count,cast=r
        require(all(isfinite(v) for v in r[:4]) and 0<=err<=.001 and
                count>=4*len(cast),'Changed limb length or missing bones at '+str(f))
        require(all(len(v)==5 and all(isfinite(x) for x in v) for v in cast.values()),'Invalid pose')
    def samples(key):
        for name in p[key]:
            a,b=spec['scenes'][name]['frames']
            yield [rows[str(f)] for f in range(a,b) if str(f) in rows]
    def path(shot):
        return [r[4][p['traveler']] for r in shot if p['traveler'] in r[4]]
    def span(values):
        return max((angle(x,y) for x in values for y in values),default=0)
    turn=max(span([x[0] for x in path(s)]) for s in samples('turn'))
    require(turn>=40,'Turn the torso toward the cue')
    walked=False
    for s in samples('walk'):
        v=path(s)
        if v and hypot(v[0][2]-v[-1][2],v[0][3]-v[-1][3])>.5 and span([x[4] for x in v])>=18:
            walked=True
    require(walked,'Show travel with leg action')
    def facing(a,b):
        target=degrees(atan2(b[2]-a[2],b[3]-a[3]))
        return angle(a[0],target)<68 and angle(a[1],target)<35
    mutual=0
    for s in samples('pair'):
        for *_,cast in s:
            a,b=(cast.get(p[k]) for k in ('traveler','partner'))
            if a and b and facing(a,b) and facing(b,a):
                mutual+=1
    require(mutual>=2,'Check both body headings and eye lines toward the partner')
    sweep=max(max(span([r[0] for r in s]),span([r[1] for r in s])) for s in samples('camera'))
    require(sweep>=15,'Zoom alone cannot change the point of view')
    return dict(samples=len(required),turn=round(turn,2),camera_arc=round(sweep,2),
                mutual=mutual,max_error=max(rows[str(f)][2] for f in required))
