import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import validate_visual as v


class Gate(unittest.TestCase):
    def test_catalog(self):
        for name in ('house', 'dinner-v1', 'dinner-v2', 'pilot'):
            v.check(name, 'preview')

    def test_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(v, 'ROOT', Path(tmp)):
            base = Path(tmp)/'VISUAL_REVIEW'
            (base/'plans').mkdir(parents=True)
            for n, c in [('ref','olive'), ('shot','pink')]:
                im=Image.new('RGB',(128,72),c)
                im.putpixel((4,4),(0,0,0))
                im.save(Path(tmp)/(n+'.png'))
            rules = [dict(domain=d,id=d,example='ref.png',**{k:'Detailed test case' for k in ['cause','fix','prevent']}) for d in v.DOMAINS]
            (base/'KNOWN_FAILURES.json').write_text(json.dumps(rules))
            plan = dict(video='film.mp4',domains=['motion'],risks={'motion':'Check the hold'},inputs=['code'],frames={'shot':'ref.png'})
            (base/'plans/test.json').write_text(json.dumps(plan))
            code = Path(tmp)/'code'
            code.write_text('before')
            v.compare('test',tmp)
            history = base/'REVIEW_HISTORY.json'
            history.write_text('[]')
            with self.assertRaises(ValueError):
                v.check('test','render')
            row = dict(plan='test',decision='pass',seen=True,blockers=[],reviewer='test',
                       notes={'shot':'Test observation'},checks=plan['risks'],folder='.',
                       evidence=v.evidence('test','.')[1])
            history.write_text(json.dumps([row]))
            v.check('test','render')
            video = Path(tmp)/'film.mp4'
            video.write_bytes(b'preview')
            reviewed = dict(row,final_seen=True,playback='Checked motion test',
                            video_sha256=hashlib.sha256(video.read_bytes()).hexdigest())
            history.write_text(json.dumps([row,reviewed]))
            v.check('test','deliver')
            video.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                v.check('test','deliver')
            for bad in [dict(seen=False),dict(notes={}),dict(blockers=['eyes']),dict(evidence='wrong')]:
                history.write_text(json.dumps([row,dict(row,**bad)]))
                with self.assertRaises(ValueError):
                    v.check('test','render')
            history.write_text(json.dumps([row]))
            code.write_text('after')
            with self.assertRaises(ValueError):
                v.check('test','render')
            code.write_text('before')
            pair = Path(tmp)/'shot-pair.png'
            Image.new('RGB',(256,72),'red').save(pair)
            with self.assertRaises(ValueError):
                v.evidence('test','.')
            pair.unlink()
            with self.assertRaises(ValueError):
                v.check('test','render')


if __name__ == '__main__':
    unittest.main()
