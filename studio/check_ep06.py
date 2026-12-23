from episodes import ep06_clock as clock
from check_short import verify
from pathlib import Path
import sys
verify(Path(sys.argv[1]),clock,[(21,'flip'),(47,'splat'),(302,'tap_1'),(500,'splat'),(518,'splat'),(536,'splat')])
