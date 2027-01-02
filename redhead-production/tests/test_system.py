"""Non-rendering regression checks for planning, motion lookup and handoff."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

HOME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HOME/'tools'))
from motion import find
from plan import json_file, prepare, sha, stamp, subtitles, validate


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.plan=json_file(HOME/'episodes/der-lautlose-snack/plan.json')

    def rejected(self, change, pattern):
        data=copy.deepcopy(self.plan)
        change(data)
        with self.assertRaisesRegex(ValueError,pattern):
            validate(data)

    def test_demo(self):
        self.assertEqual(validate(self.plan)['frames'],990)
        self.assertIn('00:00:15,933',subtitles(self.plan))
        self.assertEqual(stamp(990),'00:00:33,000')

    def test_gap_or_missing_payoff(self):
        self.rejected(lambda p:p['scenes'][1].update(frames=[266,625]),'non-contiguous')
        self.rejected(lambda p:p['scenes'][0]['beats'][0].update(mute_read=''),'mute_read')
        self.rejected(lambda p:p['scenes'].pop(),'timeline does not cover')

    def test_wrong_role_action_or_locale(self):
        self.rejected(lambda p:p['cast'].update(redhead='Lead'),'Redhead')
        self.rejected(lambda p:p['scenes'][0]['motions'][0].update(file='999-fake.blend'),'donor')
        self.rejected(lambda p:p.update(locale='vi-VN'),'Swiss')
        self.rejected(lambda p:p['scenes'][0]['dialogue'][0].update(text='weiß'),'de-CH')

    def test_native_hash_and_approval(self):
        with tempfile.TemporaryDirectory() as loc:
            root=Path(loc)
            blend=root/'s01.blend'
            blend.write_bytes(b'test fixture for route validation only')
            s=self.plan['scenes'][0]
            s.update(native={'file':blend.name,'sha256':sha(blend)},probes=[{'kind':'visible'}])
            plan=root/'plan.json'
            plan.write_text(json.dumps(self.plan))
            self.assertEqual(prepare(plan,'s01',root,'preview')[-1],blend)
            with self.assertRaisesRegex(ValueError,'independent review'):
                prepare(plan,'s01',root,'master')
            blend.write_bytes(b'different bytes')
            with self.assertRaisesRegex(ValueError,'SHA mismatch'):
                prepare(plan,'s01',root,'preview')

    def test_catalog(self):
        actions=json_file(HOME/'motion-catalog.json')
        self.assertEqual(len(actions),106)
        self.assertEqual(find(actions,'di khom')[0]['file'],'003-crouch-walk.blend')


if __name__=='__main__':
    unittest.main()
