from episodes import ep07_clock as clock
from check_short import verify
from pathlib import Path
import sys
hits=[(27,'thump'),(467,'tap_2'),(660,'drum72'),(661,'pop'),(665,'wobble')]
hits.extend((f,'drum108' if side<0 else 'tin') for f,side in clock.NOTES)
verify(Path(sys.argv[1]),clock,hits)
