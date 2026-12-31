"""Build the exact V1 caption cue lists from the restored V1 scene scripts."""
import ast, json, re, sys
from pathlib import Path
def extract(root):
 result=[]
 words=[]
 for n in range(1,12):
  directory=Path(root)/'replay/teacher'/f'scene{n:02}_work'
  src=directory/('scene_composite.py' if n==1 else f'scene{n:02}_post_actual.py')
  cues=next(ast.literal_eval(node.value) for node in ast.parse(src.read_text()).body if isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None)=='keys')
  assert cues==sorted(cues) and all(isinstance(f,int) and isinstance(w,str) for f,w in cues)
  result.append(cues)
  words.extend([w for f,w in cues[int(bool(words) and words[-1]==cues[0][1]):]])
 assert len(re.findall(r"[A-Z0-9']+",' '.join(words).upper().replace('’',"'")))==184
 return json.dumps(result,ensure_ascii=False,indent=1)+'\n'
if __name__=='__main__':
 dest=Path(__file__).with_name('v1-words.json')
 data=extract(sys.argv[1])
 if '--check' in sys.argv:assert dest.read_text()==data
 else:dest.write_text(data)
