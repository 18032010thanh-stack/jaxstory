# Jax Family · Thư viện mini 01

## Hướng dẫn AI dựng âm thanh

Đọc index.csv để chọn file theo hành động. Chỉ dùng khi có quyền sử dụng nguồn. Gói này được cắt từ bản ghi người dùng gửi, mã AvzKj-SDf6s. Không có âm mới tạo bằng mã. Bản ghi gốc trộn giọng, tiếng động và nhạc. Các clip được lấy từ tín hiệu trái trừ phải, giảm dải cao ở phần nền, cắt mềm hai đầu và lưu mono FLAC 44,1 kHz. Cả bảy đoạn đã được nghe thử. Chúng vẫn có thể còn âm nền, tiếng lạo xạo hoặc vệt giọng, đặc biệt khi nghe riêng. Không gắn nhãn stem sạch hoặc nhạc miễn bản quyền.

| File | Ưu tiên | Cách đặt |
|---|---|---|
| NF02 | Phản ứng tập thể, tiếng ồ ngắn | Cho tiếng bật lên sau khi nhân vật phát hiện sự cố khoảng 2–3 khung hình. Đoạn đầu có âm xì nhẹ. |
| NF05 | Tiếng xẹt sắc | Đặt đầu clip ngay lúc vật giật mạnh hoặc cắt cảnh bất ngờ. Có đuôi âm trầm. |
| NF06 | Tiếng rung trầm | Đặt đầu clip sớm hơn cú nhấn 0,20 giây. Nếu trùng giọng trầm, giảm thêm 4 dB. |
| NF01 | Giới thiệu | Dùng dưới câu mở. Hạ dần khi khán giả đã hiểu tình huống. |
| NF03 | Chuẩn bị hé lộ | Dùng cho cảnh ngắn. Cắt trước lời bật mí. |
| NF04 | Đối thoại | Nền nhẹ, ưu tiên khi có người nói liên tục. |
| NF07 | Kết | Hạ trước câu chốt rồi kết tự nhiên. |

### Quy trình

1. Chọn một nền cho mỗi đoạn. Bốn nền bị lọc tối và có màu âm tương tự. Không chồng lên nhạc khác, không lặp tự động, không dùng làm nhạc độc tấu. Khi cần nối hãy nghe nhịp và thử crossfade 80–150 ms.
2. Gain trong index.csv là mức giảm ban đầu so với tệp. Nghe cùng thoại rồi điều chỉnh để tiếng nói luôn rõ. Giảm nền thêm 5–8 dB trước câu gây cười khoảng 0,1 giây. Mở lại sau khoảng nghỉ 0,2–0,4 giây.
3. Đặt tối đa một điểm nhấn cho một hành động. Nếu có tiếng lạ hoặc âm tiết thừa, bỏ cue. Hai tiếng trượt khoảng 19,8 và 22,8 giây có trong bản trộn nhưng không nổi rõ sau khi khử kênh giữa. Không lấy cả câu thoại để thay.
4. Ghi vào nhật ký tên cảnh, thời điểm, file, điểm vào, gain và lý do. Ở 30 fps, 1 frame tương ứng 1.470 mẫu nguồn hoặc 1.600 mẫu sau chuyển sang 48 kHz. Đổi tần số lấy mẫu bằng resample, không đổi tốc độ.
5. So sánh khi bật và tắt nền. Nghe lại bằng loa nhỏ để phát hiện lời cũ. Không tự ghép giọng nhân vật nguồn vào tập mới.

### Ví dụ cho Teacher 50 giây

Thử NF01 ở 0,0 giây, hạ khi đến câu “Mời phụ huynh”. Đặt NF02 ở 10,07 giây nếu cảnh quay đầu đủ mạnh. Đặt NF06 ở 32,93 giây để nhấn vào đèn mic ở 33,13 giây. Để câu “ba gửi” có khoảng trống. Đây là gợi ý dựng, chưa thay đổi video Teacher.
