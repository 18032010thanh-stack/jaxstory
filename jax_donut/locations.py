"""Vietnamese school wall plates, separate physical floor and foreground props."""
from art import Image, T, box, flat, texture
from stage import desk, chair

plates = ('board_wall', 'canteen', 'corridor', 'windows')
atlas = Image.open('school-ai.png')
for i, key in enumerate(plates):
    x = (i % 2) * atlas.width // 2
    y = (i // 2) * atlas.height // 2
    edge = atlas.width // 2
    texture(key, atlas.crop((x+4,y+4,x+edge-4,y+edge-4)))


def location(t, repeat_wall=False):
    key = plates[min(3, int(t // 4))]
    floor = ('f8dbaf','d9dce3','f6daab','f8dbaf')[plates.index(key)]
    for j in range(6):
        box(T(0,-.09,j*3.6-2.1),32,.18,3.6,floor,'wood',2,False)
    # A small gap behind the actors lets camera moves reveal physical depth.
    box(T(0,6,-3.65),40,12,.16,'f3dbab',cast=False)
    flat(T(0,5.65,-3.48),16,11.3,plates[0] if repeat_wall else key)
    box(T(0,11.42,4),36,.18,19,'fff4dc',cast=False)
    for side in [-1,1]:
        box(T(side*8.13,5.6,-3.22),.42,11.4,.77,'f0d79e')
        if key in ('board_wall','windows'):
            desk(side*5.65,-1.35)
            chair(side*5.65,-2.68)
            for i,c in enumerate(('ffb327','e0554d','4072cf')):
                box(T(side*5.7,2.59+.14*i,-1.42),1.23,.13,.86,c)
    if key=='canteen':
        box(T(0,2.76,-3.16),14,.15,.72,'448ec2')
    if key=='board_wall':
        box(T(0,2.91,-3.34),11.4,.11,.34,'aa7241')
