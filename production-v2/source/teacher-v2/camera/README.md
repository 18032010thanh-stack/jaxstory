# TEACHER · Jax Family · 39,33 giây

[Phim 1080p và báo cáo](../../../delivery/teacher39-family/) · [Hình 11 cảnh](../../../delivery/teacher39-family/Scenes.jpg) · [Mã kiểm tra](preflight/) · [Hướng dẫn cũ 49 giây](README-49-history.md)

Nhánh `studio/teacher39-family` dùng Redhead, bộ sách và trang phục PA10. Cậu bé đứng ở cảnh đầu. Chuyển biểu cảm của vai chính V1 sang Redhead, giữ mã và vị trí vai phụ sau khi đổi chỗ. Dùng thời gian V2 để tra quỹ đạo máy. Tập đủ có 1.180 khung ở 30 fps và bỏ sáu đoạn thêm cả hình lẫn tiếng.

## Chạy trên GitHub

- **Chỉ kiểm tra** — Đổi nội dung `PREFLIGHT` rồi đẩy lên nhánh. Giữ nguyên `RENDER` và `ASSEMBLE`. Xem tóm tắt job **gate** và tải `preflight-report`. Mỗi nhóm có tệp JSONL để truy lỗi theo chỉ số khung bắt đầu từ 0. Lấy giây bằng cách chia chỉ số cho 30.
- **Dựng hình mới** — Khi đã được duyệt, đổi dòng đầu `RENDER` thành mảng JSON các phần cần dựng và đẩy một lần. Quy trình này tự chạy lại kiểm tra trên đúng commit. Bất kỳ nhóm nào lỗi đều chặn dựng. Cảnh 1 gồm các phần 1, 12, 13, 14. Các số 2–11 tương ứng với cảnh 2–11. Đừng đổi hai tệp kích hoạt cùng lúc.
- **Chỉ ghép** — Khi đã có đủ kết quả đúng phiên bản, đổi `ASSEMBLE`. Lấy các phần từ lần chạy `approved`, thay phần sửa từ `native`, sau đó từ `pickup` nếu có. Khi chỉ dùng một lần chạy, đặt hai mã đầu giống nhau và bỏ dòng thứ ba. Thao tác này không mở Blender. Các kết quả từng phần hết hạn sau 7 ngày.

## Cách đọc kết quả

1. **code** kiểm tra cú pháp Python và Bash, tên chưa định nghĩa, bảng thời gian, thứ tự đặt phụ đề, các mức nâng sáng, đường dẫn sao lưu và cấu hình tải bộ cài. Khi khởi tạo thật, runner kiểm tra mã SHA-256, tải nguồn ghim theo commit, đối chiếu phụ đề V1 và nạp tài nguyên.
2. **dry** chia 22 kịch bản dựng thành 5 nhóm. Dùng chung bước chuẩn bị với bản dựng chính, bỏ lệnh xuất ảnh trong checkout tạm trước khi chạy. Blender vẫn nạp cảnh, chạy pose, camera, vật liệu, thao tác đạo cụ và các kiểm tra hình học sẵn có trong kịch bản. Chặn nếu phát hiện ảnh mới trong thư mục frames.
3. **gate** kiểm tra đủ và đúng thứ tự 1.180 khung, đối chiếu biểu cảm Lead V1 với Redhead ngay trước khi xuất hình, góc chân và độ cao chân cảnh đầu, sách, áo, đèn mic, camera và chiều chữ FONT. Mỗi lỗi ghi mã, số lần và các khung đầu tiên. Các phép thử âm tính chỉ sửa bản sao mã hoặc dữ liệu khung hình trong bộ nhớ. Không sửa tệp V1.
4. **Cần xem lại** — Cảnh có camera và trạng thái đầu nhân vật giống nhau từ 15 khung liên tiếp sẽ được đánh dấu để xem. Cử động tay và nét mặt có thể vẫn thay đổi. Kiểm tra mức sáng cấu hình không đo được độ sáng thực tế trên màn hình. Không suy ra độ hài, mức dễ hiểu, độ rõ mọi chữ trong ảnh hoặc chất lượng tiếng từ PASS kỹ thuật.

Mỗi lần dựng lưu báo cáo theo SHA. Nếu kết quả ghép dùng lại nhiều lần dựng, kiểm tra mã mới không chứng minh từng khung cũ được tạo từ SHA mới. Xem các mã lần chạy ở ASSEMBLE.
