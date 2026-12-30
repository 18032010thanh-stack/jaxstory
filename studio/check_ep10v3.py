import sys
from episodes import ep10v3_clock as clock
from check_pass import verify
if __name__=='__main__':
    verify(sys.argv[1],clock,'ep10v3',[(64,"freeze"),(86,"zip"),(137,"freeze"),(147,"wave"),(190,"brake"),(276,"laugh_light"),(295,"land")],pov=True)
