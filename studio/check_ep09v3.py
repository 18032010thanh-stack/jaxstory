from check_pass import verify
from episodes import ep09v3_clock as clock
import sys
if __name__=='__main__':
    verify(sys.argv[1],clock,'ep09v3',[(0,'shove'),(23,'seat'),(164,'snatch'),(568,'knock'),(579,'knock'),(795,'bump'),(871,'flick')])
    # Retain the exact 30 fps sequence for timing review without a second movie.
    import os,subprocess
    from pathlib import Path
    root=Path(sys.argv[1])
    if os.getenv('GITHUB_ACTIONS')=='true' and (root/'ep09v3.mp4').is_file():
        subprocess.run(['ffmpeg','-v','error','-i',root/'ep09v3.mp4',
                        '-vf','scale=108:192,tile=10x10','-q:v','3',root/'motion-%02d.jpg'],check=True)
        assert len(list(root.glob('motion-*.jpg')))==12
