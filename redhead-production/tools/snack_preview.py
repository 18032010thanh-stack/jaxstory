"""Permission is limited to one silent 540p build on the episode branch."""
import copy
import hashlib
import json
import os
from plan import need, ROOT, json_file

APPROVED_PLAN='d342596003e8aad1150fe43b0afa255b5d6097ef0c70cf47ed081ff17dd39f62'
APPROVED_LOCAL='c330edc3f3ba71c986fb3157f49e840c0e36644a1f69641457be76ec35a58dc4'


def check_scope(plan,scene_id,profile):
    need((plan['id'],scene_id,profile)==('der-lautlose-snack','s01','preview'),'Out of preview scope')
    # Rebuilding changes packed paths and Blender's file hash. Compare all other plan data.
    reference=copy.deepcopy(plan)
    reference['scenes'][0]['native']['sha256']=APPROVED_LOCAL
    raw=(json.dumps(reference,ensure_ascii=False,indent=2)+'\n').encode()
    need(hashlib.sha256(raw).hexdigest()==APPROVED_PLAN,'Unapproved plan change')


def allow(plan,scene_id,profile):
    check_scope(plan,scene_id,profile)
    need(os.environ.get('GITHUB_ACTIONS')=='true' and
         os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory' and
         os.environ.get('GITHUB_REF')=='refs/heads/work/redhead-episode-lautlose-snack' and
         os.environ.get('GITHUB_WORKFLOW')=='Redhead Snack S01 approved preview' and
         os.environ.get('GITHUB_EVENT_NAME')=='push','Not the approved workflow')


def compare(detail):
    expected=json_file(ROOT/'episodes/der-lautlose-snack/preview-s01.ready')
    for field,goal in expected.items():
        if field in ('face_width_fraction','swing_peak'):
            for name,value in goal.items():
                a,b=detail[field][name],value
                if isinstance(b,list):
                    need(len(a)==len(b) and all(abs(x-y)<.001 for x,y in zip(a,b)),field)
                else:
                    need(abs(a-b)<.001,field)
        elif isinstance(goal,list):
            need(len(goal)==len(detail[field]) and all(abs(x-y)<.001 for x,y in zip(goal,detail[field])),field)
        elif isinstance(goal,float):
            need(abs(detail[field]-goal)<.001,field)
        else:
            need(detail[field]==goal,field)
