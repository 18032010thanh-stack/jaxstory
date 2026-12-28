# Điểm đổi tiền ở Bến Mây · Duyệt hình V2

[Tải video 14 cảnh](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-14-v2-review/Ben-May-14-V2-Silent.mp4) · [Phim nền V1](../README.md) · [Nguồn và giấy phép](../../../CREDITS.md)

Bản thử dọc 540 × 960, 30 khung hình/giây, dài 52,97 giây. Có 61 cú máy, tổng cộng 1.589 khung hình. Giữ nhân vật và mặt V1. Không có âm thanh hoặc phụ đề. Chưa ghép vào phim 52 cảnh và chưa xuất Full HD.

## Mốc xem

Mỗi dòng mở một bảng ảnh với ba khung đầu, giữa và cuối cho từng cú máy. Cột thời gian ghi phút, giây và phần trăm giây. 14 cảnh nối trực tiếp trong bản thử nên có chỗ nhảy qua phần truyện nằm ở 38 cảnh còn lại. Mỗi cảnh giữ nguyên thời lượng trong phim nền.

| Cảnh | Bản thử | Phim nền | Điểm cần xem |
|---|---:|---:|---|
| [02 · Bài Toán 3 điểm](c02.jpg) | 00:00,00 | 00:03,47 | Theo tay Ben đưa bài sang cô Ba sau cận tô phở. |
| [07 · Máy báo thiếu tiền](c07.jpg) | 00:04,17 | 00:23,67 | Tách màn hình đỏ khỏi nhịp ba nhận ra số dư. |
| [08 · Chỉ về phía bếp](c08.jpg) | 00:06,93 | 00:26,43 | Từ ánh nhìn của nhân viên theo tay chỉ đến cửa bếp. |
| [10 · Gặp sếp ở bồn rửa](c10.jpg) | 00:09,83 | 00:32,97 | Đổi sang hai góc gần. Quan sát lúc sếp dừng rửa và quay đầu. |
| [13 · Túi rác và hai giờ ngoài phố](c13.jpg) | 00:13,60 | 00:43,67 | Túi đi theo tay ba. Đồng hồ chợ chạy nhanh trước khi máy trở lại câu chuyện. |
| [18 · Cả xóm tránh cây bút](c18.jpg) | 00:18,60 | 01:02,30 | Bút xuất hiện trước ánh mắt cô Sáu và cảnh người lớn tản ra. |
| [21 · Hai bữa cơm](c21.jpg) | 00:22,23 | 01:14,27 | Đổi nồi thức ăn sang mì bằng cùng một góc máy, rồi nhìn phản ứng của Jax. |
| [24 · Thối lại bài Văn](c24.jpg) | 00:26,37 | 01:24,10 | Theo tờ 10 vào quầy, tay nhấc ly và tờ 6 đi ngược về Jax. |
| [25 · Hạt trân châu](c25.jpg) | 00:31,10 | 01:28,83 | Quan sát ống hút, ánh mắt và nhịp Jax rút ly ra khi giật mình. |
| [29 · Ai đã viết bài?](c29.jpg) | 00:36,47 | 01:43,93 | Từ cuốn tập của em đến tờ 6 điểm và hình má viết bài. Cảnh hồi tưởng thay cho lời giải thích. |
| [33 · Ba bị phạt](c33.jpg) | 00:39,77 | 01:56,30 | Cô chỉ vào góc lớp. Ba khoanh tay, quay đầu nhìn lén. |
| [45 · Bữa cá chiên](c45.jpg) | 00:43,10 | 02:35,03 | Giữ kết quả Hóa 6 điểm. Màu cá vàng hơn và máy cắt về phản ứng Jax. |
| [50 · Đề Văn của em](c50.jpg) | 00:46,70 | 02:49,33 | Cận đề bài khi em quay lại trước khi máy chuyển về Jax ở cửa. |
| [52 · Ben và bí mật con vịt](c52.jpg) | 00:48,97 | 02:55,00 | Từ bài Văn sang Ben và cả nhóm. Kết lại gần mặt Jax. |

## Thay đổi và kiểm tra

1. [Bảng máy quay](../cuts_v2.py) đặt lại cỡ cảnh, hướng nhìn và vị trí cắt. Số khung trong mỗi cảnh tính từ 0.
2. [Diễn xuất](../retake.py) đổi hướng đầu và thời điểm phản ứng, giữ bộ mặt V1. Kiểm tra nét mặt ngay sau khi nhân vật nhìn thấy vật quan trọng.
3. Kiểm tra tay cầm túi, đường đi của cây bút và lúc Jax hạ ly. Đợt sửa cuối chỉnh riêng ống hút ở cảnh 25 và góc hồi tưởng ở cảnh 29.
4. Xem nhịp cắt từ nguyên nhân sang phản ứng. Cảnh 21 dùng hai bữa cùng góc máy để thấy ngay món ăn thay đổi.
5. Dùng độ sâu để giảm sáng và làm mềm hậu cảnh, nâng sáng chủ thể. Cá chiên ở cảnh 45 có màu vàng ấm hơn.
6. [Dựng 14 cảnh](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52341013070) rồi [thay riêng cảnh 25 và 29](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52341576420). [Kết quả](report.json) lưu vị trí đầu mỗi cảnh, thay đổi lớn ngoài điểm cắt, khung gần như đứng yên và SHA-256. [Kiểm tra video](../verify_trial.py) đối chiếu mã băm, số luồng và thời gian từng khung.

## Bước 7 · Chờ duyệt hình

Sau khi chủ dự án duyệt, ghép 14 cảnh vào lịch hình 52 cảnh của [phim nền](../picture-plan.json). Khi dựng ở 1080 × 1920, đặt cả chiều rộng của bộ dựng và kích thước đầu vào bộ mã hóa theo độ phân giải mới. Dùng `retake.frame(i, absolute_frame)` khi `i in CAM`, các cảnh còn lại giữ đường dựng V1. Không phóng lớn bản thử. Kiểm tra hai phía mỗi điểm nối, nhất là màu cá qua cảnh 45–47 và độ sáng nền. Giữ 5.370 khung ở 30 khung hình/giây. Chỉ xuất hình.
