"""Keep exact Teacher V1 words from the scene scripts while regrouping on the V2 clock."""
from v2_timeline import MAP,COUNT
from pathlib import Path
import ast,re
def source_words():
 out=[]
 for i in range(1,12):
  base=Path(__file__).resolve().parent/'replay/teacher'/f'scene{i:02d}_work'
  p=next(base.glob('scene_composite.py' if i==1 else 'scene*post*py'))
  keys=next(ast.literal_eval(n.value) for n in ast.parse(p.read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='keys')
  if out and keys[0][1]==out[-1][1]:keys=keys[1:]
  out.extend(keys)
 return out
# Intervals are output frames. Leave reaction space after the reveal.
CUES=[
(0,34,'Our math teacher roasts us',.13,'neutral'),
(34,56,'every day.',.13,'neutral'),
(56,91,'Today he roasted himself',.16,'amber'),
(91,120,'in front of the whole school.',.135,'neutral'),
(121,164,'He wore the school mic for morning announcements…',.835,'neutral'),
(175,209,'and forgot to turn it OFF.',.275,'red'),
(254,292,'First he went to the bathroom',.85,'neutral'),
(292,322,'singing a love song.',.78,'amber'),
(323,370,'The whole school heard.',.79,'neutral'),
(394,420,'Then his phone rang.',.16,'neutral'),
(420,441,'“Hi, Pookie Bear!”',.82,'amber'),
(441,477,'500 kids screamed…',.18,'neutral'),
(477,496,'“POOKIE BEAR!”',.78,'amber'),
(496,530,'He didn’t hear us. He kept going.',.19,'neutral'),
(530,556,'“These kids are idiots.”',.19,'neutral'),
(556,589,'“I don’t even grade their tests.”',.19,'neutral'),
(589,620,'“Throw them down the stairs.”',.79,'neutral'),
(620,643,'“Whatever lands first…”',.19,'neutral'),
(644,682,'“…gets an A.”',.19,'amber'),
(695,717,'I said, “Bro…',.79,'neutral'),
(717,741,'I studied all week',.79,'neutral'),
(741,765,'for a STAIRCASE?”',.79,'amber'),
(765,796,'Then he said, “And the principal…',.17,'neutral'),
(796,821,'Mr. Shiny Head!',.23,'amber'),
(821,864,'I can fix my hair in his reflection.”',.78,'neutral'),
(877,925,'The principal spat out his coffee.',.78,'neutral'),
(962,1011,'Then the teacher saw the red light on his mic.',.856,'neutral'),
(1053,1073,'He went pale.',.78,'red'),
(1073,1103,'“Good morning, students.”',.78,'neutral'),
(1103,1128,'“That was a listening test.”',.78,'neutral'),
(1129,1151,'I raised my hand.',.78,'neutral'),
(1151,1194,'“Sir, is the bathroom song on the test?”',.78,'amber'),
(1194,1218,'He said, “Pop quiz!',.78,'neutral'),
(1218,1242,'What do I call my wife?”',.78,'neutral'),
(1242,1272,'The whole school yelled…',.78,'neutral'),
(1272,1293,'“POOKIE BEAR!”',.78,'amber'),
(1293,1319,'“Everyone gets an A!”',.39,'amber'),
(1319,1347,'Then the speakers crackled.',.78,'neutral'),
(1347,1365,'“Mr. Davis.',.79,'neutral'),
(1365,1385,'This is SHINY HEAD.',.79,'amber'),
(1385,1404,'My office.',.14,'neutral'),
(1404,1464,'NOW.”',.14,'red')]
def norm(words):
 return re.findall(r"[A-Z0-9']+",words.upper().replace('’',"'"))
if __name__=='__main__':
 import difflib
 x=norm(' '.join(t for k,t in source_words()));y=norm(' '.join(z[2] for z in CUES))
 print('V1',len(x),'V2',len(y),[d for d in difflib.ndiff(x,y) if not d.startswith(' ')])
 assert x==y
 print([(i,MAP[i]) for i in (398,574,1102,1516,1620,2344)])
