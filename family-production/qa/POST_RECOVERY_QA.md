# JAX Family — Lỗi phát sinh ở gate 720p

Bổ sung lỗi phát sinh và kết quả kỹ thuật mới; không công bố dữ liệu nguồn, keys, asset hay ảnh. Không đánh đồng native/ảnh V1.1 với FINAL.

## `DIBS-S01-720-ABSOLUTE-DEPS` — DIBS / S01 720 cold dependency closure
- **Lỗi:** Native 720p đầu tiên dùng tên file hình ảnh đóng gói tuyệt đối, chạy đúng địa phương nhưng có thể thất bại trong runner khác.
- **Sửa / phòng lặp:** Chuyển cả 42 tới đường dẫn tương đối thực, verify thư mục sibling và runner cold; không dùng đường dẫn máy tác giả. Verified actual current provider 42/42 references nội bộ.
- **Trạng thái:** Đã sửa và verified actual V1.1 provider; không phải final
- **GitHub Actions:** [53225056452](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53225056452)

## `DIBS-GAIT-ROTATION-MODE` — DIBS / S03/S04/S06 gait preparation
- **Lỗi:** Sửa pose chân bằng quaternion làm đổi rotation_mode của native joint gốc Euler, khiến protected rig signature đổi dù world pose tương tự.
- **Sửa / phòng lặp:** Bake cùng pose thật trở về đúng rotation mode của từng joint gốc; verify all-frame world matrices và protected donor identity trước dispatch. Producer đã reopen S03/S04 đúng; các scene khác retest riêng.
- **Trạng thái:** Đã sửa cục bộ S03/S04, chờ actual stock scene gates

## `SPELL-H4B-MARKER-HOUSING-BOARD` — SPELL / H4b source k573–575,587–590,594; actual 37 poses
- **Lỗi:** Thân bút thật xuyên bảng 8 pose, họng marker 9; tay giữ thực không chứng minh bút viết đúng.
- **Sửa / phòng lặp:** Giải two-link từ phía trước bảng, giữ source tip/ink/camera clock; dịch gốc nhân vật tĩnh .10u có chân trụ, thay điểm cầm trên thân bút. Fresh actual GH all37 barrel/throat crossings zero, grip66–92 true triangle, source tip residual <6e−6u.
- **Trạng thái:** Đóng phạm vi native kỹ thuật trên run actual; lỗi hình camera riêng vẫn mở
- **GitHub Actions:** [53225832786](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53225832786)

## `SPELL-H4B-VIS-FRAMING-MARKER` — SPELL / H4b actual 720 k570/k597 / F1140/F1194
- **Lỗi:** Cận cảnh nhân vật quá lớn và bị crop, tay foreground che nhiều phần bảng và che bút, nguồn thấy rõ toàn bảng + bút. Sau khi sửa vật lý, ảnh thật vẫn không đạt cách đọc hành động.
- **Sửa / phòng lặp:** Một lần sửa bố cục camera theo nguồn, đủ nhân vật và toàn bảng, bút thật hiện trong tay; giữ tip/ink/custody/global contract đã xác minh. Fresh integrated stage witnesses, sau đó nguyên cảnh. Ánh sáng cháy trắng/vàng xử lý V1.2 riêng.
- **Trạng thái:** FAIL V1.1 actual, chờ producer sửa; chưa lock/render nguyên cảnh
- **GitHub Actions:** [53225832786](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53225832786)

## `SICK-S06-NEIGHBOR-WALL` — SICK / S06 k1079–1200 actual older provider native
- **Lỗi:** Tay nhân vật hàng xóm xuyên tường khung mở: actual 50–51 triangles, một số vertex vào khối sâu .16944u; không chỉ projected overlap.
- **Sửa / phòng lặp:** Dựng vị trí và porch theo nguồn, quét actor/return/sash all126. Native mới R08 local zero các cặp này, phải lấy chứng cứ official trên current basis.
- **Trạng thái:** FAIL old actual provider; corrected local targeted repair, chưa scene pass
- **GitHub Actions:** [53225663575](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53225663575)

## `SICK-S06-SIGN-WRONG-CUSTODY` — SICK / S06 k1117–1200 actual 84 required hold poses
- **Lỗi:** 0/84 palm/wood-stick correct contact; upper arm xuyên pole all84, torso và hair xuyên sign/frame (sâu .0638/.067u quanh source anchor).
- **Sửa / phòng lặp:** Giữ sign bằng đúng palm thật, không xuyên torso/hair/arm; R08 local 534–567 triangle true intended palm, 6 cặp sai zero all84; fresh exact provider evidence.
- **Trạng thái:** FAIL old actual provider; sửa native mới local, chưa scene pass
- **GitHub Actions:** [53225663575](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53225663575)

## `SICK-S06-NEIGHBOR-ORDER` — SICK / S06 source first reveal F2150/k1075, group F2172/k1086
- **Lỗi:** Tại k1075 old actor vẫn ngoài khung; k1086 thứ tự role trái-phải đảo nguồn dù số lượng đủ.
- **Sửa / phòng lặp:** Khóa first reveal và đúng từng role theo source, dựng porch/support theo native, kiểm all-frame visible and actual surface rays. R08 local đúng order và có actual direct face/hair rays ở thời điểm nguồn; actual full scene vẫn bắt buộc.
- **Trạng thái:** FAIL old actual provider; corrected local source staging
- **GitHub Actions:** [53225663575](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53225663575)

