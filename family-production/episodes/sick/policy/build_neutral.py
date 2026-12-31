"""Independent native baseline import with identical canonical face nodes in neutral values; no pose, set or render."""
import bpy as b,os,pathlib
P=pathlib.Path.cwd();J=pathlib.Path(os.environ['SICK_DONOR_FOLDER']);code=pathlib.Path(os.environ['SICK_SCENE_CODE']);S=b.context.scene
p=code/'stage.py';st=p.read_text();start=st.index('def import_all(');end=st.index('owner={');text=st[start:end];text=text.replace("pathlib.Path(__file__).resolve().with_name('face_controls.py')","code/'face_controls.py'")
ns=dict(b=b,P=P,J=J,S=S,code=code,pathlib=pathlib);exec(compile(text,str(p),'exec'),ns)
acc={o for objects in ns['groups'].values() for o in objects}
for o in list(S.objects):
 if o not in acc:b.data.objects.remove(o,do_unlink=True)
c=b.data.objects.new('donor technical camera',b.data.cameras.new('donor technical camera'));S.collection.objects.link(c);c.location=(0,-15,4);c.rotation_euler=(1.52,0,0);S.camera=c;S.frame_start=1;S.frame_end=1;S.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
