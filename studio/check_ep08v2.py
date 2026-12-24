import sys,json
from pathlib import Path
from check_pass import verify
from episodes import ep08v2_clock as clock
verify(sys.argv[1],clock,'ep08v2',[(251,'starV'),(320,'starV'),(495,'starV'),(504,'saveV'),
                                  (547,'saveV'),(618,'puffV'),(1033,'starV')])
r=json.loads((Path(sys.argv[1])/'routes.json').read_text())
assert r['seat']==618 and r['first_million']==804 and r['contact']==547
assert r['pillow']['619'][1]<r['pillow']['625'][1]
