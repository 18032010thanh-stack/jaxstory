# Bến Mây · Điểm đổi tiền · Bản hình V1

[Phim V2 Full HD đủ 52 cảnh](qa-fullhd/README.md) · [Bản thử 14 cảnh V2](qa-v2/README.md) · [Tải MP4 không tiếng](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-52-silent-v1/Ben-May-52-Silent.mp4) · [52 ảnh đã duyệt](../ben-may-52/README.md) · [Nguồn và giấy phép](../../CREDITS.md)

Phim dọc 720 × 1280, H.264, 30 khung hình/giây, dài 2 phút 59 giây. Các chữ trên bài kiểm tra, bảng giá và biển hiệu là chi tiết trong cảnh. Bản này không có lời thu, nhạc, hiệu ứng âm thanh hay phụ đề.

## Dựng hình

- [Bảng dựng](picture-plan.json) có 52 cảnh và 128 cú máy. Mỗi đoạn bắt đầu ở `start` và kết thúc ngay trước `end`. Số khung tính từ 0. Cột `approved` chỉ khung tham chiếu của bộ ảnh gốc.
- [Mốc diễn xuất](timing.py) dùng dữ liệu thời gian của 102 câu đã lưu trong dự án. Nhịp hành động được nội suy trong từng đoạn giữa các mốc. Chưa nghe đối chiếu bản thu ở bước này.
- [Máy quay và chuyển động](picture.py) dùng lại hình học 3D, nhân vật và mặt V1, ánh sáng ngày đêm và các động tác của tập. Với góc máy riêng của ảnh tĩnh, đường máy được kéo dài trong cú quay tương ứng.
- [Lượt thử](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52335141539) gồm 454 khung kiểm tra và ba đoạn chuyển động. Xem [tóm tắt](qa/proof.txt).
- [Lượt dựng phim](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52335760649) chia thành 20 phần trên GitHub Actions. [Bước ghép](assemble.py) kiểm tra thứ tự khung, nối các đoạn không mã hóa lại và giải mã cả phim để phát hiện biến động hình ảnh.
- [Kết quả](qa/report.json) ghi số khung thay đổi rất ít, các thay đổi lớn ngoài mốc cắt và SHA-256. [Kiểm tra tệp](verify.py) đối chiếu mã băm, số luồng, thời lượng và thời điểm của từng khung. Bản trên GitHub Release được tải lại để so từng byte.

Khi cần sửa, chọn cú máy theo số cảnh trong bảng dựng và xem cả phản ứng liền sau. Dùng [workflow thử](../../.github/workflows/ben-may-picture.yml) trước [workflow dựng](../../.github/workflows/ben-may-render.yml). Giữ lại bản cũ khi phát hành phiên bản mới.

## Đối chiếu hình

[16 bảng ảnh](qa/) lưu 384 khung đầu, giữa và cuối của 128 cú máy. [Các đoạn đã xem lại](qa/motion.jpg) theo thứ tự từ trên xuống gồm đoạn mở đầu, hai động tác giơ và hạ bài, hai góc tại nhà hàng, cảnh bánh mì, đoạn giữ máy ở bàn ăn và đoạn lia ngang ngoài phố. Các thay đổi mạnh trùng lúc máy xoay, lia hoặc khi giấy đi qua trước ống kính. Chuỗi thay đổi rất ít dài nhất là 6 khung, khoảng 0,2 giây.
