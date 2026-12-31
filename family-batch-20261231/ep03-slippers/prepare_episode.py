"""Hydrate source-verified roles and compile FAM03 native scene, never render.
Pass local/private authorized donor inputs and genuine Misc source from the batch runner contract.
It intentionally has no GitHub dispatch logic or direct credential usage.
"""
from pathlib import Path
import argparse,hashlib,subprocess,sys,shutil
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--work',required=True,type=Path)
p.add_argument('--blender',required=True,type=Path)
p.add_argument('--redhead',required=True,type=Path)
p.add_argument('--dad',required=True,type=Path)
p.add_argument('--slipper-cast-e',required=True,type=Path)
p.add_argument('--misc',required=True,type=Path)
p.add_argument('--threads',type=int,default=2)
a=p.parse_args()
package=Path(__file__).resolve().parent
work=a.work.resolve()
assert not work.exists(),'choose unused local or runner-private working directory'
assert a.redhead.is_file() and a.dad.is_file() and a.slipper_cast_e.is_file() and a.misc.is_dir()
assert a.redhead.with_suffix('.inventory.json').is_file(),'Use verified canonical donor with inventory beside output'
for i in (a.redhead,a.dad,a.slipper_cast_e):print(i.name,hashlib.sha256(i.read_bytes()).hexdigest(),flush=True)
work.mkdir(parents=True)
def script(name,*paths,blend=None):
 b=[str(a.blender.resolve()),'-b']+[str(blend.resolve())] if blend else [str(a.blender.resolve()),'-b','--factory-startup']
 b+=['-t',str(a.threads),'--disable-autoexec','--python-exit-code','1','-P',str(package/name),'--',*map(lambda f:str(Path(f).resolve()),paths)]
 subprocess.run(b,check=True)
source=work/'props'
subprocess.run([sys.executable,str(package/'prepare_props.py'),str(source)],check=True)
case=work/'private-style-input';case.mkdir()
donors=case/'canonical-donors';donors.mkdir()
red=donors/'redhead-approved.blend';dad=donors/'muscular-dad.blend'
shutil.copyfile(a.redhead,red);shutil.copyfile(a.dad,dad)
support=donors/'mom-brother.blend'
script('extract_family_support.py',a.misc,support,blend=a.slipper_cast_e)
sets=case/'slippers-selfbuilt-sets.blend'
script('build_slippers.py',sets,source/'earth.png')
draft=case/'slippers-draft-r1.blend'
script('stage_native.py',red,support,dad,a.misc,source,draft,blend=sets)
ins=case/'slippers-draft-r2.blend'
script('stage_repair.py',source,ins,blend=draft)
retargeted=case/'slippers-draft-r5-contacts.blend'
script('stage_contacts.py',retargeted,blend=ins)
continuous=case/'slippers-draft-r8-footprint-seams.blend'
script('seam_repair.py',continuous,blend=retargeted)
r12=case/'slippers-draft-r12.blend'
script('last_contact_optics.py',r12,blend=continuous)
current=case/'slippers-draft-r13.blend'
script('wrapping_props_r13.py',current,blend=r12)
r21=case/'slippers-r21-source-physics.blend'
script('opening_physical_r21.py',r21,blend=current)
r22=case/'slippers-r22-source-release-optics.blend'
script('opening_final_r22.py',r22,blend=r21)
r23=case/'slippers-r23-release-clearance.blend'
script('opening_clear_single_r23.py',r23,blend=r22)
r25=case/'slippers-r25-optical-readability.blend'
script('opening_optical_r25.py',r25,blend=r23)
r26=case/'slippers-r26-continuous-source-context.blend'
script('opening_context_r26.py',r26,blend=r25)
r27=case/'slippers-r27-opening-shade.blend'
script('opening_hook_light_r27.py',r27,blend=r26)
script('portable_native.py',case,blend=r27)
final_native=case/'native.blend'
script('preflight.py',work/'preflight.json',blend=final_native)
script('active_collision.py',work/'active-contact.json',blend=final_native)
script('seam_eval.py',work/'seams.json',blend=final_native)
script('collect_inventory.py',work/'inventory.json',blend=final_native)
print(case/'native.blend')
