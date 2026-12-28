# Tới liền! · Jax ở Bến Mây

[Tải phim V2](https://github.com/18032010thanh-stack/jaxstory/releases/download/toi-lien-jax-v2/Toi-lien-JAX-V2-FullHD.mp4) · [Bản đầu](https://github.com/18032010thanh-stack/jaxstory/releases/download/toi-lien-jax-v1/Toi-lien-JAX-FullHD.mp4) · [Kịch bản theo vai](Kich-ban.md) · [Phụ đề](Toi-lien.srt) · [Mốc hình](shots.json) · [Nguồn tài nguyên](../../CREDITS.md)

Lỡ nói “tới liền” qua điện thoại là đứng ngay cạnh người gọi, tay cầm gì thì đem theo nấy. Jax thấy khó hiểu khi chiều nào má cũng lội bộ ra cổng trường đón mình.

## Bản hình

35 cảnh, 66 cú máy, 3.164 khung hình. Phim dọc 1080 × 1920 ở 30 khung hình/giây, dài 1 phút 45,47 giây. Không có luồng âm thanh. Lời kể và thoại đã nằm trong hình. Tệp SRT dùng cho biên tập, bật thêm khi xem sẽ trùng chữ. Thời gian đang theo nhịp đọc chữ trên màn hình, chưa khớp với bản thu.

## Chuyển động V2

[Bản thử](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52372240519) và [bản Full HD](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52372240696) giữ lời, mốc cắt, mặt V1 và thời lượng. [Đường đi](travel.py) dùng chu kỳ bước R6 theo quãng đường, xoay người khi dừng, vung tay và chuyển hướng nhìn. Các cú dịch chuyển khi nói “tới liền” vẫn dùng cắt cảnh và phản ứng tiếp đất.

- 00:15 · Ba bước tới chỗ chú Tư.
- 00:33 · Jax đeo ba lô, vẫy tay rồi tới chỗ má.
- 00:43 · Hai má con đi qua tạp hóa và quầy bánh mì.
- 00:56 · Cả hai từ cửa bước vào nhà rồi quay sang nhau.
- 01:17 · Jax từ bên phải tới đón má trước tiệm cô Sáu.
- 01:25 · Hai má con bước ngang đường dưới đèn lồng.

[Kiểm tra chuyển động](check_travel.py) đọc [số đo](qa-v2/motion.json) của các vai dùng đường đi V2. Với các cảnh rộng được chọn, kiểm tra độ dời thân trong không gian và số cặp khung liên tiếp cùng chân trụ. Với cảnh băng ngang còn kiểm tra biên độ ngang của tâm thân trong khung. Số đo này không tính vật che khuất. Độ trượt là độ dời ngang lớn nhất giữa hai khung liên tiếp cùng chân trụ. Chỉ đo pha đặt chân, bỏ qua lúc bật nhảy. Mặt V1 đổi theo mốc, chưa khớp khẩu hình với bản thu.

Tâm thân Jax đi ngang 60,1% chiều rộng hình ở quầy rau, 82,6% ở quầy bánh mì và 44,4% khi đến đón má. Lúc xoay người ở cửa nhà, chân trụ Jax còn xê dịch tối đa 0,13634 đơn vị cảnh giữa hai khung.

[Ảnh kiểm tra](qa-v2/) · [Điểm ghép](qa-v2/edges.jpg) · [Báo cáo giải mã](qa-v2/report.json)

## Dựng cảnh

- [Lời và nhịp cắt](story.py) dùng số khung từ 0. Mốc cuối mỗi đoạn là khung đầu đoạn sau. Giữ tối đa hai câu thoại hoặc lời kể trong mỗi cảnh. Jax xưng tôi khi kể, xưng con với má và ba.
- [Diễn xuất](action.py) dùng [Jax V1](../library/characters/jax/README.md), các vai Bến Mây, điện thoại, vịt bông, ba lô và ổ bánh mì từ thư viện. Phòng ngủ, cổng trường, quầy bánh mì, bàn ăn, tạp hóa, cửa nhà và đường phố ngày đêm đều dùng lại cảnh 3D có sẵn.
- [Lượt thử đầu](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52356079046) và [lượt thử sau chỉnh sửa](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52356612683) kiểm tra đầu, giữa và cuối mỗi cú máy. Lần hai chỉnh vị trí điện thoại, góc nhìn bàn ăn, phản ứng của hai má con và cách ngắt dòng.
- [Lượt dựng Full HD V1](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52356612888) chia thành 20 đoạn. [Bước ghép](join.py) đặt thời gian theo số khung, giải mã toàn bộ tệp rồi lưu [ảnh và báo cáo](qa/). [Điểm nối](qa/edges.jpg) và [kiểm tra thời gian](verify.py) dùng bản đã ghép.
