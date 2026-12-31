"""Use actual Cycles RGB on outdoor stage jobs. Never let subsequent Workbench school_guides replace it."""
from pathlib import Path
import sys
p=Path(__file__).with_name('render_v2.py')
src=p.read_text().replace("if '/guides/' in origpath.as_posix()", "if origpath.parent.name in ('guides','school_guides')").replace("s.cycles.samples=8 if mode=='full' else 4","s.cycles.samples=2 if mode=='full' else 4").replace("'engine':eng,", "'engine':eng,'spp':s.cycles.samples,")
exec(compile(src,str(p),'exec'))
