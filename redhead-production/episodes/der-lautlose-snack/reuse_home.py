"""Append the complete communicating rooms from SLIPPER without its actors."""
import hashlib
import math
from pathlib import Path
import subprocess
import tempfile

import bpy
from mathutils import Matrix
from plan import PIN, need

DONOR='158734ec13525ede387c15cf96b5a0f43e75ab2313175028449b3eb4c50749fd'
SOURCE='production-assets/source/slipper/pose_snapshots/S03_F647.blend'
ROOM='Self-built Family living room | communicating hall'


def kitchen_set(scene):
    commit=PIN['ep01_and_pick_dad']['sha']
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'home.blend'
        source=Path('slipper-pin')
        if source.is_dir():
            need(subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()==commit,'SLIPPER commit')
            data=b''.join((source/f'{SOURCE}.part0{i}').read_bytes() for i in range(2))
        else:
            data=b''.join(subprocess.check_output(['git','show',f'{commit}:{SOURCE}.part0{i}']) for i in range(2))
        need(hashlib.sha256(data).hexdigest()==DONOR,'Wrong room source')
        path.write_bytes(data)
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            dst.objects=[n for n in src.objects if n.startswith(('Living ','Kitchen '))]
    scale=1.97/1.735
    rot=Matrix.Rotation(-math.pi/2,4,'Z') @ Matrix.Scale(scale,4)
    stage=Matrix.Translation((0,2.32,.01*scale)) @ rot @ Matrix.Translation((-7.3,-3.45,0))
    table=Matrix.Translation((.84,-2.12,0)) @ rot @ Matrix.Translation((-10.3,-4.45,0))
    collection=bpy.data.collections.new('SLIPPER S03 | Kitchen and living room')
    scene.collection.children.link(collection)
    for o in dst.objects:
        if not o.parent or o.parent.name!=ROOM or o.type!='MESH':
            continue
        origin=o.name
        local=o.matrix_basis.copy()
        o.parent=None
        o.matrix_world=(table if origin.startswith('Kitchen dining') else stage) @ local
        o['source_name']=origin
        collection.objects.link(o)
        o.name={'Kitchen dining table top':'Counter','Kitchen connected extension oak floor':'Floor'}.get(origin,origin)
        # Camera-side walls remain in the file for the reverse angle.
        if origin.startswith(('Kitchen far','Kitchen source','Kitchen warm near','Kitchen dark','Kitchen cream','Kitchen cabinet')):
            o.hide_render=o.hide_viewport=True
    scene['home_sha256']=DONOR
    return dict(commit=commit,source=SOURCE,sha256=DONOR,meshes=len(collection.objects))
