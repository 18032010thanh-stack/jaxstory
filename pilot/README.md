# Bố bị giật dây · Đợt 1

**[Chuẩn môi trường hiện hành và 3 cảnh mẫu](../docs/environment.md)** · Áp dụng khi dựng cảnh mới. Bộ ảnh Workbench và video 30 giây lưu lại giai đoạn thử trước.

[Video 30 giây](../review/JAX-Puppet-Pilot-30s.mp4) · [Phụ đề tùy chọn](../review/Pilot-EN.srt) · [Lời thoại 18 cảnh](English-script.md) · [Bản đọc máy](takes/English.mp3) · [Mốc 193 câu](takes/Timing.csv) · [Phụ đề bản đọc](takes/English.srt)

Đây là bốn đoạn thử ghép theo thời gian, có bước nhảy từ sân nhà sang căn cứ. Cảnh dài giải thích chiếc khiên và bản sao chưa nằm trong bản thử. Chờ duyệt trước khi làm phim dài.

| Giây | Xem gì | Điểm cần xem lại khi sản xuất dài |
|---|---|---|
| 0–10 | Tem chuối và mắt bố | Bố gạt tay Jax. Kiểm tra hướng nhìn, cú rơi của chuối sau góc cận |
| 10–17 | Robot, cú đánh, Dave | Echo chỉ hiện tay và tất. Thử lực kẹp và nắm đấm ở góc ngược. Gạch vỡ ở cảnh cắt riêng |
| 17–21 | Khóa bật và xe bay | Chưa mô phỏng va chạm các mảnh đai |
| 21–30 | Dây đứt, bố đặt Jax xuống, nghe tim | Cần kiểm tra góc ngược khi rút tay, khóa đầu gối và tiếp xúc tai ở các góc mới |

## Tái dựng

- Dùng Blender 4.3.2 Workbench. Quy trình trên GitHub Actions chỉ đọc nhánh Storytime. Các job đóng gói và ghép có quyền ghi lên chính nhánh này. Mã lấy mẫu chuyển động trong motion.py và take.py. Đây là dựng theo thời gian bằng Python, chưa bake đường chuyển động vào 9 tệp Blender tĩnh.
- Mốc 24 fps. Một số chuyển động chậm giữ hai khung cho mỗi tư thế. Các tiếp xúc nhanh được lấy mẫu ở 24 fps. Các bản chưa ghép trong takes dùng để sửa từng phần riêng biệt.
- Bản đọc máy dùng [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx), model v1.0 và giọng có sẵn, không sao chép giọng từ video. read.py ghi lại phân vai. Nhạc và tiếng nguồn không nằm trong bản thử. mix.py chọn 14 câu từ MP3 theo mốc CSV và phối tiếng động mới từ thư viện JAX studio/foley, các tập 06, 06v2, 07v2, 09, 10, 11, 14, 15, 16, 17 cùng hiệu ứng tổng hợp. Đây là bản thử nhịp, chưa phải diễn giọng chính thức.
- finish.sh dùng FFmpeg, NumPy và SciPy. Dùng một lần chạy [finish] trên GitHub Actions sau khi thay pilot/request.json để ghép lại từ các bản đã lưu. Không chạy lại toàn bộ Blender khi chỉ sửa âm thanh.
