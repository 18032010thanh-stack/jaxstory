from fleet_assets import *
from props_cc import place
setup(288)
root=Path('proof');root.mkdir(exist_ok=True)
sheet=Image.new('RGB',(4*288,2*300),'#172846')
for i,role in enumerate(decisions):
    if i<4:fleet(role,I,5)
    else:place(decisions[role]['choice'],I,height=3)
    camera((0,1.36,0),7,29,22,lens=.92)
    im=Image.fromarray(render()).crop((0,118,288,390))
    sheet.paste(im,(288*(i%4),300*(i//4)))
    ImageDraw.Draw(sheet).text((5+288*(i%4),274+300*(i//4)),role,fill='white')
sheet.save(root/'fleet.jpg',quality=93)
(root/'summary.txt').write_text('7 models')
