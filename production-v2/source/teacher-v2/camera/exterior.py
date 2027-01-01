"""Cycles exterior quality override for production and dry probes."""
from pathlib import Path
p=Path(__file__).with_name('render_v2.py')
src=p.read_text().replace("if '/guides/' in origpath.as_posix()", "if origpath.parent.name in ('guides','school_guides')")
quality="""s.cycles.samples=6
  s.cycles.use_denoising=True
  s.cycles.denoiser='OPENIMAGEDENOISE'
  s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
  s.cycles.denoising_prefilter='ACCURATE'
  s.cycles.use_animated_seed=False
  s.cycles.seed=718"""
old="s.cycles.samples=8 if mode=='full' else 4;s.cycles.use_denoising=False"
assert src.count(old)==1
src=src.replace(old,quality).replace("'engine':eng,", "'engine':eng,'spp':s.cycles.samples,'denoise':s.cycles.use_denoising,")
exec(compile(src,str(p),'exec'))
