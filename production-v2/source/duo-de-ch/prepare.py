"""Rebuild only approved V1 inputs. No screenshot, render, or V2 timeline."""
import os,json,sys,subprocess as sp,hashlib,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

here=Path(__file__).resolve().parent
root=Path.cwd()
v1=root/'v1'
src=v1/'production-assets/source'
final=v1/'production-assets/final-candidates'
canon=root/'canon'
assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
for p,sha in [(v1,'528cd2dfec61b8ef20bd9cd8731ceacacb4be310'),(canon,'80a4d152e7f34c38513b5b0d8279552b41dc468f')]:
    assert sp.check_output(['git','-C',p,'rev-parse','HEAD'],text=True).strip()==sha
ep,scene=sys.argv[1:]
w=root/'work'
w.mkdir()
def read(p):return json.loads(p.read_text())
def restore(pkg,group):
    sp.run([sys.executable,src/pkg/'scripts/restore_transport.py','--group',group,'--output',w/pkg],check=True)
cloth=w/'cloth'
cloth.mkdir()
sp.run([sys.executable,here.parent/'teacher-v2/camera/fabric.py'],cwd=cloth,check=True)
tasks=[]
if ep=='slipper':
    # Reuse checksum/transport helpers only. Reconstruct S07 directly for S08,
    # so even the dry pass checks the live boundary without a preview render.
    sys.path.insert(0,str(here.parent/'slipper-v2'))
    from prepare_slipper_v2 import module,verified_package,call
    p=read(final/'slipper-v1-native1080-av/SOURCE_EVEN_PLAN.json')
    packages=['slipper','slipper-s04-o','slipper-s04-q','slipper-s05-i','slipper-s06-g','slipper-s07-h','slipper-scene08-d']
    merged=w/'merged'
    merged.mkdir()
    util=module('patch_q',src/packages[2]/'render_s04_q.py')
    for i,n in enumerate(packages):
        base=src/n
        verified_package(base,p['published_source_package_manifest_sha256'][n.replace('scene08','s08')])
        util.verify_files(base/'payload' if i else base,read(base/('PAYLOAD_MANIFEST.json' if i else 'MANIFEST.json')),merged)
        if i==2:util.apply_patch(merged)
    base=module('slbase',src/'slipper/render_scene.py')
    base.check_repo(canon)
    misc=merged/'Misc'
    base.expand_misc(canon,misc)
    cast=merged/base.CAST
    base.assemble_blend(cast,read(merged/'locked/CAST_E/APPROVAL.json'),cast)
    call(merged/'hydrate_blend.py',[canon,misc,w/'cast.blend'],env=dict(os.environ,JAX_STORYTIME_REPO=str(canon)),load=cast)
    for item in p['parts']:
        if item['scene']==scene:tasks.append(item)
else:
    assert ep=='pick-dad'
    with zipfile.ZipFile(canon/'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip') as z:z.extractall(w/'faces')
    jobs=read(final/'pick-dad-native1080-av-draft/recipes/native_source_even_frame_map.json')['actual_component_jobs']
    bound=read(here.parent/'pick-dad-v2/edit_plan.json')['jobs']
    assert len(jobs)==len(bound)==19
    pkg='pick-dad'+('-scene'+scene[1:] if int(scene[1:])>=4 else '')
    restore(pkg,'scene'+scene[1:])
    for jo,ref in zip(jobs,bound):
        if not jo['component'].startswith(scene+'_'):continue
        assert jo['source_native_ranges']==ref['spans']
        path=w/ref['file']
        assert hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==ref['sha256']
        tasks.append(dict(jo,tag=ref['name'],blend=str(path),photo=ref['photo']))
    font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
    if scene in ('S05','S06','S07'):
        im=Image.open(src/'pick-dad-scene05/recipes/props/nokia_3310/telephone_front_authored.png').convert('RGB')
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((31,154,224,293),radius=15,outline='#abcad8',width=4)
        d.rectangle((46,242,211,276),fill=(126,194,102))
        d.text((128,263),'Menü     Kontakte',font=font(13),anchor='mm',fill='#193924')
        im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(cloth/'telephone_front_authored.png')
    im=Image.new('RGB',(512,512),'#fff6de')
    d=ImageDraw.Draw(im)
    d.text((38,27),'MATHEPRÜFUNG',font=font(31),fill='#24415b')
    for y in range(95,425,53):d.line((36,y,460,y),fill='#8da3bd',width=3)
    d.ellipse((336,353,471,488),outline='#be2738',width=8)
    d.text((404,421),'6',font=font(96),fill='#be2738',anchor='mm')
    im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(cloth/'authored_worksheet.png')
assert tasks
(w/'tasks.json').write_text(json.dumps(tasks))

if ep=='pick-dad':
    # Workbench samples the original board UV. Pre-flip lettering exactly once.
    img=Image.new('RGB',(900,440),'#E2BD7C')
    pen=ImageDraw.Draw(img)
    pen.rounded_rectangle((10,10,889,429),radius=18,width=8,outline='#91633E')
    for y,size,t,c in [(89,75,'SUCH DIR EINEN','#392722'),(212,94,'NEUEN PAPA','#B41D29'),(348,76,'AUS!','#164D83')]:
        pen.text((450,y),t,font=font(size),anchor='mm',fill=c)
    img.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(cloth/'Casting.png')
