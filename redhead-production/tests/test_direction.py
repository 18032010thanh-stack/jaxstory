import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'episodes/der-lautlose-snack')]
from direct_s01 import design
from plan import validate


class DirectionTests(unittest.TestCase):
    def setUp(self):
        self.plan=design()
        self.scene=self.plan['scenes'][0]

    def test_three_shots(self):
        self.assertEqual([s['frames'] for s in self.scene['direction']['shots']],[[0,68],[68,128],[128,265]])
        self.assertTrue(self.plan['render_hold'])

    def test_missing_effects(self):
        self.plan['sound']['effects']=self.plan['sound']['effects'][:4]
        with self.assertRaisesRegex(ValueError,'five'):
            validate(self.plan)

    def test_wrong_face(self):
        self.scene['expressions'][0]['misc']=777
        with self.assertRaisesRegex(ValueError,'Misc'):
            validate(self.plan)

    def test_missing_evidence(self):
        self.scene['probes']=[p for p in self.scene['probes'] if p.get('role')!='reveal']
        with self.assertRaisesRegex(ValueError,'focus'):
            validate(self.plan)

    def test_rule_removed(self):
        self.scene['direction']['beats'][0]['lessons']=[]
        with self.assertRaisesRegex(ValueError,'lesson'):
            validate(self.plan)

    def test_broken_shot(self):
        self.scene['direction']['shots'][1]['frames'][0]+=1
        with self.assertRaisesRegex(ValueError,'contiguous'):
            validate(self.plan)
