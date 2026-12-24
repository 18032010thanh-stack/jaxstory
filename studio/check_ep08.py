import sys,json
from pathlib import Path
from check_pass import verify
from episodes import ep08_clock as clock
verify(sys.argv[1],clock,'ep08',[(10,'parcel8'),(207,'plate8'),(329,'biscuit8'),(438,'biscuit8'),
                                  (512,'biscuit8'),(572,'plate8'),(898,'biscuit8'),(1000,'biscuit8')])
root=Path(sys.argv[1])
routes=json.loads((root/'routes.json').read_text())
assert routes['plate']['572'][1]<routes['plate']['557'][1]<routes['plate']['612'][1]
assert routes['first_million']<880 and clock.screens(clock.REVEAL)[0]>100000
assert len(routes['bites'])==3 and routes['split'][0]<.06 and routes['split'][1]>1
