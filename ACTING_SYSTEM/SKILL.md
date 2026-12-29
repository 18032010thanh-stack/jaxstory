# Diễn xuất JAX Storytime
1. Mở COVERAGE.json, kiểm tra gaps (giây chưa ghi nhận), pending và các mục built còn chờ xem. Khoảng có bản ghi chưa chứng minh mọi nhân vật đã được xem. Rà từng lần cắt, kể cả nền, người nghe và khoảng đứng im. Lưu tư thế theo time và reference, ghi điều chưa rõ. Lưu ảnh nguồn riêng.
2. Từ gốc repo chạy python3 ACTING_SYSTEM/validate_acting.py --find <từ khóa>. Tìm theo ngữ cảnh, cảm xúc và vai. Ưu tiên tái dùng, chỉnh biến thể rồi mới dựng mới. Không xóa lần xuất hiện trùng. Giữ ID ổn định.
3. Thêm thời lượng vào sources.json. Mỗi nhịp ghi id, source, time [đầu,cuối], reference (mã cảnh), actor, action, gaze, face, cue, usage, group (pose, motion, interaction, expression, timing, hold hoặc pantomime), status logged. Khi dựng thêm code đường dẫn từ repo và chuyển built. Xem đối chiếu rồi mới ghi review và reviewed. Ghi lỗi vào LESSONS_LEARNED.md.
4. Chạy --update rồi commit cả chỉ mục và thống kê. Mỗi phim có plan JSON shots gồm id, focus, cast, actors. Từng tên trong cast có mảng nhịp trong actors với query, id, intent, reaction. Ghi reason cho hold, lặp liền nhau, new=true khi có lựa chọn khác. Không ép mọi vai liên tục động đậy.
5. Chạy python3 ACTING_SYSTEM/validate_acting.py đường_dẫn_plan trước render. Mọi workflow phim mới phải gọi lệnh này trước cài Blender. Cảnh tĩnh môi trường không thuộc cổng này. Xem lại thủ công hướng mắt, nhịp hài, động cơ, khoảng ngừng và phản ứng theo vai. Không lấy trạng thái CI làm duyệt nghệ thuật.

Ghi source và window [giây vào, giây ra] trong plan. Cổng đối chiếu lại toàn bộ ID của khoảng này kể cả khi mất cả vai trong cast lẫn actors. Danh mục cũ của phim Puppet nằm ở PILOT.json. Nếu dùng vai hoặc cảnh khác, mô tả adaptation. Chạy python3 ACTING_SYSTEM/test_gate.py để kiểm tra các lỗi mẫu.

Đọc VISUAL_REVIEW/SKILL.md từ gốc kho trước khi dựng. Chạy cổng preview trước ảnh chốt, render trước phim dài và deliver sau khi xem bản ghép. Lưu lỗi mới cùng ảnh minh họa.
