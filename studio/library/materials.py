"""Studio swatches and licensed diffuse maps for the existing renderer."""
from pathlib import Path
from engine import Image,texture,draw
TRIM='fff2d9'
TEAL='165065'
OAK='oak_veneer_01'
FLOOR='wood_floor_deck'
for src in Path('../studio/library/surfaces').glob('*.jpg'):
 texture(src.stem,Image.open(src).convert('RGB'))


# Arguments are tint, texture key and engine shader kind.
SWATCHES={
 'linen':(TRIM,'',0),'lagoon':(TEAL,'',0),'lamp':('ffdc8e','',1),
 'brushed_silver':('ffffff','',4),'warm_gold':('ffd36b','',4),
 'crystal':('ccecff','',4),'ruby':('ff1330','',6),
 'oak':('ffc892',OAK,2),'deck':('fff6e9',FLOOR,2),
 'brick':('ffffff','red_brick_03',2),'lawn':('abc979','grass_path_2',2),
 'paving':('fff0d2','concrete_pavers_02',2)
}

def paint(mesh,m,material,cast=True):
 draw(mesh,m,*SWATCHES[material],cast)
