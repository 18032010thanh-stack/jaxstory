# Duyệt hình trước khi dựng dài

1. Đọc kế hoạch trong plans, tra KNOWN_FAILURES theo lĩnh vực. Ảnh minh họa có thể là mốc đúng để đối chiếu. Xem trực tiếp ảnh nguồn theo mốc, ghi ý cần đọc và cách phòng từng lỗi. Nhà dùng REFERENCES → COMPARISONS → APPROVED_FRAMES. Không lấy ảnh thử thay chuẩn.
2. Khai báo inputs gồm kế hoạch, mã, rig, tài nguyên và ảnh nguồn ảnh hưởng kết quả. Với phim, chạy validate_acting trước. Từ gốc chạy `python3 VISUAL_REVIEW/validate_visual.py TÊN preview` trước khi cài Blender. Mỗi cú máy có ít nhất một khóa dạng CẢNH-KHUNG. Chọn thêm đầu, cuối và hai phía của động tác rủi ro.
3. Chỉ xuất các khóa đó trên Actions miễn phí. Nhà dùng [house-check] [house-preview] để bỏ phần dựng toàn nhà. Trong cùng job chạy `python3 VISUAL_REVIEW/validate_visual.py TÊN compare THƯ_MỤC` trên các ảnh KHÓA.png. Lưu cả inputs.sha256 và các cặp. Không tạo lại dấu đầu vào cho ảnh cũ.
4. Mở trực tiếp từng cặp gốc trái, thử phải và xem liên tiếp nhịp chuyển ở cỡ điện thoại. Ghi ai nhìn gì, tay có che ai, điểm dừng, phản ứng lệch nhịp, độ sáng, điều hiểu nhầm và cách sửa. Nếu chưa đạt, thêm decision=revise với blockers và chạy lại ảnh cần thiết. Không sửa chuẩn.
5. Lưu thư mục theo phiên bản. Chạy lệnh proof thay compare để lấy mã bằng chứng. Thêm bản ghi vào REVIEW_HISTORY.json với plan, folder, evidence, reviewer, seen, notes theo từng khóa, checks theo lĩnh vực, blockers, decision. Chỉ ghi pass khi đã xem và hết lỗi ảnh hưởng trải nghiệm. Chạy lệnh render trước render nặng. Bản ghi mới nhất quyết định, ảnh hoặc đầu vào khác sẽ bị chặn.
6. Xem lại video đã ghép, lưu final_seen, playback và video_sha256 (mã từ sha256sum của video). Chạy deliver trước công bố. Ghi khiếm khuyết mới và ví dụ, nguyên nhân, cách sửa, cách phòng vào thư viện. CI xác minh tệp và biên bản, không chứng minh người xem đã nhìn hay tự đánh giá độ hài. Duyệt kỹ thuật không thay quyền duyệt sáng tạo của chủ dự án.

Yêu cầu Python 3 và Pillow. Thử lỗi bằng `python3 VISUAL_REVIEW/test_visual.py`. Không có biên bản thì các luồng cũ chỉ được phép thử ảnh, không tự dùng video lịch sử làm bằng chứng.

Với bài học diễn xuất, ưu tiên một mẫu rõ cho mỗi động tác thường dùng. Giữ các vai trong cùng khung, tránh lặp lại cặp giống nhau. Mỗi cú máy chỉ chọn mốc cần để đọc ý chính. Cảnh lặp dùng lại mục đã học. Xem bản ghép một lượt rồi dừng nếu câu chuyện rõ.
