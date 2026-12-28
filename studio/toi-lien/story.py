"""One beat per shot. The shot ID also selects the 3D blocking."""
from pathlib import Path
import json

# Scene, shot, frame count, speaker, original Vietnamese line. | marks a line break.
ROWS = [
(1,'ring',45,'Jax kể','Ở xóm tôi,|nghe điện thoại'),
(1,'answer',53,'Jax kể','mà lỡ miệng nói|“tới liền” một cái…'),
(2,'pop',27,'Jax kể','Bụp!'),
(2,'rule',55,'Jax kể','Đứng kế bên|đứa gọi mình luôn.'),
(3,'duck',33,'Jax kể','Tay cầm cái gì,'),
(3,'duckface',36,'Jax kể','cái đó đi theo.'),
(4,'ben',54,'Ben','Ủa, mày đem vịt bông|đi học chi vậy?'),
(4,'schoolbag',37,'Ben','Cặp mày đâu?'),
(5,'bag',35,'Jax kể','Ở nhà.'),
(5,'record',72,'Jax kể','Con vịt này đi học|chuyên cần hơn tôi nữa.'),
(6,'bread',59,'Jax kể','Có bữa ba tôi|ghé mua ổ bánh mì.'),
(6,'sauce',50,'Ba','Chú Tư, xịt giùm tui|miếng tương…'),
(7,'momcall',49,'Má','Ông ơi, về ăn cơm!'),
(7,'ok',37,'Ba','Ờ, tới liền!'),
(8,'dinner',29,'Ba','…ớt.'),
(8,'chew',55,'Jax kể','Ổ bánh mì về tới nhà.'),
(9,'wait',50,'Jax kể','Chú Tư đứng ngó|cái tay trống trơn.'),
(9,'collect',57,'Chú Tư','A lô, anh Hai!|Mười lăm ngàn của tui?'),
(10,'oops',49,'Ba','Chết cha, tui tới liền!'),
(10,'back',31,'Jax kể','Bụp!'),
(11,'ticket',47,'Jax kể','Mười lăm ngàn một ổ,'),
(11,'return',37,'Jax kể','bao luôn khứ hồi.'),
(12,'gate',51,'Jax kể','Vậy mà chiều nào tan học,'),
(12,'momwait',55,'Jax kể','má cũng đứng đợi tôi|ngay cổng trường.'),
(13,'why',60,'Jax','Má ở nhà, a lô con|một cái là xong.'),
(13,'walkwhy',55,'Jax','Lội bộ ra chi cho cực|vậy má?'),
(14,'excuse',45,'Má','Tao có công chuyện.'),
(14,'come',28,'Má','Đi, con!'),
(15,'along',62,'Jax kể','Tôi để ý nghen,|ngang tiệm tạp hóa,'),
(15,'shop',38,'Jax kể','bả hổng vô.'),
(16,'stall',41,'Jax kể','Ngang tiệm bánh mì,'),
(16,'pass',42,'Jax kể','bả cũng hổng thèm ngó.'),
(17,'gossip',62,'Jax','À má, hổm|thằng Ben đi trễ.'),
(17,'lie',53,'Jax','Nó nói với cô|xe nó bể bánh.'),
(18,'which',40,'Má','Ủa, nó đi bộ mà?'),
(18,'laugh',54,'Jax','Đó! Cô cũng nói|y chang má!'),
(19,'home',50,'Jax kể','Về tới cửa,|tôi mới sực nhớ.'),
(19,'ask',50,'Jax','Ủa, công chuyện|của má đâu?'),
(20,'done',34,'Má','Xong rồi.'),
(20,'what',50,'Jax','Má có làm|cái giống gì đâu?'),
(21,'listen',66,'Má','Thì tao đi nghe mày|kể chuyện chớ chi.'),
(22,'flash',56,'Má','Ở nhà tao hỏi|bữa nay đi học sao,'),
(22,'normal',39,'Jax','Bình thường.'),
(23,'talk',56,'Má','Còn từ trường|về tới đây,'),
(23,'recess',73,'Má','mày kể muốn hụt hơi|mà chưa tới giờ ra chơi.'),
(24,'soft',45,'Jax kể','Tôi nín thinh.'),
(24,'reveal',51,'Jax kể','Thiệt ra mới hết|tiết một à.'),
(25,'tomorrow',52,'Jax kể','Bữa sau, má phụ cô Sáu|bán hàng.'),
(25,'close',74,'Jax kể','Vừa dẹp hàng, bả thấy tôi|đứng chình ình trước cửa.'),
(26,'pickup',37,'Má','Mày làm gì đây?'),
(26,'fetch',42,'Jax','Con đi rước má.'),
(27,'reverse',50,'Jax','Bữa nay bán buôn|sao má?'),
(27,'same',40,'Má','Bình thường.'),
(28,'steps',40,'Jax kể','Đi chưa được ba bước…'),
(28,'psst',38,'Má','Ê, mày!'),
(29,'debt',74,'Má','Mày nhớ cái bà mua thiếu|má chai nước mắm hông?'),
(29,'paid',42,'Jax','Nay bả trả rồi hả?'),
(30,'credit',53,'Má','Hông. Bả đòi đổi qua|nước tương.'),
(31,'phone',49,'Jax kể','Đúng lúc đó ba gọi.'),
(31,'where',47,'Ba','Hai má con tới đâu rồi?'),
(32,'almost',29,'Jax','Dạ, tới…'),
(32,'stop',27,'Jax kể','Xém!'),
(33,'slow',60,'Jax','Ba ăn trước đi,|tụi con đi bộ về.'),
(34,'cont',57,'Jax','Ủa, chai nước mắm|còn nguyên hông má?'),
(34,'tag',36,'Má','Nguyên cái chai.'),
(35,'half',64,'Má','Nước mắm|còn phân nửa!'),
]
FPS=30
ROOT=Path(__file__).resolve().parent
SHOTS=[]
for i,(scene,name,count,who,line) in enumerate(ROWS):
    start=SHOTS[-1]['end'] if i else 0
    SHOTS.append(dict(scene=scene,name=name,start=start,end=start+count,who=who,line=line))
TOTAL=SHOTS[-1]['end']
def ts(f):
    ms=round(f*1000/FPS)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
def export():
    assert len({r['name'] for r in SHOTS})==len(SHOTS)
    assert set(range(1,36))=={r['scene'] for r in SHOTS}
    assert all(sum(s['scene']==i for s in SHOTS)<=2 for i in range(1,36))
    srt=[];text=['# Tới liền!','', 'Bến Mây · Jax kể · Bản dựng hình không tiếng','']
    for i,r in enumerate(SHOTS,1):
        raw=r['line'].replace('|','\n')
        srt.extend([str(i),ts(r['start'])+' --> '+ts(r['end']),raw,''])
        if i==1 or SHOTS[i-2]['scene']!=r['scene']:
            text.extend([f"### Cảnh {r['scene']:02} · {ts(r['start'])[3:8]}",''])
        text.extend([f"**{r['who']}**　"+raw.replace('\n',' '),''])
    (ROOT/'Toi-lien.srt').write_text('\n'.join(srt))
    (ROOT/'Kich-ban.md').write_text('\n'.join(text))
    (ROOT/'shots.json').write_text(json.dumps(SHOTS,indent=1,ensure_ascii=False)+'\n')
    print(len(SHOTS),TOTAL,TOTAL/30)
if __name__=='__main__':export()
