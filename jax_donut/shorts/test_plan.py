import json
from pathlib import Path
import unittest
from .plan import validate, locate, sample_frames


class TestPlan(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(Path(__file__).with_name('example.json').read_text())
        self.a, self.b = self.plan['shots']

    def test_cut(self):
        self.assertEqual(validate(self.plan), ['ben', 'jax'])
        self.assertEqual(locate(self.plan, 44), (self.a,44))
        self.assertEqual(locate(self.plan, 45), (self.b,0))
        self.assertTrue({0,22,44,45,67,89,13,18,61} <= set(sample_frames(self.plan)))
        with self.assertRaises(ValueError):
            locate(self.plan,90)

    def test_bad_input(self):
        for key, value in [('start',44),('end',89),('cut_on_word','Ben#1'),
                           ('lines',['Một.', 'Hai.']), ('lines',['Một. Hai.']),
                           ('set','unknown'),('cast',{})]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(dict(self.plan,shots=[self.a,dict(self.b,**{key:value})]))

    def test_boundary(self):
        self.a['camera'][-1][0] = 45
        with self.assertRaises(ValueError):
            validate(self.plan)

    def test_actor(self):
        for cue in [[45,'turn','Thinking',10],[10,'turn','Thinking',360],
                    [15,'turn','smile',15],[16,'missing','Sad',1]]:
            self.a['cast']['jax']['cues'][1] = cue
            with self.subTest(cue=cue), self.assertRaises(ValueError):
                validate(self.plan)

    def test_rescue(self):
        del self.a['cast']
        self.a['rescue_at'] = 162
        self.assertEqual(validate(self.plan),['ben','dad','jax'])
        self.assertIn(33,sample_frames(self.plan))
        self.a['rescue_at'] = 256
        with self.assertRaises(ValueError):
            validate(self.plan)
