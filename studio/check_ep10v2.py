from check_pass import verify
from episodes import ep10v2_clock as clock
import sys
if __name__=='__main__':
    verify(sys.argv[1],clock,'ep10v2',[(0,'hit_mark'),(23,'bench'),(55,'stamp'),(181,'gravity'),(281,'glass'),(390,'squeak')])
    import os,subprocess
    from pathlib import Path
    root=Path(sys.argv[1])
    if os.getenv('GITHUB_ACTIONS')=='true' and (root/'ep10v2.mp4').is_file():
        subprocess.run(['ffmpeg','-v','error','-i',root/'ep10v2.mp4','-vf','scale=108:192,tile=10x10','-q:v','3',root/'motion-%02d.jpg'],check=True)
