"""In an ephemeral checkout only, disconnect the real raster sink before opening Blender."""
from pathlib import Path
import os, ast, shutil
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('TEACHER_CHECK_ONLY')=='1' and __debug__
p=Path('render_v2.py')
s=p.read_text()
def inject(anchor,code):
    global s
    assert s.count(anchor)==1,anchor
    s=s.replace(anchor,code+'\n'+anchor)
inject('from lens import compose','import dry_probe')
inject('  dress_scene(s)','  baseline=dry_probe.capture(s,n,f)')
a=s.index('  s.render.filepath=str(dest)')
z=s.index('  undo(restore)',a)
s=s[:a]+'''  dry_probe.observe(s,n,f,idx,k,baseline,ca0,heads,hs,eng)
'''+s[z:]
inject('exec(compile(src,str(p)',"dry_probe.reject_render_calls(src)")
tree=ast.parse(s)
assert not any(isinstance(x,ast.Call) and ast.unparse(x.func).endswith('.render.render') for x in ast.walk(tree))
assert 'dry_probe.observe(' in s and "ex=0" in s and 'idx=f//2' in s
for name in ('dry_probe.py','rules.py'):
    shutil.copy(Path(__file__).with_name(name),name)
p.write_text(s)
Path('proof').mkdir(exist_ok=True)
