from check_pass import verify
from episodes import ep08v2_clock as clock
import sys
if __name__=='__main__':
    verify(sys.argv[1],clock,'ep08v2',[(0,'shoulder'),(22,'floor'),(111,'sole'),(616,'cotton'),(761,'shutter'),(1179,'shutter')])
    # Retain the exact 30 fps sequence for timing review without a second movie.
    import os,subprocess
    from pathlib import Path
    root=Path(sys.argv[1])
    if os.getenv('GITHUB_ACTIONS')=='true' and (root/'ep08v2.mp4').is_file():
        subprocess.run(['ffmpeg','-v','error','-i',root/'ep08v2.mp4',
                        '-vf','scale=108:192,tile=10x10','-q:v','3',root/'motion-%02d.jpg'],check=True)
        assert len(list(root.glob('motion-*.jpg')))==12
