import sys
from episodes import ep11v3_clock as clock
from check_pass import verify
if __name__=='__main__':
    verify(sys.argv[1],clock,'ep11v3',[(11,'heel'),(31,'cloth'),(103,'arch'),(154,'fold'),(276,'schoolbell'),(316,'foot')],pov=True)
