import json
import math
from pathlib import Path
import unittest

from jax_donut.cast_profile import EXPRESSIONS, verify
from .motion import CLIPS, cup_offsets, interpolate, sample


class JaxMotion(unittest.TestCase):
    def test_avatar_and_approved_durations(self):
        verify(['jax'])
        plan = Path(__file__).resolve().parents[3]/'ben-may-film/fullhd-plan.json'
        scenes = json.loads(plan.read_text())['scenes']
        for clip, i in [('pen',18), ('noodles',21), ('essay',29), ('fish',45), ('turn',52)]:
            row = scenes[i-1]
            self.assertEqual(row['end']-row['start'], CLIPS[clip][0])

    def test_continuous_channels(self):
        keys = ((0, 1), (10, 9), (30, 3))
        self.assertEqual([interpolate(n,keys) for n in (-1,0,5,10,20,31)], [1,1,5,9,6,3])
        self.assertAlmostEqual(interpolate(2.5,keys), 2.25)
        self.assertEqual(interpolate(5,[(0,170),(10,-170)],angle=True),180)
        for bad in ([],[(0,0),(0,5)],[(2,0),(1,5)],[(0,float('nan'))]):
            with self.assertRaises(ValueError):
                interpolate(0,bad)

    def test_finite_cues_and_cuts(self):
        for name,(length,_) in CLIPS.items():
            for f in range(length):
                row = sample(name,f)
                if name=='essay' and 16<=f<70:
                    self.assertIsNone(row)
                    continue
                self.assertIn(row.pop('moods'),EXPRESSIONS)
                self.assertTrue(all(math.isfinite(v) for v in row.values()))
            for f in (-1,length):
                with self.assertRaises(ValueError):
                    sample(name,f)

    def test_gestures_and_faces(self):
        self.assertAlmostEqual(sample('pen',24)['raiseby'],.685)
        self.assertEqual([sample('pen',f)['moods'] for f in range(109)],
                         ['smile cool wink'.split()[int(f/109*3)] for f in range(109)])
        self.assertEqual(sample('noodles',51)['moods'],'wow')
        self.assertEqual(sample('essay',70)['moods'],'wow')
        self.assertEqual(sample('fish',88)['moods'],'happy')
        self.assertEqual(sample('turn',81.5)['angle'],-22)
        self.assertEqual(sample('turn',110)['moods'],'sad')

    def test_cup(self):
        self.assertEqual(cup_offsets(166),(0,0))
        self.assertEqual(cup_offsets(173)[1],14)
        self.assertEqual(cup_offsets(176)[0],-6)
        self.assertEqual(cup_offsets(185),(-12,28))
