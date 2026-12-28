# Điểm đổi tiền ở Bến Mây · Bản hình V2 Full HD

[Tải phim 52 cảnh](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-52-v2-fullhd-silent/Ben-May-52-V2-FullHD-Silent.mp4) · [Bảng dựng](../fullhd-plan.json) · [Tài nguyên và giấy phép](../../../CREDITS.md)

Phim dọc 1080 × 1920, H.264, 30 khung hình/giây. Tổng cộng 5.370 khung, dài 2 phút 59 giây. MP4 chỉ chứa một luồng hình. Không ghép lời, nhạc, hiệu ứng âm thanh hoặc phụ đề. Chưa đối chiếu với bản thu.

## Ghép 52 cảnh

- [14 cảnh đã duyệt](../qa-v2/README.md) chiếm 1.589 khung hình với 61 cú máy. Mốc diễn xuất tính theo số khung tuyệt đối trong phim.
- 38 cảnh còn lại chiếm 3.781 khung hình với 88 cú máy của [phim nền](../README.md). Cảnh 46 và 47 dùng cùng màu cá chiên như cảnh 45.
- [Mã ghép](../fullhd.py) giữ mốc đầu và cuối từng cảnh. [Lượt render](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52343363162) dựng từ cảnh 3D ở 1080 × 1920 với nhân vật và mặt V1. [Mã nối](../assemble.py) ghép 20 phần, giữ nguyên dữ liệu hình đã mã hóa và đặt thời gian theo số thứ tự từng khung.

## Kiểm tra

- [Cảnh 1–18](seams-1.jpg) · [Cảnh 18–35](seams-2.jpg) · [Cảnh 35–52](seams-3.jpg). Mỗi cặp ảnh đặt khung cuối cảnh trước bên trái và khung đầu cảnh sau bên phải.
- 19 bảng ảnh từ [bảng đầu](final-00.jpg) đến [bảng cuối](final-18.jpg) lưu 447 khung đầu, giữa và cuối của 149 cú máy. [So sánh](comparison.json) ghi sai khác trung bình trên thang 0–255 ở kích thước thu nhỏ và 10 giá trị lớn nhất, lần lượt theo sai khác, số cảnh và số khung.
- [Báo cáo giải mã](report.json) ghi các khung biến động mạnh ngoài điểm cắt, khung thay đổi rất ít và SHA-256. [Kiểm tra tệp](../verify.py) xác nhận kích thước, số luồng và thời gian của từng khung. [Đối chiếu phim](../check_edit.py) so khung hình thu nhỏ với bản V1 và bản thử V2 theo lịch dựng trước khi phát hành.
