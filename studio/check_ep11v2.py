from check_pass import verify
from episodes import ep11v2_clock as clock
import sys
if __name__=='__main__':
    verify(sys.argv[1],clock,'ep11v2',[(0,'shoulder'),(23,'landing'),(43,'card'),(93,'sunrise'),(144,'flags'),(279,'tap_glass'),(351,'vast')])
    import os,subprocess
    from pathlib import Path
    root=Path(sys.argv[1])
    if os.getenv('GITHUB_ACTIONS')=='true' and (root/'ep11v2.mp4').is_file():
        subprocess.run(['ffmpeg','-v','error','-i',root/'ep11v2.mp4','-vf','scale=108:192,tile=10x10','-q:v','3',root/'motion-%02d.jpg'],check=True)
