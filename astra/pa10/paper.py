"""Print art on the classroom desk and the signature register."""
from PIL import Image,ImageDraw,ImageFont
import math,random
rng=random.Random(76)
ink='#182c46';blue='#1359ac';red='#b62e31';paper='#fffcf1'
def text(x,y,t,n,c=ink):
    d.text((x,y),t,anchor='mm',fill=c,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n))
def rect(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
def page(title,number):
    global im,d
    im=Image.new('RGB',(1000,1120),paper);d=ImageDraw.Draw(im)
    rect(0,0,1000,107,ink)
    text(500,55,title,47,'white')
    text(500,1064,number,35,blue)
page('WESTVIEW    /    MATH TEST','SEE ME')
for j in range(5):
    rect(100,261+j*124,777,6,'#b4babe')
text(714,773,'F',365,red)
im.save('cover.png')
page('CÂU 10     /     1 ĐIỂM','để chứng minh bạn không phải là rô-bốt.')
text(500,176,'Chọn tất cả các ô có',52)
text(500,257,'ĐÈN GIAO THÔNG',75,blue)
for i in range(9):
    x=171+i%3*222;y=332+i//3*216
    rect(x,y,210,204,['#ace1f0','#ffdb9c','#bcdaff'][i%3])
    for j in range(5):
        h=rng.randint(38,93)
        rect(x+42*j,y+136-h,41,h,rng.choice(['#668498','#b36351','#528793','#ce985d']))
        for k in range(2):rect(x+42*j+7+17*k,y+142-h,9,13,'#ffedb7')
    rect(x,y+131,210,73,'#76af69')
    d.polygon([(x+80,y+131),(x+135,y+131),(x+195,y+204),(x+12,y+204)],fill='#525c68')
    if i in (0,4,5,7):
        rect(x+102,y+99,10,86,ink)
        d.rounded_rectangle((x+70,y+9,x+144,y+147),13,fill='#121e30')
        for k,col in enumerate(['#ff4234','#ffd732','#3bd380']):
            d.ellipse((x+90,y+18+42*k,x+124,y+52+42*k),fill=col)
    elif i in (2,3,8):
        rect(x+148,y+72,10,90,'#695333')
        d.ellipse((x+107,y+21,x+197,y+112),fill='#30854d')
    d.rectangle((x+6,y+6,x+34,y+34),'white',ink,3)
im.save('test.png')
page('WESTVIEW    /    SỔ LIÊN LẠC','VĂN PHÒNG HIỆU TRƯỞNG')
text(500,235,'GIẤY MỜI PHỤ HUYNH',68,red)
text(500,431,'DAVIS',99)
text(500,592,'Lý do     Chép bài',56)
rect(100,715,800,4,ink);text(500,799,'Phụ huynh ký tên',45)
rect(246,970,508,3,ink)
im.save('register.png')
