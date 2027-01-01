"""Plan against the last successfully published film, independent of push order."""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

C = Path(__file__).resolve().parents[1]
ROOT = C.parents[3]
PARTS = list(range(1,15))
JOBS = {1:[0],12:[1],13:[1],14:[1],2:[2],3:[3,4],4:[5,6,7],5:[8],
        6:[9],7:[10,11],8:[12],9:[13,14],10:[15,16,17],11:[18,19,20,21]}
OUTSIDE = {1,6,15,21}
CLASS = {1,3,4,6,9,11}
# Include even background labels when the classroom is used again.
LABELS = {
    **{k:CLASS for k in ['MATH = POWER','MATH TEST','SEE ME','MATH','ALGEBRA',
        'PHYSICS','SCIENCE','NO PHONES','IN CLASS','MR. DAVIS · MATH']},
    'WESTVIEW HIGH SCHOOL':{2,4,10,11,12,13,14},
    'ON AIR':{2,11},'ANNOUNCEMENTS':{2,11},'DIPLOMA':{7},'PRINCIPAL':{7},
    'MATH DEPT':{4,5,7,8,9,10,11},
}
FINISH = {'master.py','light.py','decode_vi.py','captions_vi.py','captions_v1.py','v1-words.json'}
UNUSED = {'chart.py','costume.py','reaction.py','replace_reaction.py','review.py','caption_map.py'}
STATE = C/'pipeline/last.json'
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def syntax(node):
    # Ignore Python-version-specific empty fields (for example type_params).
    if isinstance(node,ast.AST):
        return [type(node).__name__,{k:syntax(v) for k,v in ast.iter_fields(node)
                if v is not None and v!=[]}]
    if isinstance(node,list):return [syntax(v) for v in node]
    return node

def lens_for(text, jobs):
    # Only remove top-level branches provably unreachable for this Blender job.
    tree=ast.parse(text)
    for func in tree.body:
        if not isinstance(func,ast.FunctionDef) or func.name!='compose':continue
        keep=[]
        for stmt in func.body:
            if isinstance(stmt,ast.If) and not stmt.orelse:
                cond=stmt.test
                if isinstance(cond,ast.BoolOp) and isinstance(cond.op,ast.And):cond=cond.values[0]
                if (isinstance(cond,ast.Compare) and ast.unparse(cond.left)=='n'
                    and len(cond.ops)==1 and isinstance(cond.ops[0],ast.Eq)
                    and isinstance(cond.comparators[0],ast.Constant)
                    and cond.comparators[0].value not in jobs):
                    continue
            keep.append(stmt)
        func.body=keep
    return syntax(tree)

def labels_for(text,part):
    tree=ast.parse(text)
    for stmt in tree.body:
        table=None
        if isinstance(stmt,ast.Assign) and ast.unparse(stmt.targets[0])=='WORDS':table=stmt.value
        if isinstance(stmt,ast.Expr) and isinstance(stmt.value,ast.Call) and ast.unparse(stmt.value.func)=='WORDS.update':
            table=stmt.value.args[0]
        if isinstance(table,ast.Dict):
            for j,key in enumerate(table.keys):
                if isinstance(key,ast.Constant) and part not in LABELS.get(key.value,PARTS):
                    table.values[j]=ast.Constant(None)
    return syntax(tree)

def collect():
    # Hash tracked inputs only, never .blend downloads, generated frames or logs.
    result={}
    for item in subprocess.check_output(['git','ls-files','-z','--','.'],cwd=C.parent).decode().split('\0'):
        if not item:continue
        p=C.parent/item
        if not p.is_file() or p.suffix in ('.md','.txt'):continue
        if item.startswith('verification/'):continue
        if item.startswith('camera/'):
            name=item[7:]
            if name.startswith(('pipeline/','preflight/')) or name in UNUSED:continue
            if name in {'PREFLIGHT','RENDER','ASSEMBLE','REQUEST','SWATCH'}:continue
        else:
            name='../'+item
        if name in ('lens.py','vi_scene.py'):result[name]=p.read_text()
        else:result[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    for path in ['production-v2/delivery/teacher39-family/TEACHER-JaxFamily-39.mp4',
                 'teacher-comparison/TEACHER-Goc-V1-V2.mp4','.github/workflows/teacher-full-voice.yml']:
        if path.startswith('.github/'):
            result[path]=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
            continue
        result[path]=subprocess.check_output(['git','rev-parse','HEAD:'+path],cwd=ROOT,text=True).strip()
    return result

def signatures(inputs):
    common={};voice={};post={};titles={}
    for k,v in inputs.items():
        if k=='vi/lines.tsv':titles[k]=v
        if k in ('captions_vi.py','captions_v1.py','v1-words.json'):titles[k]=v
        elif k in FINISH or k.startswith('teacher-comparison/'):post[k]=v
        elif k.startswith(('vi/','production-v2/delivery/','.github/')):voice[k]=v
        elif k not in ('lens.py','vi_scene.py','path.json','exterior.py'):common[k]=v
    result={'audio':digest(voice),'post':digest(post),'titles':digest(titles)}
    for n,jobs in JOBS.items():
        data=dict(common)
        data['lens']=lens_for(inputs['lens.py'],jobs)
        data['props']=labels_for(inputs['vi_scene.py'],n)
        if OUTSIDE.intersection(jobs):data['cycles']=inputs['exterior.py']
        if n==5:data['paper']=inputs['path.json']
        result[str(n)]=digest([jobs,data])
    return result

def choose(old,new,force=(),repack=False,missing=()):
    changed={k for k,v in new.items() if v!=old.get(k)}
    need=bool(changed or force or repack)
    if need:changed.update(missing)
    render=[n for n in PARTS if str(n) in changed or n in force]
    return dict(remux=need and not render and not repack and changed=={'audio'},parts=render,audio='audio' in changed,assemble=need,
                mute=bool(render or repack or 'post' in changed))

def artifacts(run):
    repo=os.environ['GITHUB_REPOSITORY']
    data=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/runs/{int(run)}/artifacts?per_page=100']))
    return {a['name'] for a in data['artifacts'] if not a['expired']}

def main():
    assert os.environ['GITHUB_ACTIONS']=='true'
    assert os.environ['GITHUB_REF_NAME']=='studio/teacher39-family'
    state=json.loads(STATE.read_text())
    current=signatures(collect())
    seed=state.get('seed',False)
    before=os.environ.get('BEFORE','')
    def touched(name):
        if len(before)!=40 or before=='0'*40:return False
        proc=subprocess.run(['git','diff','--quiet',before,'HEAD','--',str(C/name)],cwd=ROOT)
        if proc.returncode>1:
            # For multi-commit pushes the base may fall outside the shallow clone.
            # Actual changes are always covered by hashes. Only manual triggers use this diff.
            print('::warning::Push base unavailable, relying on content keys')
            return False
        return proc.returncode==1
    force=json.loads((C/'RENDER').read_text().splitlines()[0]) if touched('RENDER') else []
    assert isinstance(force,list) and all(type(n)==int and n in PARTS for n in force)
    repack=touched('ASSEMBLE')
    changes=choose(state['signatures'],current,force,repack)
    if seed and before==state['commit'] and changes['assemble']:
        raise RuntimeError('Initial migration must not modify the film')
    # No change means no work, even when old media has expired.
    sources=state['sources'].copy()
    bundle=state.get('bundle')
    if changes['assemble'] and bundle and 'teacher-inputs' not in artifacts(bundle):
        bundle=None
    if (changes['assemble'] or seed) and not bundle:
        available={run:artifacts(run) for run in set(sources.values())}
        missing=[k for k,v in sources.items() if name(k) not in available[v]]
        if seed and missing and not changes['assemble']:raise RuntimeError(f'Missing approved source(s) for import: {missing}')
        changes=choose(state['signatures'],current,force,repack,missing)
    run=int(os.environ['GITHUB_RUN_ID'])
    for key in [str(i) for i in changes['parts']]+(['audio'] if changes['audio'] else []):sources[key]=run
    if all(v==run for v in sources.values()):bundle=None
    plan=dict(**changes,seed=seed,bundle=bundle,signatures=current,sources=sources,commit=os.environ['GITHUB_SHA'])
    Path('plan.json').write_text(json.dumps(plan,indent=2))
    with open(os.environ['GITHUB_OUTPUT'],'a') as out:
        for k in ['parts','audio','assemble','mute','seed','remux']:
            print(k+'='+json.dumps(plan[k],separators=(',',':')),file=out)
    msg=(f"TEACHER 39 · Blender {changes['parts'] or '0/14'} · "
         f"thoại {'tạo' if changes['audio'] else 'dùng lại'} · "
         f"ghép {'có' if changes['assemble'] else 'không'} · lưu mốc {seed}")
    print(msg)
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as out:print('### '+msg,file=out)

def name(key):
    return 'teacher-de-ch-track' if key=='audio' else 'scene-'+key

if __name__=='__main__':main()
