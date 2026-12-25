"""Reusable fixed layouts. No episode player, performer calls, camera or frame export."""
from importlib import import_module


def backdrop(study):
    """Queue a set in the current drawing context. The caller owns actors and camera."""
    if study not in {f'S{i:02}' for i in range(1, 16)}:
        raise ValueError('Expected S01 through S15')
    group = 1 + (int(study[1:])-1)//5
    s = import_module(f'.AI{group}.{study}.scene', __package__)
    if group == 1:
        # S02 has an empty workshop between its two visits.
        draw, frame = {'S01': ('foyer', 361), 'S02': ('workshop', 600),
                       'S03': ('trackside', 0), 'S04': ('booth', 0),
                       'S05': ('counter', 0)}[study]
        getattr(s, draw)(frame)
    elif group == 2:
        g = s.Stage(None, {})
        if study == 'S06':
            s.gallery(g, 0, dict(timer=0, exposure=False))
        elif study == 'S07':
            s.field(g, 0)
        elif study == 'S08':
            s.hall(g, 0)
        elif study == 'S09':
            s.booth(g, 300, dict(angle=0, lit=False, seconds=10, mats=[]))
        else:
            s.hall(g, 0, dict(act='empty', chairs=0, hour=2))
    else:
        g = s.Set(0)
        if study == 'S11':
            s.room(g, '78b4e1', '28609a', 'cfab77')
            for z in (-5, -2, 2, 5):
                g.box((0, .01, z), 25, .012, .064, s.MILK)
            g.ring(s.T(0, .02, 0), 4.2, .031, s.TEAL, 50)
            s.hoop(g)
        elif study == 'S12':
            s.workshop(g)
            s.bench(g, .96, 2.7, 0, 5.94, 2.9, s.TEAL)
            g.box((5.77, 1.44, 1), 2.36, 2.88, 3, s.TEAL, 'cabinet')
            g.box((5.77, 2.98, 1), 2.46, .2, 3.1, s.MILK)
        elif study == 'S13':
            s.room(g, '393550', '211f37', '58536c')
            g.box((0, 11.64, -1), 43, .22, 29, '292841')
            g.box((6, .011, 1), 12, .02, 15, 'bdaca0')
            s.studio_layout(g)
            s.yard_layout(g)
        elif study == 'S14':
            g.race = g.overhead = True
            s.workshop(g)
            s.course(g)
        else:
            s.stall(g, s.inventory(0))
        if g.people:
            raise ValueError('Unexpected actors in '+study)
        g.emit(None)
