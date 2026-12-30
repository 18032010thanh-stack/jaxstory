"""Deterministic grade of actual physically rendered school and same-geometry guide."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'scene01_work'))
from guided_denoise import denoise
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene10_r3');N=P/'native';G=P/'school_guides';O=P/'school_graded';O.mkdir(exist_ok=True)
for f in ((2000,2038,2048,2058) if "--samples" in sys.argv else range(2000,2059)):
 n=f'render_{f:04d}.png';denoise(N/n,G/n).save(O/n,compress_level=5)
