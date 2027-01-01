# Dựng theo thay đổi trên GitHub

Dùng nhánh `studio/teacher39-family`. Đẩy mã hoặc dữ liệu trong `production-v2/source/teacher-v2` như thường lệ. [Theo dõi workflow chính](https://github.com/18032010thanh-stack/jaxstory/actions/workflows/teacher-full.yml?query=branch%3Astudio%2Fteacher39-family). Trong **plan**, xem danh sách phần cần dựng và quyết định có tạo giọng hay ghép phim. Không cần điền ID vào ASSEMBLE.

| Thay đổi | Việc GitHub thực hiện |
|---|---|
| Sửa một nhánh camera `n == 12` trong lens.py | Kiểm tra và dựng phần 8 |
| Đường bay tờ bài trong path.json | Phần 5 |
| Đổi Cycles trong exterior.py | Các phần 4, 10, 11, 12, 13, 14 có ngoại cảnh |
| Chữ AUF SENDUNG trong bảng dịch | Phần 2 và 11 |
| Chỉnh cách vẽ phụ đề | Chỉ ghép bản có chữ |
| Sửa câu thoại trong vi/lines.tsv | Dùng lại bản đọc còn trong bộ nhớ đệm, phối âm và đặt lại phụ đề. Không mở Blender. |
| Chỉnh phối âm mà không đổi lời, hình hay mốc phụ đề | Sao chép luồng hình hiện tại, thay tiếng và kiểm tra lại |
| Thay logic chung, tài nguyên dùng chung hoặc chưa xác định được phạm vi | Dựng mọi phần có thể bị ảnh hưởng |
| Không đổi đầu vào của video | Không kiểm tra Blender, không dựng, không ghép |

Mỗi phần dùng một runner để cài đặt, nạp dữ liệu, chạy thử đúng nhóm khung rồi dựng khi đạt. Các phần và giọng chạy song song. Cảnh mở đầu chia thành 1, 12, 13, 14. Các cảnh 2–11 trùng số phần. Biến n trong mã là số kịch bản Blender, không phải số cảnh. Xem JOBS trong plan.py.

**Đảm bảo đầu ra.** Tất cả thay đổi được so với last.json của lần xuất thành công gần nhất. Lần đầu nhập mốc từ tập thầy Duy, không thay video. GitHub lưu đầu vào dưới tên teacher-inputs tối đa 90 ngày, tùy cài đặt kho. Khi mất gói tổng, hệ thống thử phục hồi từng phần từ lượt dựng gốc. Nếu phần nào hết hạn, chỉ tạo lại phần thiếu khi cần ghép. Bộ nhớ đệm giọng bắt đầu từ lần tạo tiếng tiếp theo, có thể bị GitHub thu hồi. Không đưa tệp tiếng tách rời vào nhánh.

**Quyền ghi.** Chỉ publish được ghi lên nhánh này sau khi kiểm tra tệp, đủ 1.180 khung, âm thanh và báo cáo cuối. Khi lỗi, kết quả cũ được giữ nguyên. Nếu đẩy nhiều bản liên tiếp, bản mới nhất thay lượt đang chạy. Phần đã xong trong lượt chưa công bố có thể cần chạy lại. Không ép ghi đè lên nhánh khi có commit mới.

**Tùy chọn thủ công.** Sửa dòng đầu RENDER thành danh sách số phần rồi đẩy để ép dựng thêm các phần đó. Đổi ASSEMBLE để ép ghép. Đổi riêng PREFLIGHT để chạy tất cả kiểm tra mà không xuất hình. Không sửa last.json bằng tay.
