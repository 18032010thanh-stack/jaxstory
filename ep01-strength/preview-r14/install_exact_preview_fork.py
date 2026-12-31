"""Install an isolated real phone QA renderer with fail-closed scope. No render here."""
from pathlib import Path
import argparse,hashlib,os,re
PIN='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
SOURCE='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2'
SCOPE='ep01_s01_r14_phone_mute_motion_only'
APPROVED_REPO='18032010thanh-stack/jaxstory'
def main():
 p=argparse.ArgumentParser();p.add_argument('path',type=Path);p.add_argument('--test-emit',type=Path)
 a=p.parse_args();base=a.path.read_bytes();assert hashlib.sha256(base).hexdigest()==PIN
 if not a.test_emit:
  assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted' and os.environ.get('GITHUB_REPOSITORY')==APPROVED_REPO
  assert os.environ.get('GITHUB_JOB')=='ep01-strength-r14-phone' and os.environ.get('GITHUB_RUN_ID','').isdigit() and re.fullmatch(r'[a-f0-9]{40}',os.environ.get('GITHUB_SHA',''))
 text=base.decode()
 marker='def profile(spec, clock):\n'
 assert text.count(marker)==1
 cfg='''def phone_motion_preview(spec):
    return spec.get("production_trial_kind") == "ep01_s01_r14_phone_mute_motion_only"

def preview_profile_ok(spec, clock):
    return (spec.get("episode")=="ep01-strength" and spec.get("backend")=="github-actions-ubuntu-cycles-cpu" and
            spec.get("workflow")==style.MODE and spec.get("stage")=="V1.1" and
            spec.get("preview_only") is True and not spec.get("synthetic_fixture") and
            spec.get("execution_policy")=="github_actions_only" and
            spec.get("engine")=="CYCLES" and spec.get("blender_first_frame")==1 and
            clock.get("source_sha256")=="%s" and
            ((spec.get("scene")=="s01-home" and spec.get("native_blend")=="Strength_S01_R14_PHONE_QA_ONLY.blend" and spec.get("resolution")==[432,768] and spec.get("output_ordinals")==[0,148]) or
             (spec.get("scene")=="neutral-cast-authoring" and spec.get("native_blend")=="cast-neutral-bound.blend" and spec.get("resolution")==[1080,1920] and spec.get("output_ordinals")==[0,0])))
''' % SOURCE
 a0='''    must(spec["resolution"] == [1080,1920] or
         (spec.get("synthetic_fixture") is True and spec["resolution"] == [96,160]), "V1 resolution is 1080x1920")
'''
 z0='''    if phone_motion_preview(spec) or spec.get("preview_only"):
        must(phone_motion_preview(spec) and preview_profile_ok(spec,clock), "wrong specific non-final real phone motion scout contract")
    else:
'''+''.join('    '+x+'\n' for x in a0.splitlines())
 assert text.count(a0)==1;text=text.replace(marker,cfg+'\n'+marker).replace(a0,z0)
 # The runner copy is incapable of locking, V1.2, composition, or borrowing raw
 # official motion. Only the exact current job inside run uses this fork.
 marker='    a=p.parse_args()\n'
 assert text.count(marker)==1
 text=text.replace(marker,marker+'''    must(a.cmd in {"style-collect","init","plan","render","runner-partition","checkpoint"},
         "isolated phone motion fork cannot lock/review stage, carry, finalize or compose")
    pp=read(safe(a.job,"spec.json"))
    must(phone_motion_preview(pp) and pp.get("preview_only") is True,"preview fork requires exact authorized non-final preview job")
    must(a.cmd=="style-collect" or pp.get("native_blend")=="Strength_S01_R14_PHONE_QA_ONLY.blend",
         "neutral donor is numeric-only, never eligible to render")
''')
 compile(text,'isolated-provider-preview-v1.py','exec')
 dest=a.test_emit or a.path
 if dest!=a.path: assert not dest.exists()
 dest.write_bytes(text.encode())
 print('Isolated real preview renderer installed; explicit phone scope, final production operations unavailable.')
if __name__=='__main__':main()
