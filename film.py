from scene import *
sheet=Image.new('RGB',(6*162,6*288))
for j in range(34):
 im=shot(j+1,.54,j*2.33+.65)
 sheet.paste(im.resize((162,288)),(j%6*162,j//6*288))
sheet.save('out/scenes.jpg',quality=91)
