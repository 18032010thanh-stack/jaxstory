# TEACHER V2 · Bản đủ 11 cảnh

[Bản lật ngang 1080p](TEACHER-V2-Blazer-Mirror.mp4) · [Phụ đề V1](TEACHER-V1-on-V2.srt)

Ghép đủ tập trước khi lật hình. Chèn từng từ V1 sau cùng để chữ đọc xuôi. Không dùng lại cảnh đã có chữ V2.

- [Phim dọc 1080 × 1920](TEACHER-V2-Blazer-Full.mp4) · [Đối chiếu ba cột](TEACHER-V2-Blazer-Compare.mp4) · [Điện thoại, bỏ tiếng và phụ đề](TEACHER-V2-Blazer-Mute.mp4)
- [Đối chiếu màu ở ba mốc](Light-00-03-13.jpg) · [Các khung lân cận](Light-continuity.jpg) · [Bảng khung hình của 11 cảnh](Scenes.jpg) · [Kết quả kỹ thuật](master.json)

## Trang phục đã đổi

Giữ nguyên toàn bộ tạo hình cậu học sinh chính Lead. Thầy Davis mặc blazer đỏ rượu vang, ve áo sẫm, sơ mi ngà, cà vạt vàng, có khăn túi và khuy đồng. Không quay lại áo len xanh hoặc chỉ đổi màu áo len. Giữ tay đổi sắc đúng lúc hoảng hốt. Giữ họa tiết V1 cho bạn học, giảm độ rực thân áo 12%. Đổi màu bìa sách và vở. Vỏ bộ đàm xanh cổ vịt, kẹp kim loại màu vàng, đèn hoạt động vẫn đỏ. Bảng màu trong costume.py thay vật liệu từng vật thể, không đổi màu hàng loạt theo vùng ảnh.

## Ghi chú lỗi cần tránh

Bản thử 15,10 giây bị tối ở đầu lớp, ngoại cảnh sân trường và lúc Davis hoảng hốt. Bản dựng trước dùng cùng cách xử lý cho mọi ngoại cảnh và chưa đo riêng chủ thể sau khi đổi bố cục. Nền sáng có thể làm số trung bình cả hình cao dù mặt nhân vật vẫn tối. Khi sửa màu, đối chiếu cả mặt, tóc đen, áo trắng và nền với bản gốc trên cùng nhịp hành động.

| Mốc bản thử | Mốc tập đủ | Khung V2 tại 30 fps | Cách xử lý |
|---|---|---|---|
| 00,00 s | 00,00 s | 0 | Nâng vùng tối ở tóc, áo và cạnh mặt. Giảm tác động lên nền đã sáng. |
| 03,00 s | 03,00 s | 90 | Nâng trung độ sân trường, giữ đỉnh sáng của lửa và màu áo. |
| 13,00 s | 34,00 s | 1020 | Nâng sáng khuôn mặt khi phát hiện mic, giữ đèn đỏ nổi bật. |

Đối chiếu thêm giây 13 của tập đủ ở khung 390. Tập đủ có 1.480 khung trong 49,33 giây. Các mốc của bản cắt thử gồm cảnh 1, 5 và 8 phải đổi về thời gian tập đủ trước khi chỉnh. Không căn bằng số giây đơn thuần.

### Kiểm tra cho lần sau

1. Giữ nguyên diễn viên, rig, nét mặt gốc, đạo cụ, bối cảnh, 184 từ thoại và nhịp lộ thông tin. Dùng góc máy đã duyệt ở cảnh 1, 5, 8. Khi đổi góc phải xem lại hướng mắt, cổ tay, công tắc, LED và số điểm chỉ hiện sau khi giấy đáp.
2. Dùng đường cong cố định trong từng góc liên tục để tránh sáng tối nhấp nháy. Sau mã hóa đo cả khung và vùng giữa khung. Ảnh đối chiếu theo thứ tự Gốc, Trước, Sau. Trong master.json, mỗi dãy ghi trung bình khung, trung bình vùng giữa, phân vị 10/50/90 của vùng giữa và phần trăm điểm ảnh có độ sáng từ 250 trở lên.
3. Chặn đồng bộ nếu ba mốc không nâng được vùng giữa hơn 4 đơn vị hoặc tỷ lệ gần trắng tăng từ 2 điểm phần trăm. Ở khung 90 và 1020, độ sáng vùng giữa cũng phải gần gốc hơn. Đây là kiểm tra hồi quy, không thay cho xem diễn xuất. Chỉ dùng các ngưỡng này với bản dựng đã khóa.
4. Xem liên tục bản điện thoại không chữ, không tiếng trước khi đọc ý đồ. Người xem độc lập kể lại nguyên nhân, hành động, phản ứng và điểm gây cười. Xem lại có phụ đề. Duyệt nghe trên tai nghe và điện thoại riêng. Không tự gán đạt các mục cảm thụ bằng kết quả kỹ thuật.
5. Giữ đường tiếng Gốc từ bản đối chiếu do chủ dự án đã cung cấp. Sáu khoảng diễn thêm giữ các khoảng nghỉ của bản duyệt. Không tổng hợp nhạc, thoại hoặc hiệu ứng bằng mã. Không đăng tệp gốc rời hay thư viện âm thanh.
6. Dựng Blender, ghép, chỉnh màu và kiểm tra toàn phim trên GitHub Actions. Chạy song song theo cảnh, chỉ dựng lại cảnh thay đổi. Giữ master, phim đối chiếu, phim câm, mã dựng, dấu kiểm tra và ghi chú cùng nhánh. Giữ nguyên V1 và bản thử đã duyệt.

[Mã dựng](../../source/teacher-v2/camera/) · [Kiểm tra kỹ thuật bản đối chiếu](compare.json) · [Kiểm tra bản câm](mute.json)

### Lỗi vị trí máy đã chặn

Khi thay ma trận quay của Blender, giá trị translation đọc trực tiếp cũng có thể đổi theo ma trận. Ở lần thử nội bộ đầu, máy ở cảnh 10 đã nhảy về gần gốc tọa độ. Luôn chụp bản sao vị trí trước khi quay. Kiểm tra vị trí thế giới sau cập nhật bằng vị trí ban đầu cộng độ dịch đã duyệt, sai số dưới 0,0002 đơn vị Blender. Với tám cảnh mới, độ dịch bổ sung không vượt 0,7 đơn vị. Loại bỏ bản dựng sai, không tái sử dụng các tệp tạm của lần đó.

### Khôi phục khi máy dựng mới bị lỗi

Nếu máy dựng không tải được Blender 4.3.2, dùng bản sao phát hành đã kiểm tra SHA-256 trong install.sh. Không bỏ qua kiểm tra mã. Khi thay 41 khung diễn phản ứng ở cảnh 3, tạo đầy đủ cả thư mục cha của earlier/03 trước khi sao lưu. Giữ từng kết quả đã đạt theo mã lần chạy. Chỉ chạy lại phần bị thiếu, sau đó kiểm tra đúng đủ 1.480 khung ở lần ghép.
