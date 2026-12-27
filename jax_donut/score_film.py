from score_sets import *
from cast_profile import actor, verify, CAST
import sys
verify(list(CAST))
setup(360)
Path('views').mkdir(exist_ok=True)
for i in ASSETS:load(i)
review=Image.new('RGB',(5*180,3*320))
for j,f in enumerate([lane,lambda:outlet('pho'),lambda:outlet('tea'),lambda:outlet('veg'),lambda:campus(False),lambda:home('living'),lambda:home('study'),lambda:home('dine'),lambda:home('class'),lambda:home('rest'),lambda:home('hair'),kitchen,lambda:campus(True),lambda:outlet('bread'),lane]):
    f()
    actor('jax',T(0,2.45 if j==6 else 3,0)@Y(20),'smile',arms=(54,20),sit=j==6)
    camera((0,3.85,0),7,14,4,lens=.67)
    review.paste(Image.fromarray(render()).resize((180,320)),(j%5*180,j//5*320))
review.save('views/sets.jpg',quality=94)
