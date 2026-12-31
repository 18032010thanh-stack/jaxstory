# TEACHER V2 · Máy quay và ánh sáng

[Phim và báo cáo](../../../delivery/teacher-camera/) · [Ghi chú lỗi cần tránh](NOTES-VI.md)

Bản thử 453 khung đã khóa cú máy xoắn 16° dừng ở nét cau mặt, máy chạy theo tờ bài số 08 đến chân cầu thang và dolly zoom khi Davis phát hiện mic. Bản đủ giữ cả ba, áp dụng các chuyển động máy nhỏ trên các cảnh còn lại và hiệu chỉnh sáng theo góc quay. Cả hai dùng cùng diễn viên, rig, chuyển động vật thể, lời thoại và nhịp truyện. Bản mới có nhận diện BLAZER. Cậu học sinh chính giữ nguyên toàn bộ diện mạo. Các vai còn lại và đạo cụ có vật liệu riêng theo costume.py.

## Cách dựng lại trên GitHub

Dùng nhánh `studio/teacher-v2-full-camera`. Mỗi lần chỉ cập nhật một tệp điều khiển trong thư mục này và đẩy commit. Kiểm tra riêng các báo cáo, không đưa clip thử vào bản chính khi chưa duyệt.

1. Cập nhật `RENDER` để chạy ma trận cảnh. Dòng đầu là mảng JSON các số cảnh, ví dụ `[1,12,13,14,5,8]`. Nếu các tệp tạm trên Actions đã hết hạn, dùng toàn bộ `[1,12,13,14,2,3,4,5,6,7,8,9,10,11]`. Cảnh 1 chia bốn phần nội bộ 1, 12, 13 và 14 để chạy song song, sau đó xem trọn cảnh. Các runner dựng từ nguồn V1 ghim theo commit, áp dụng chuyển động V2, kiểm tra bản đồ khung và xuất hai video từng cảnh. Không gọi mã tạo âm. `path.json` lưu tâm tờ giấy lấy từ cảnh 3D, được kiểm tra lại khi dựng.
2. Chờ ma trận hoàn tất. Ghi mã lần chạy vào `ASSEMBLE` ở hai dòng `approved` và `native`. Nếu vừa dựng lại toàn tập, ghi cùng một mã cho cả hai dòng. Nếu chỉ sửa vài cảnh, chọn lần dựng đủ làm nền và lần sửa làm lớp thay thế. Nếu cần lấy một phần bổ sung, thêm dòng `pickup` chứa mã lần chạy đó. Tất cả các nhóm tệp phải phủ đủ 11 cảnh, kể cả bốn phần ghép lại thành cảnh 1. Chỉ cập nhật ASSEMBLE khi đã có quyền đồng bộ.
3. Ba runner hoàn thiện phim dọc, đối chiếu và bản câm song song. `master.py` kiểm tra khung hình, dấu thời gian, mẫu âm nén và báo cáo màu sau mã hóa. Bước sync chỉ ghi vào `production-v2/delivery/teacher-camera` trên nhánh này sau khi tất cả kiểm tra kỹ thuật đạt.
4. Mở [ghi chú](NOTES-VI.md) trước khi đổi ánh sáng. Bản gốc để đối chiếu nằm trong tệp ba cột có sẵn trên nhánh. Lúc đối chiếu màu từ đầu, dùng `chart.py` và trỏ workflow chart đến lần dựng có cảnh 1, 5 và 8. So sánh bố cục khác nhau bằng cả vùng mặt lẫn toàn khung.

## Các lần dựng mốc

- [Ba cảnh đã duyệt](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52931148365)
- [Toàn bộ cảnh thay trang phục](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52935009106)
- [Đo và so sánh các mức nâng sáng](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52933671128)

- [Bổ sung cảnh 2 và đoạn sân trường](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52954411285)
- [Bổ sung cảnh phản ứng](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52954689338)
