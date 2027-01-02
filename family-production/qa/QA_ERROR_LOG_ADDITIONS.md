# JAX Family — Phụ lục lỗi QA lịch sử cần bổ sung

**Không phải xác nhận hoàn tất video.** Bổ sung các lỗi thiếu từ nhật ký hiện có; trạng thái “đã sửa native cũ” chỉ áp dụng cấu trúc/đo đạc của bản đã xét. Cảnh 720×1280@30 phải khóa roster/contract chung, dựng nguyên cảnh GitHub, kiểm chuyển động, màu sắc và âm thanh. Không công bố nguồn, ảnh, lời thoại, rig, khóa hoặc đường dẫn riêng.

Độ bao phủ: 46 mục bổ sung; lưu mã cũ và bằng chứng lịch sử, không thay tên lỗi cũ.

## SICK

### `SICK-INIT-FAMILY` — S05 dependency closure
- **Lỗi:** Source clock chính bị khai báo trùng, còn reference thừa trong chứng cứ; chỉ bỏ một mục không đủ.
- **Sửa và phòng lặp:** Xóa cả khai báo trùng lẫn pointer dư, giữ exact clock/digest; kiểm unique toàn bộ implicit + explicit inputs và must_refs.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (canonical guard data-only).
- **Liên quan:** `PIPE-004`.

### `SICK-S05-GERM-IMPACT` — S05 local f47–70; mapped source F1906–1924
- **Lỗi:** Sửa vị trí germ lần đầu vẫn lỡ contact >2.7 scene unit; lần retake có contact/nhả sai nhịp và nguy cơ dép xuyên tóc/đầu.
- **Sửa và phòng lặp:** Giữ custody trên actual palm; khóa impact F1914/1916 và release từ F1918 theo nguồn; quét grip, đế, thân, tóc toàn đoạn.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (independent actual native; historical visual).
- **GitHub Actions thực:** [53065403934](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065403934), [53069210963](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53069210963).
- **Liên quan:** `SICK-S05-GERM`, `SICK-S05-VIS-SWAT`.

### `SICK-S05-GALLERY-CLEARANCE` — S05 local f103–134
- **Lỗi:** Vành mũ actor mới chạy va khung ảnh; chân chạm skirting hành lang.
- **Sửa và phòng lặp:** Dời đồng bộ tường/fixture tĩnh ra sau mà giữ động tác/camera; kiểm true mesh/fixture trên mọi pose khi xuất hiện.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (independent actual native).
- **GitHub Actions thực:** [53065403934](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065403934), [53069210963](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53069210963).

### `SICK-S01-LINEN` — S01 k61–102
- **Lỗi:** Linen gấp ban đầu đơn sắc, nhìn như rời khỏi tay người giữ.
- **Sửa và phòng lặp:** Reauthor fold/source palette có thể đọc; kiểm đạo cụ được nâng/giữ bởi tay thật và không xuyên actor.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SICK-S01-PILLOW-GRIP` — S01 k103–140
- **Lỗi:** Pillow ở sau torso hoặc chỉ một tay giữ, không đọc được cử chỉ.
- **Sửa và phòng lặp:** Khóa đúng two-palm support, BVH 38/38 có tiếp xúc chủ đích, không xuyên torso/leg; kiểm nguyên cảnh thực.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SICK-S01-FAMILY-COLLISION` — S01 k0–31,61–183
- **Lỗi:** Actor trẻ nhỏ va nhau hoặc xuyên giường/actor khi họ xuất hiện cùng lúc.
- **Sửa và phòng lặp:** Restage bốn nhóm; all184 không có contact giữa người không chủ đích, phân biệt 80 contact props có chủ đích. Quét cả cast và fixtures.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SICK-S04-KEYHOLE-FRAMING` — S04 k664–699
- **Lỗi:** Góc nhìn keyhole không theo bố cục nguồn.
- **Sửa và phòng lặp:** Reframe đúng hướng nhìn, kiểm vai/object visibility và camera toàn shot.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native and source comparison).

### `SICK-S04-TV-OCCLUSION` — S04 k700–755
- **Lỗi:** Tóc che view trên/sau TV, TV nằm sai tường; peel khó/không đọc được.
- **Sửa và phòng lặp:** Đặt TV đúng phía, reframe camera và scale actor, tách actual peel/prop contact khỏi vật cản.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native and source comparison).

### `SICK-S04-FLASHBACK-SET` — S04 k756–796
- **Lỗi:** Flashback dùng đồng hồ quá nhỏ và lộ furniture hiện tại.
- **Sửa và phòng lặp:** Cô lập set flashback, sửa scale và visibility đúng shot, kiểm cut boundary.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native and source comparison).

### `SICK-S04-FRUIT-HANDOFF` — S04 k872–874 (quét toàn243 frames)
- **Lỗi:** Fruit/bag/actor/room bị giao nhau, sole gap/custody sai.
- **Sửa và phòng lặp:** Sửa fixture và grip; kiểm cả handoff: cả hai nắm k872–873 rồi người nhận giữ k874. Quét vật lý toàn243.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer actual native all-frame check).

### `SICK-S06-BELL-NEIGHBORS` — S06 source F2160–2290
- **Lỗi:** Thiếu bốn vai đúng hướng sau rèm; bell shell xuyên palm.
- **Sửa và phòng lặp:** Đặt đủ vai thật, bell handle contact 23–118 triangle pair trên160 pose, không shell/palm intrusion; giữ identity và cue.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer actual native all-frame check).

### `SICK-S06-FINAL-CUT-LENS` — S06 k1201–1206
- **Lỗi:** Lens offset kế thừa sai ở cut dust cuối.
- **Sửa và phòng lặp:** Reset camera chỉ tại cut thật, giữ clock toàn tập; kiểm camera marker và world transform sau cut.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SICK-VOICE-SLOT-LEVEL` — all32 cue; slot04/23/29
- **Lỗi:** Ba cue mix cũ voice thấp hơn bed, −2.79/−.75/−6.85 dB; không thể chứng minh lời dễ nghe.
- **Sửa và phòng lặp:** R2 điều chỉnh riêng VO offset/gain trong exact slots, +3.52/+1.03/+3.52 dB; bed không đổi, 4x true peak .93999, không clip. Nghe thực tế vẫn bắt buộc.
- **Trạng thái:** Sửa kỹ thuật mix; chưa duyệt nghe (actual source-derived audio technical check).
- **Liên quan:** `AUDIO-ALL`.

## HATE

### `HATE-S01-DESK` — S01 all191
- **Lỗi:** Arm/hand xuyên desk/keyboard sau bố trí bàn ban đầu.
- **Sửa và phòng lặp:** Di chuyển desk/keyboard/monitor và camera đúng frame, quét actual arm–fixture cả timeline; không chỉ ray center.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (independent actual native).

### `HATE-S01-R13-WRIST` — S01 f75 (k74), f72–78 repair
- **Lỗi:** Non-pointing right hand xuyên keyboard 82 cặp tam giác sau xoay keyboard.
- **Sửa và phòng lặp:** Điều chỉnh native right shoulder cực đại −1.5° trên neighborhood 7 frame, retest all191 zero unwanted; quét cả hai tay sau mọi retake.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (independent actual native; producer retest).
- **GitHub Actions thực:** [53067791029](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53067791029).

### `HATE-S01-SHRUG-DESK` — S01 10 native frames; 13 affected rows
- **Lỗi:** Sửa 3/4 reaction gây left palm/forearm xuyên desktop.
- **Sửa và phòng lặp:** Nâng actual wrist/arm ≤16° chỉ đoạn nguồn yêu cầu, all191 fixture checks zero. Quét toàn cảnh sau mỗi thay cử chỉ.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer continuous native retest).

### `HATE-S01-ACTION-KEYS` — S01 non-cut motion / all191
- **Lỗi:** Legacy dense curve keys xen gesture mới do xóa key theo thứ tự forward; động tác xen kẽ gượng.
- **Sửa và phòng lặp:** Xóa key theo thứ tự nghịch rồi bake lại pose liên tục; non-cut shoulder delta max1.876°/frame. Kiểm interpolation và cut boundaries.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer continuous native retest).

### `HATE-S05-STANCE-SLIP` — S05 gait intervals
- **Lỗi:** Chân trụ trượt; median sole slide .184/.195 scene unit/frame, max .506; shape rigid đúng không đủ.
- **Sửa và phòng lặp:** Khóa stance-foot theo nguồn, swing xen kẽ và trọng tâm, kiểm actual all-frame toe/sole drift và full-scene motion.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (producer native measurement).
- **Liên quan:** `HATE-MOTION-GAIT`, `PIPE-013`.

## SPELL

### `SPELL-H3-DOOR-01` — H3 local f81–88
- **Lỗi:** Dad và rake giao cửa đang mở vì leaf/trajectory không đồng bộ.
- **Sửa và phòng lặp:** Mở cửa sớm đúng shot, staging Dad lùi hợp lý; 30 doorway frames zero collision ở native retest. Kiểm tương đối door/body/tool.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (independent actual native).

### `SPELL-H3-OFFSTAGE-WALL` — H3 local f16
- **Lỗi:** Observer offscreen xuyên tường dù không vào lens.
- **Sửa và phòng lặp:** Dời vị trí offstage vào trong giới hạn phòng; quét cả active offscreen actor/fixture, không cho phép xuyên do invisible crop.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (producer measurement; independent related checks).

### `SPELL-H3-RAKE-TABLE` — H3 local f111–134, 24 candle poses
- **Lỗi:** Rake shaft xuyên tabletop 36 pair ×24 pose; retake sau tay Dad vẫn xâm cạnh bàn .1066 scene unit.
- **Sửa và phòng lặp:** Thu hẹp bàn, actor/rake ngoài bàn; .18u sửa clearance tay trong shot. 3120 true changed comparisons không lỗi ở GH preflight cũ. Kiểm hold/shaft/table toàn timeline.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (independent actual GH native).
- **GitHub Actions thực:** [53068429169](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068429169).

### `SPELL-H3-R08-FRAMING` — H3 six source action anchors
- **Lỗi:** Preflight cũ: chữ trên block thiếu thời điểm cần thiết, nhiều cast/prop scale và shot composition sai; giả định có handoff trong lúc nguồn không có.
- **Sửa và phòng lặp:** Theo đúng chronology source, bỏ invented handoff, dựng props xuất hiện thật; kiểm full source/time/camera before photo. R16 bốn hình đọc được, exterior riêng vẫn mở.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (native source comparison plus actual GH historical witness).
- **GitHub Actions thực:** [53068429169](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068429169).
- **Liên quan:** `SPELL-H3-R-BLOCK`, `SPELL-H3-VIS-DOORWAY-EXTERIOR`.

### `SPELL-H3-CAMERA-CAP` — H3 S14 non-cut pan; adjacent k485–489
- **Lỗi:** Actual GH R15 bị guard chặn trước render: .120787–.121709°/frame vượt cap .12° tại một số bước.
- **Sửa và phòng lặp:** Sửa đúng bốn angle samples, mỗi thay đổi dưới .0037°; R16 max .11949165° và đã có hình thật. Không nới cap; chạy actual guard trên mọi frame.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (actual GITHUB failure and successful rerender).
- **GitHub Actions thực:** [53065924840](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065924840), [53068429169](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068429169).

### `SPELL-H3-STANCE-SLIP` — H3 k445–474; local f84–89 example
- **Lỗi:** Chân trụ trượt theo root khi đi qua cửa; trong một khoảng stance, tọa độ y sole 14.184→12.703.
- **Sửa và phòng lặp:** Sửa rigid gait full timeline với planted sole thực, swing và cân bằng thân. Không pass vì support gap đẹp.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (producer actual native measurement).
- **Liên quan:** `SPELL-H3-GAIT`, `PIPE-013`.

### `SPELL-H1-ROLE-SCALE` — H1 early shots
- **Lỗi:** Dad/Mom hiện sai shot; Dad quá lớn trong three-shot.
- **Sửa và phòng lặp:** Restore active role visibility, source actor scale/camera; shared full-episode registry vẫn phải khóa trước production.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native and source comparison).

### `SPELL-H2-SLEEP-FRAMING` — H2 final sleep-with-dog shot
- **Lỗi:** Hai focal actors quá nhỏ/cắt, mất ý hành động.
- **Sửa và phòng lặp:** Reframe cả hai cùng lens, giữ đúng vai và support, kiểm actual scene.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native and source comparison).

### `SPELL-H4-S17-MARKER` — H4 S17
- **Lỗi:** Marker/nib tách rời tay; ink progression khó đọc.
- **Sửa và phòng lặp:** Native grip hai phần liên kết và ink progression đúng source clock; inspect contact/visibility all frames.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SPELL-H4-S19-WRITING` — H4 S19
- **Lỗi:** Stroke và vòng tròn chưa đúng physical; card thiếu support.
- **Sửa và phòng lặp:** Actual writing contour và real card support; giữ semantic source và không công bố văn bản nguyên gốc.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SPELL-H4-S26-CANE` — H4 S26
- **Lỗi:** Camera tremor giữ trên cane thay vì người, Dad offscreen quá lớn và background clearance kém.
- **Sửa và phòng lặp:** Tilt lên eye-level theo nguồn, sửa background clearance; kiểm đúng role/camera và non-cut motion.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native and source comparison).

### `SPELL-H4-S27-S30-EMBRACE` — H4 S27/S30
- **Lỗi:** Child không upright và cùng hướng khiến hug không đúng source; thigh/palm support không đủ ở prototype.
- **Sửa và phòng lặp:** Pose upright và close embrace hai tay thật, đúng hướng nguồn và heart animation; kiểm support/collision toàn diễn xuất.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SPELL-H5-GRIP-BLOCKS` — H5 late shots
- **Lỗi:** Hai tay baby và chân Jax cần contact đúng; prior head intersection/prop timing không đúng.
- **Sửa và phòng lặp:** Hai arm contact shallow cùng near leg, không head collision; props chữ xuất hiện staggered đúng source, sửa patch trang phục.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native evaluation).

### `SPELL-H6-BUS-HOUSE-OCCLUSION` — H6 six final cuts
- **Lỗi:** Bus/house che camera và banner/letters.
- **Sửa và phòng lặp:** Dời native art/camera đúng nguồn, kiểm sáu cut và readable final focal elements.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer native and source comparison).

### `SPELL-VI-RATE` — 36 cue draft
- **Lỗi:** 16 dòng draft quá nhanh đọc.
- **Sửa và phòng lặp:** Rút gọn 16 dòng, giữ 36 source cue boundary, 0 >20 char/s. Kiểm nghe VI và literal prop meaning riêng.
- **Trạng thái:** Đã sửa kiểm tra cục bộ; không phải visual/motion PASS (producer actual subtitle timing).

## DIBS

### `DIBS-R10-SOFA-01` — S01 k78–113 (k95 measured)
- **Lỗi:** Mom forearm giao sofa arm/back, k95 có 17+11 actual triangle pairs.
- **Sửa và phòng lặp:** Translate rigid sofa cả cụm, không thay kỹ thuật acting/camera; quét actor–fixture toàn cảnh.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (independent actual native).
- **GitHub Actions thực:** [53065308694](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065308694).

### `DIBS-S01-SILL` — S01 all114
- **Lỗi:** Windowsill quá sâu cắt curtain all114, wrist một pose.
- **Sửa và phòng lặp:** Khớp sill với real opening; broad actor–fixture sweep zero residual. Không ẩn actor để tránh collision.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (producer and independent native evaluation).
- **GitHub Actions thực:** [53065308694](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065308694).

### `DIBS-S01-ENCLOSURE` — S01 k78,88,95,113
- **Lỗi:** Roof/hall mở ra WORLD; 9–11/1107 aperture rays miss ở bốn pose nguồn.
- **Sửa và phòng lặp:** Trim roof, dựng actual dark hallway và outdoor context; 13284 aperture probes không miss ở native retake. Kiểm toàn aperture và fixture.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (producer and independent native evaluation).
- **GitHub Actions thực:** [53065308694](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065308694).

### `DIBS-S02-CABINET` — S02 k196–239, all126
- **Lỗi:** Dad/Redhead tay/chân giao tabletop/counter/drawer pull; R08 còn16 hand poses va.
- **Sửa và phòng lặp:** Narrow/reposition counter, dịch far stance+board cùng .12u, fresh cold rebuild; 66976 actual fixture comparisons zero ở WIP05. Plate/cookie support thật, giữ custody.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (producer and independent native checks).
- **Liên quan:** `DIBS-S02-COUNTER`.

### `DIBS-S02-COLD-PATH` — S02 cold build
- **Lỗi:** R10 references trỏ ngoài job; R11 cold recipe bỏ chỉnh vị trí y+.12 nên khác native.
- **Sửa và phòng lặp:** Cold build self-contained, 31 referenced dependencies; kiểm actual geometry/transform của đúng basis trước dispatch. Reset phải build lại còn đầy đủ evidence.
- **Trạng thái:** Đã sửa native lịch sử; cần kiểm cảnh hiện tại (actual cold dependency checks).

### `DIBS-S03-CROSSED-LEGS` — S03 sofa beat
- **Lỗi:** Hai rigid legs Dad va nhau ở pose crossed khi ngồi; shot có nhân vật thiếu framing.
- **Sửa và phòng lặp:** Sửa pose ngồi/camera trong native. Kiểm leg–leg true BVH và seat support, không dễ dãi vì nhìn tĩnh.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (producer actual native measurement).

### `DIBS-S03-GAIT-SLIP` — S03 k288–317
- **Lỗi:** Root Redhead dịch1.16u, 6 frame hai chân cùng trượt, không đổi trụ.
- **Sửa và phòng lặp:** Candidate sửa 3 bước, sole trụ +.003, chân vung max .0804u, không cả hai chân rời đất; socket translation .1026u phải kiểm kết nối hông/silhouette. Motion thực chưa duyệt.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (producer native gait measurements).
- **Liên quan:** `DIBS-GAIT`, `PIPE-013`.

### `DIBS-S04-GAIT-SLIP` — S04 k318–361
- **Lỗi:** Younger root dịch2.13u, hai chân cùng trượt/cùng cao 40 bước frame, không đổi trụ.
- **Sửa và phòng lặp:** Rebuild source-aligned stance/swing và weight shift, kiểm whole motion.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (producer native gait measurements).
- **Liên quan:** `DIBS-GAIT`, `PIPE-013`.

### `DIBS-S05B-GAIT-SLIP` — S05b C24 k683–700; C27 741–764; C28 765–784; C29 785–817
- **Lỗi:** Dad trượt hai chân không chuyển trụ tại 17/23/19/32 frame tương ứng. Actor được mang trên đầu không được chẩn đoán nhầm là người đang bước.
- **Sửa và phòng lặp:** Khóa sole/hip toàn từng đoạn đúng carrier, swing/stance và natural balance; kiểm actual motion và carried actor support.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (producer native gait measurements).
- **Liên quan:** `DIBS-GAIT`, `PIPE-013`.

### `DIBS-S06-GAIT-SLIP` — S06 k818–841
- **Lỗi:** Root Mom dịch3.224u; 15 frame sole cùng trượt/cùng cao và không chuyển trụ.
- **Sửa và phòng lặp:** Sửa từng bước nguồn, giữ planted stance/swing alternating, monitor body balance và actual complete motion.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (producer native gait measurements).
- **Liên quan:** `DIBS-GAIT`, `PIPE-013`.

## ALL

### `FAMILY-ROLLOVER-RECOVERY` — workflow recovery
- **Lỗi:** Môi trường reset khiến một số native/ledger local chưa có backup mất; nhiều lần build mới chạy theo kinh nghiệm cũ không còn cùng byte basis.
- **Sửa và phòng lặp:** Khôi phục checkpoint đã kiểm SHA; ghi lại reconstruction/replayed issue rõ ràng, không giả vờ byte/approval cũ còn tồn tại. Giữ mã và metadata lỗi append-only, không raw private.
- **Trạng thái:** Đã phục hồi phần checkpoint; quy tắc ngăn tái diễn (actual environment recovery).

### `STYLE-SOURCE-RELATIVE-METRICS` — 16 actual historical witnesses
- **Lỗi:** Color baseline thật: SICK k930 L* median −25.6, SPELL doorway −17.2/−21.3, DIBS k45 colorful region −33.4 điểm %, HATE k100/136 saturation median −.431/−.491. K984 riêng có clipping, không phải mọi ảnh tối.
- **Sửa và phòng lặp:** Vật liệu/ánh sáng sáng rõ hoạt hình Roblox; so meaningful regions và natural source palette. Không biến histogram thành threshold tuyệt đối vì composition/actor palette khác. Kiểm actual full-scene, không serial preview.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (actual GitHub decoded RGB comparison).
- **GitHub Actions thực:** [53069210963](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53069210963), [53067791029](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53067791029), [53068429169](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068429169), [53068654364](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068654364), [53065308694](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065308694).
- **Liên quan:** `STYLE-OWNER-CARTOON`, `PIPE-014`.

### `FAMILY-AUDIO-CENTER-LEAKAGE` — source stereo mix and dialogue replacement
- **Lỗi:** Single mixed stereo input: arithmetic giữ samples ngoài mask và stereo-side không chứng minh center SFX nguyên hoặc không còn lời cũ. ASR không thay nghe.
- **Sửa và phòng lặp:** Giữ original bed ngoài mask, kiểm center transients và residue, không gain/clip source bed, nghe actual VI intelligibility, source sounds và sync trước FINAL.
- **Trạng thái:** Mở, chưa duyệt cảnh 720p (actual source-audio technical review).
- **Liên quan:** `AUDIO-ALL`, `PIPE-015`.

