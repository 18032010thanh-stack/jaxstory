"""Require research for new primitive placements and new model files before rendering."""
import ast,hashlib,json,subprocess,sys
from pathlib import Path
from asset_gate import check,require
def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()[:20]

def inventory():
    paths=subprocess.check_output(['git','ls-files','-z','--','.']).decode().strip('\0').split('\0')
    output={}
    for path in paths:
        p=Path(path)
        if not p.is_file():continue
        if p.suffix.lower() in ('.glb','.gltf','.fbx','.obj'):
            output[path]=hashlib.sha256(p.read_bytes()).hexdigest()
        if p.suffix!='.py':continue
        tree=ast.parse(p.read_text(encoding='utf-8-sig'))
        calls={}
        class Scan(ast.NodeVisitor):
            scope='<module>'
            def visit_FunctionDef(self,node):
                old=self.scope
                self.scope=old+'.'+node.name
                self.generic_visit(node)
                self.scope=old
            def visit_Call(self,node):
                fn=getattr(node.func,'id',getattr(node.func,'attr',''))
                if fn in ('box','cube','block','b','cyl','ball','lathe','geo','primitive_cube_add','primitive_uv_sphere_add'):
                    calls.setdefault(path+'#'+self.scope,[]).append(ast.dump(node))
                self.generic_visit(node)
        Scan().visit(tree)
        for k,v in calls.items():output[k]=digest(str(v))
    return output

def gate(now,old,decisions):
    touched={k for k,v in now.items() if old.get(k)!=v}
    for k in sorted(touched):
        roles=[r for r,d in decisions.items() if
             (d['choice']=='custom' and d.get('builder')==k.split('#')[0] and d.get('scope')==k and d.get('fingerprint')==now[k])
             or (d['choice']!='custom' and d.get('model')==k)]
        require(roles,'Asset review missing: '+k+' '+now[k])
        check(decisions,roles)
    print('Changed asset builders and models checked:',len(touched))
if __name__=='__main__':
    now=inventory()
    old=json.loads(Path('legacy_builders.json').read_text())
    decisions=json.loads(Path('assets.json').read_text()) if Path('assets.json').exists() else {}
    for key in ('test.py#<module>.unreviewed','test.glb'):
        try:gate({key:'new'},{},{})
        except ValueError:continue
        raise RuntimeError('Missing negative control '+key)
    gate(now,old,decisions)
