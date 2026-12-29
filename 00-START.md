## Tiến độ Face V2

Chủ dự án đã yêu cầu tiếp tục. Face V2 đã qua bước ảnh chốt, đang chờ Actions xuất video. Demo chỉ dùng kênh misc_fx trong textures/Misc của MrXen0, giữ rig bố. Không ghép thêm các bộ mắt, mày và miệng rời.
Ưu tiên mẫu hay dùng trong ACTING_SYSTEM/DAILY.md. Mỗi động tác học một lần, ghi dụng ý và biến thể của JAX. Xem một lượt rồi dừng nếu ý đã rõ. Không cần giống từng khung.
Khi tiếp tục, đọc VISUAL_REVIEW/SKILL.md và ACTING_SYSTEM/SKILL.md. Dùng lab/v2/plan.json và workflow face-v2.yml. Đẩy thay đổi lab/v2/request.txt với giá trị preview để lấy ảnh chốt. Chỉ dùng render khi đã xem cặp ảnh, ghi biên bản và qua hai cổng. Xem bản ghép, chạy deliver trước khi gửi. Bản V1 giữ riêng.

# JAX Storytime · bàn giao diễn xuất Face V2

Đưa CODEX_PROMPT.txt cho Codex. Thư mục gốc của ZIP là ảnh chụp mã nguồn của nhánh studio/jax-storytime tại thời điểm bàn giao. Dùng bản clone nhánh đó để tiếp tục commit. Đọc ACTING_SYSTEM/SKILL.md rồi mở lô đầu trong handoff/QUEUE.csv.

## Việc đầu tiên

Giữ bản bữa tối cũ trong lab/review. Tiếp tục ở lab/v2, giữ nguyên lab/play.py. Phiên bản V2 trong tên Dad-Tank-V2.blend chỉ nói về tạo hình bố. Bản thử riêng lab/v2 đã có mã, chưa có ảnh duyệt Face V2. V1 đã dựng đủ 6 cú máy, nhưng mẹ cười còn hiền, miệng hai con ít thay đổi và cử chỉ không truyền đủ ý câu trả lời. Xem lab/review.md. Ba mục em bé HM014, HM020, HM026 vẫn chờ quan sát vì bị che.

| Khung tính từ 0 | Cụm | Điều phải thấy |
|---|---|---|
|0–15|D007|Jax cất lời khi bố đang ăn. Các vai hướng về người hỏi.|
|16–29|D008|Bố buông tay, mắt mở tròn. Em trai ngước theo trễ một nhịp.|
|30–46|D009|Mẹ cười đầy hàm ý rồi mới ra dấu.|
|47–64|D010|Bố hỏi lại. Chữ lớn và tay không che mắt.|
|65–76|D011|Nụ cười tắt trước khi mẹ giơ tay cảnh cáo.|
|77–92|D012|Bố đổi ý ngay. Giữ nét nghiến răng để chốt trò đùa.|

## Dữ liệu dùng ngay

- handoff/face/README.md ghi phiên bản, kênh, giới hạn và lối tích hợp. handoff/source/dinner/000.png đến 092.png là khung bên trái, theo giây 10 + số ảnh / 12. Không cần tải thêm để làm lô này.
- 630 PNG nhỏ trong handoff/source/overview tên 000 đến 629, thời gian bằng số ảnh chia 2. SRT tiếng Anh tự động có sai chữ. older-poses là ảnh trích trước đó, tên theo giây. older-notes.json chỉ để tham khảo, các đường dẫn âm thanh cũ không thuộc bài tập này. Không đóng gói MP4 gốc 60 fps vì vượt giới hạn chuyển tệp 32 MiB. Khi cần xem dày hơn, dùng bản người dùng đã tải lên Hv-AtzyrkmQ hoặc xin lại đúng đoạn thiếu. Không nội suy ảnh rồi coi là bằng chứng.
- handoff/QUEUE.csv liên kết từng ID với ảnh gần giữa nhịp để mở nhanh. Ảnh gợi ý không bảo đảm mọi vai đều hiện rõ. Các mốc ngoài bữa tối là xấp xỉ. Đọc từng cụm một, khởi đầu D007–D012, sau đó D001–D006 và D013–D137. Mỗi clip mới gắn đường dẫn theo ID, lưu các tư thế, chuyển động, nét mặt, tương tác và nhịp dừng có thể gọi lại. Một mục có thể gồm nhiều cử chỉ. Đừng xóa mục cũ khi tách nhỏ.
- 239 bản ghi HM gồm 20 mục đã dựng bằng mặt cũ (17 đã xem, 3 còn chờ), 214 mục hành động mới và 5 đoạn cắt bối cảnh. Không có mục Face V2 nào hoàn tất. 13 mục PIL của phim Puppet được đếm riêng. Khoảng trống thời gian bằng 0 không chứng minh đã đủ vai.
- ACTING_SYSTEM/ACTION_INDEX.json là dữ liệu chính. Giữ riêng trạng thái V2 theo ID, cập nhật đường dẫn bản dựng khi có bằng chứng. Trong kế hoạch mới ghi đủ cast, actors, query, intent, reaction, reason khi lặp hoặc giữ và adaptation khi đổi ngữ cảnh. Trước khi render chạy các lệnh ở dưới. Đổi file trong workflow riêng cho V2 trước khi kích hoạt, workflow acting-lab hiện vẫn dựng V1.

```sh
python3 ACTING_SYSTEM/validate_acting.py --find "giơ tay cao"
python3 ACTING_SYSTEM/validate_acting.py lab/plan.json
python3 ACTING_SYSTEM/test_gate.py
# Thay tên video phải bằng bản V2 mới, cùng 93 khung
bash lab/compare.sh handoff/source/dinner dinner-v2.mp4 dinner-v2-compare.mp4
```

Sau khi thay danh mục chạy --update, rồi kiểm tra kế hoạch vừa làm. Chỉ chuyển reviewed sau khi đã xem hình. Lưu lỗi vào ACTING_SYSTEM/LESSONS_LEARNED.md. Trạng thái reviewed thể hiện đã xem kỹ thuật, quyền duyệt sáng tạo thuộc chủ dự án.

## Bản thử bong bóng

handoff/bubble có MP4, ảnh, ZIP năm ảnh và mã ghép cũ. lab/bubble-v1.py là mã rig thử nghiệm, dùng đường dẫn tạm cũ. Ảnh 03 trong ZIP được phục dựng theo thông số trước. Không chạy lại bài này. Vấn đề là bàn tay đi qua mặt và bị chữ che, ngắt nhịp trò đùa. Có thể cắt thẳng tới tư thế đã giơ chữ. Cán ngắn là gợi ý thử, chưa phải thiết kế đã duyệt.
