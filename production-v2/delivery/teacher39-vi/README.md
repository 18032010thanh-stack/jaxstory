# Thầy Duy quên tắt mic · Bản thử tiếng Việt

[Phim 1080p](TEACHER-39-VI.mp4) · [Phụ đề](TEACHER-39-VI.srt) · [Bản câm](TEACHER-39-VI-Mute.mp4) · [So sánh giây 2](02s-100pct.png) · [Bảng hình](Kiem-tra-VI.jpg) · [Số đo](qa-vi.json)

Tập dài 39,33 giây ở 30 khung mỗi giây. Giữ biểu cảm V1, vai Redhead, tư thế đứng đầu tập, góc máy và sách PA10. Cảnh sân trường dùng sáu mẫu Cycles, Open Image Denoise kèm thông tin vật liệu và pháp tuyến, hạt giống cố định. Đặt phụ đề sau khi lật ảnh. Mic bàn có đế xanh, cổ kim loại, lưới và vòng màu đồng. Giữ tọa độ máy phát trên áo và đèn đỏ.

## Các lỗi cần chặn

- Từ khung 55, cài đặt cũ chỉ dùng hai mẫu và tắt khử nhiễu. Phải kiểm tra cài đặt thực tế của mỗi tác vụ và so cả ảnh đã mã hóa. File 02s-100pct.png lấy cùng vùng tại khung 60, bên trái là bản cũ. Chỉ số trong qa-vi.json là độ lệch RMS so với ảnh lọc trên vùng ít chi tiết cùng tọa độ, không phải tỉ lệ nhiễu tuyệt đối.
- Từ khung 805 đến 820, dùng thời gian hiện tại cho đường máy. Tra đường máy của bản dài trực tiếp tại đây sẽ tạo bước nhảy khi bỏ 52 khung thêm. Không nội suy qua cú cắt vào đèn mic.
- Bản thử giọng dùng [Piper VAIS1000](https://huggingface.co/rhasspy/piper-voices/tree/8d2c956a41f53fda9e69322732b123196795ab29/vi/vi_VN/vais1000/medium) trên CPU GitHub, một giọng đọc nhiều vai. Dùng [TIGER](https://huggingface.co/audiojs/tiger-dnr) tách lời Anh khỏi tiếng nền của bản dự án. Có thể sót tiếng hoặc hiệu ứng bị suy giảm. Không dùng dịch vụ tạo giọng trả phí. Cần người nghe duyệt trước khi phát hành.
