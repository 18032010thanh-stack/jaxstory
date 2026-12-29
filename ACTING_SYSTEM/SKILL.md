# Diễn xuất JAX Storytime
1. Mở COVERAGE.json, kiểm tra gaps (giây chưa ghi nhận), pending và các mục built còn chờ xem. Khoảng có bản ghi chưa chứng minh mọi nhân vật đã được xem. Rà từng lần cắt, kể cả nền, người nghe và khoảng đứng im. Lưu tư thế theo time và reference, ghi điều chưa rõ. Lưu ảnh nguồn riêng.
2. Từ gốc repo chạy python3 ACTING_SYSTEM/validate_acting.py --find <từ khóa>. Tìm theo ngữ cảnh, cảm xúc và vai. Ưu tiên tái dùng, chỉnh biến thể rồi mới dựng mới. Không xóa lần xuất hiện trùng. Giữ ID ổn định.
3. Thêm thời lượng vào sources.json. Mỗi nhịp ghi id, source, time [đầu,cuối], reference (mã cảnh), actor, action, gaze, face, cue, usage, group (pose, motion, interaction, expression, timing, hold hoặc pantomime), status logged. Khi dựng thêm code đường dẫn từ repo và chuyển built. Xem đối chiếu rồi mới ghi review và reviewed. Ghi lỗi vào LESSONS_LEARNED.md.
4. Chạy --update rồi commit cả chỉ mục và thống kê. Mỗi phim có plan JSON shots gồm id, focus, cast, actors. Từng tên trong cast có mảng nhịp trong actors với query, id, intent, reaction. Ghi reason cho hold, lặp liền nhau, new=true khi có lựa chọn khác. Không ép mọi vai liên tục động đậy.
5. Chạy python3 ACTING_SYSTEM/validate_acting.py đường_dẫn_plan trước render. Mọi workflow phim mới phải gọi lệnh này trước cài Blender. Cảnh tĩnh môi trường không thuộc cổng này. Xem lại thủ công hướng mắt, nhịp hài, động cơ, khoảng ngừng và phản ứng theo vai. Không lấy trạng thái CI làm duyệt nghệ thuật.

Ghi source và window [giây vào, giây ra] trong plan. Cổng đối chiếu lại toàn bộ ID của khoảng này kể cả khi mất cả vai trong cast lẫn actors. Danh mục cũ của phim Puppet nằm ở PILOT.json. Nếu dùng vai hoặc cảnh khác, mô tả adaptation. Chạy python3 ACTING_SYSTEM/test_gate.py để kiểm tra các lỗi mẫu.

Đọc VISUAL_REVIEW/SKILL.md từ gốc kho trước khi dựng. Chạy cổng preview trước ảnh chốt, render trước phim dài và deliver sau khi xem bản ghép. Lưu lỗi mới cùng ảnh minh họa.

## Tra cứu tư thế nguồn

Tạo bản tra cứu tự chứa bằng `python3 ACTING_SYSTEM/study.py ../JAX-Acting.html`. Dùng mã HM, tên vai hoặc từ khóa không dấu. Trong mỗi mục, chọn ảnh để xem đúng mốc rồi mở các vai cùng cú máy hoặc biến thể liên quan. Mã có hậu tố là vai tách thêm trong cùng cụm. Trường related chỉ về mục liên quan, có thể là vai đứng cạnh. Giữ cả hai khi dựng.

Mốc time của các mục gốc là ranh giới cũ của hàng đợi. Mẫu sát cú cắt có thể nằm ở cụm liền kề, được đánh dấu * và lưu trong boundary_samples. Mốc của vai tách thêm chỉ khoanh vùng mẫu nhìn thấy. Các trường pose, gaze, face mô tả ảnh. timing là gợi ý về dụng ý và nhịp hài. Không lấy kịch bản hoặc lời tự động làm chứng cứ về cử chỉ bị che. Giữ trạng thái logged tới khi dựng, kể cả mục có tư thế nguồn. Với vai bị khuất hoặc thiếu mẫu, ưu tiên bổ sung từ đúng đoạn ngắn có liên quan.

## Bài học ngắn theo yêu cầu của chủ dự án

- Ưu tiên động tác thường dùng. Tra theo thứ tự tái dùng → biến thể → tạo mới. Với một nhóm động tác gần nhau, học một lần từ mẫu rõ nhất. Các lần còn lại chỉ cần giữ ID, mốc và điểm khác.
- Ghi ngắn người diễn muốn gì, khán giả cần hiểu gì và một cách biến tấu cho JAX. Không lấy độ giống từng khung làm thước đo.
- Chọn ít ảnh đại diện ngay từ đầu, một cặp cho mỗi ý cần kiểm tra. Xem bản ghép một lượt. Nếu hiểu hướng nhìn, ý và nhịp thì dừng. Chỉ thử lại phần khiến người xem hiểu sai. Không dựng riêng những vai đã có trong cùng một góc chỉ để so thêm.


## Khi đã học xong video nguồn

Với phim mới và các lần sửa diễn xuất, dùng những gì đã ghi trong thư viện. Tự xác định nhân vật vừa thấy hoặc nghe gì, muốn gì và người xem cần nhận ra điều gì. Chọn nhịp hành động cho tình huống mới. Theo chỉ dẫn của chủ dự án, chỉ xem hình của bản đang dựng. Đặt hai tư thế trong cùng cảnh mới cạnh nhau để duyệt hướng nhìn và phản ứng theo VISUAL_REVIEW. Chỉ mở lại phim cũ hoặc làm clip đối chiếu với phim cũ khi chủ dự án yêu cầu rõ.
