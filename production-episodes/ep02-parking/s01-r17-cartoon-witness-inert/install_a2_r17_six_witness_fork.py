"""Install an isolated real phone QA renderer with fail-closed scope. No render here."""
from pathlib import Path
import argparse,hashlib,os,re
PIN='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
SOURCE='4dfc9cb5da47a6c7f92a0f93cca27656bcc2e17a1633163c1e08c6e2124db555'
SCOPE='ep02_parking_r17_s01_bright_cartoon_six_witness_only'
APPROVED_REPO='18032010thanh-stack/jaxstory'
def main():
 p=argparse.ArgumentParser();p.add_argument('path',type=Path);p.add_argument('--test-emit',type=Path)
 a=p.parse_args();base=a.path.read_bytes();assert hashlib.sha256(base).hexdigest()==PIN
 if not a.test_emit:
  assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted' and os.environ.get('GITHUB_REPOSITORY')==APPROVED_REPO
  assert os.environ.get('GITHUB_JOB')=='ep02-native' and os.environ.get('GITHUB_RUN_ID','').isdigit() and re.fullmatch(r'[a-f0-9]{40}',os.environ.get('GITHUB_SHA',''))
 text=base.decode()
 marker='def profile(spec, clock):\n'
 assert text.count(marker)==1
 cfg='''def phone_motion_preview(spec):
    return spec.get("production_trial_kind") == "ep02_parking_r17_s01_bright_cartoon_six_witness_only"

def preview_profile_ok(spec, clock):
    return (spec.get("episode")=="ep02-parking" and spec.get("scene") in {"s01","donor-neutral"} and
            spec.get("workflow")==style.MODE and spec.get("stage")=="V1.1" and
            spec.get("preview_only") is True and not spec.get("synthetic_fixture") and
            spec.get("execution_policy")=="github_actions_only" and
            spec.get("backend")=="github-actions-ubuntu-24-cycles-cpu-blender-4.3.2" and
            spec.get("engine")=="CYCLES" and spec.get("blender_first_frame")==1 and
            clock.get("source_sha256")=="%s" and
            ((spec.get("scene")=="s01" and spec.get("native_blend")=="Parking_R17_Bright_Cartoon_Witness.blend" and spec.get("resolution")==[432,768] and spec.get("output_ordinals")==[0,146]) or
             (spec.get("scene")=="donor-neutral" and spec.get("native_blend")=="Authorized_Cast_Only.blend" and spec.get("resolution")==[1080,1920] and spec.get("output_ordinals")==[0,0])))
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
    must(a.cmd=="style-collect" or pp.get("native_blend")=="Parking_R17_Bright_Cartoon_Witness.blend",
         "neutral donor is numeric-only, never eligible to render")
    if a.cmd in {"render","runner-partition"}:
        must(a.only==["16:16","37:37","64:64","105:105","115:115","138:138"], "hard-bound six bright-cartoon witnesses only, never full motion")
        if a.cmd=="runner-partition":must(a.workers==1,"one verified free standard runner only")
''')
 compile(text,'isolated-provider-preview-v1.py','exec')
 dest=a.test_emit or a.path
 if dest!=a.path: assert not dest.exists()
 dest.write_bytes(text.encode())
 print('Isolated real preview renderer installed; explicit phone scope, final production operations unavailable.')
if __name__=='__main__':main()
