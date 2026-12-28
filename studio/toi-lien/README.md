# Tới liền! · Jax ở Bến Mây

[Tải phim](https://github.com/18032010thanh-stack/jaxstory/releases/download/toi-lien-jax-v1/Toi-lien-JAX-FullHD.mp4) · [Kịch bản theo vai](Kich-ban.md) · [Phụ đề](Toi-lien.srt) · [Mốc hình](shots.json) · [Nguồn tài nguyên](../../CREDITS.md)

Lỡ nói “tới liền” qua điện thoại là đứng ngay cạnh người gọi, tay cầm gì thì đem theo nấy. Jax thấy khó hiểu khi chiều nào má cũng lội bộ ra cổng trường đón mình.

## Bản hình

35 cảnh, 66 cú máy, 3.164 khung hình. Phim dọc 1080 × 1920 ở 30 khung hình/giây, dài 1 phút 45,47 giây. Không có luồng âm thanh. Lời kể và thoại đã nằm trong hình. Tệp SRT dùng cho biên tập, bật thêm khi xem sẽ trùng chữ. Thời gian đang theo nhịp đọc chữ trên màn hình, chưa khớp với bản thu.

## Dựng cảnh

- [Lời và nhịp cắt](story.py) dùng số khung từ 0. Mốc cuối mỗi đoạn là khung đầu đoạn sau. Giữ tối đa hai câu thoại hoặc lời kể trong mỗi cảnh. Jax xưng tôi khi kể, xưng con với má và ba.
- [Diễn xuất](action.py) dùng [Jax V1](../library/characters/jax/README.md), các vai Bến Mây, điện thoại, vịt bông, ba lô và ổ bánh mì từ thư viện. Phòng ngủ, cổng trường, quầy bánh mì, bàn ăn, tạp hóa, cửa nhà và đường phố ngày đêm đều dùng lại cảnh 3D có sẵn.
- [Lượt thử đầu](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52356079046) và [lượt thử sau chỉnh sửa](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52356612683) kiểm tra đầu, giữa và cuối mỗi cú máy. Lần hai chỉnh vị trí điện thoại, góc nhìn bàn ăn, phản ứng của hai má con và cách ngắt dòng.
- [Lượt dựng Full HD](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52356612888) chia thành 20 đoạn. [Bước ghép](join.py) đặt thời gian theo số khung, giải mã toàn bộ tệp rồi lưu [ảnh và báo cáo](qa/). [Điểm nối](qa/edges.jpg) và [kiểm tra thời gian](verify.py) dùng bản đã ghép.
