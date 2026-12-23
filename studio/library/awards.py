"""Original studio milestone props. Origin at the centre, front toward +Z."""
from library.press import trophy, facets, ring, join
from library.materials import paint
from stage import T, S, Z, np, flat, font, lru_cache, texture, Image, ImageDraw

TIERS = {100000:'Silver', 1000000:'Gold', 10000000:'Diamond',
         50000000:'Custom', 100000000:'Red Diamond'}

@lru_cache(None)
def plaque_mesh():
    rings=[ring(*p) for p in [(1.04,1.30,.10,-.12),(1.09,1.35,.11,-.06),
                               (1.09,1.35,.11,.01),(1.03,1.29,.10,.08)]]
    tris=[]
    for a,b in zip(rings,rings[1:]):tris.extend(join(a,b))
    for i in range(24):
        tris.append((rings[0][i],rings[0][i-1],np.array([0,0,-.12])))
        tris.append((rings[-1][i-1],rings[-1][i],np.array([0,0,.08])))
    facets('creator_plaque',tris)

@lru_cache(None)
def engraving(goal,name):
    key='award_'+str(goal)+'_'+name
    im=Image.new('RGB',(800,234),'#18233d')
    pen=ImageDraw.Draw(im)
    size=76
    while size>22 and pen.textlength(name,font(size))>734:size-=2
    if not name.strip() or pen.textlength(name,font(size))>734:
        raise ValueError('Use a short channel name')
    pen.text((400,64),name,anchor='mm',font=font(size),fill='white')
    pen.text((400,161),f'{goal:,} SUBSCRIBERS',anchor='mm',font=font(48),fill='#ffdc88')
    texture(key,im)
    return key

def award(m,goal,name='Jax'):
    if goal not in TIERS:raise ValueError('Unknown award tier')
    if goal==100000000:
        trophy(m)
    elif goal==10000000:
        paint('silver',m,'brushed_silver')
        paint('bezel',m,'lagoon')
        paint('garnet',m,'crystal')
    elif goal==50000000:
        # A custom starburst on an enamel base for the studio's 50M prop.
        for i in range(4):
            paint('box',m@T(0,.25,0)@Z(i*45)@S(1.55,1.55,.21),'warm_gold')
        paint('silver',m@T(0,.27,.14)@S(.56,.71,.46),'lagoon')
        paint('garnet',m@T(0,.27,.17)@S(.78),'ruby')
        paint('box',m@T(0,-1.09,0)@S(2.32,.68,.69),'warm_gold')
        flat(m@T(0,-1.09,.35),2.08,.61,engraving(goal,name))
    else:
        plaque_mesh()
        metal='brushed_silver' if goal==100000 else 'warm_gold'
        paint('creator_plaque',m,metal)
        paint('silver',m@T(0,.36,.13)@S(.57,.57,.30),'lagoon')
        paint('ruby',m@T(0,.36,.12)@S(.66,.66,.47),metal)
        flat(m@T(0,-.71,.085),1.85,.54,engraving(goal,name))
