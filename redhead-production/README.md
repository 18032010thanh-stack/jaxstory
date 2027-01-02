# Hệ thống sản xuất Red Head

**Mục tiêu** · Viết và dựng Shorts Roblox 3D nguyên bản cho khán giả nói tiếng Đức, với Redhead làm nhân vật chính. Dùng video người dùng đã cung cấp để học cách kể bằng hình, nhịp hài và độ rõ của cú chốt. Không cần một video tham chiếu mới cho mỗi tập.

**Bắt đầu ở đây** · [Prompt sản xuất](START-PROMPT.txt) · [Kinh nghiệm và các lỗi đã gặp](KINH-NGHIEM.md) · [Nguồn đã ghim](SOURCES.json) · [Bản mẫu tập mới](episodes/der-lautlose-snack/plan.json)

## Nhánh và tài nguyên

| Việc cần làm | Dùng đúng nguồn |
| --- | --- |
| Kiểm bản gốc của kênh và EP01 đã duyệt | `studio/slipper-pick-dad-de-ch`, commit ghi trong [SOURCES.json](SOURCES.json). EP01 SLIPPER và PICK DAD tiếng Đức là bản bàn giao. |
| Kiểm nhận diện Redhead, bố và Misc | `jax-family`, đọc `JAX_FAMILY_MAIN.md`, ảnh `JAX_FAMILY_REDHEAD.jpg` và đúng donor đã duyệt. Giữ rig, dáng block, tóc đỏ và áo đỏ-đen có dây chuyền ngôi sao. Bố là vai riêng. |
| Chọn chuyển động | `viet/jax-r6-motion`, catalog `assets/r6-blender/README.md`. Chỉ lấy file khớp động tác theo cột **Công dụng**. |
| Kiểm chất lượng hoặc tra cách sửa cũ | [Kinh nghiệm](KINH-NGHIEM.md) trỏ thẳng tới lỗi và công cụ. Dùng các guard hiện có của Jax Family khi tương thích. |
| Đăng YouTube | Logo nền trắng, banner Redhead ngồi trên bảng SUBSCRIBE và metadata từ gói EP01. Mã bản render và gói ảnh nằm trong [SOURCES.json](SOURCES.json). |

Các nhánh trên phục vụ đọc tài nguyên hoặc kiểm tra bản đã giao. Tập mới có nhánh `work/redhead-episode-<id>` riêng, tách từ phiên bản hệ thống đã xác minh. Giữ video gốc, dữ liệu quyền riêng tư và native checkpoint ở kho có quyền. GitHub công khai chỉ chứa file được phép công bố và biên nhận đã lược dữ liệu nhạy cảm. Hệ thống này không tự đăng YouTube.

## Quy trình một tập

1. **Viết câu chuyện mới.** Chọn một rắc rối dễ thấy trong một hoặc hai bối cảnh, một vật thể có tác dụng kể chuyện, rồi viết mở đầu, hành động, phản ứng và cú chốt. Chốt mục tiêu trong giây đầu. Mẫu *Der lautlose Snack* dài 33 giây và có 3 cảnh. Mỗi cảnh có khung vào/ra, nguyên nhân, hành động, phản ứng và dấu hiệu để khán giả hiểu khi tắt tiếng. Chỉ đánh dấu những gì thực sự thiết yếu cho truyện.
2. **Dựng nguyên cảnh thật.** Một cảnh đang làm trên mỗi tập. Ở V1.1 làm luôn bộ hình mục tiêu khi đã hiểu cảnh. Bắt đầu từ cast đã duyệt và vật thể/Action phù hợp. Cảnh được giữ xuyên suốt sang V1.2. Chỉ mở lại đúng phần sai. Không dựng bản thử riêng, không thay set đã ổn chỉ để tạo một lượt nâng cấp nữa.
3. **QA trước khi trả tiền render.** Lập kế hoạch/kiểm giờ bằng `tools/plan.py`. Giới hạn sai số theo rig và chỉnh riêng cảnh khi lỗi. Blender mở lại file đã đóng gói, kiểm FPS, asset, camera, chân trụ trên mặt đỡ và tiếp xúc quan trọng bằng `tools/native.py`. Dùng guard gốc `style-collect` / `cinematic-audit` khi cần kiểm sâu hơn về hình học, camera hoặc khóa V1.1. Chỉ lỗi có thể kiểm bằng phép đo mới được coi là lỗi tự động chặn.
4. **Render preview nguyên cảnh 540p qua GitHub Actions.** Duyệt chỉ khi đã có video thật. Người duyệt độc lập xem tắt tiếng và chữ, trả lời nhân vật muốn gì, điều gì vừa xảy ra và điểm cười ở đâu. Sau đó kiểm biểu cảm, dáng đi thật, hạt, ánh sáng, chân/tay/đạo cụ và chữ. Ảnh đứng và một job xanh chỉ xác nhận đầu ra hoặc QA kỹ thuật.
5. **Khóa bản đạt rồi xuất native.** `preview_approval` phải ghi người duyệt thật, bằng chứng phiên bản, mã băm MP4 preview và mã băm native. Job master dùng chính native đã duyệt. Job render lại chỉ nhận phạm vi sai; nếu thay native hoặc kế hoạch, dùng bằng chứng hiện hành cho phiên bản mới. Lỗi phát sinh ghi mã, triệu chứng, cách tái hiện, bản sửa, phạm vi và trạng thái kiểm lại.
6. **Thu thoại Đức và ghép khi phần hình của cảnh đã chốt.** Giữ `de-CH`, viết **ss** thay **ß**. SRT bám khung. Dùng giọng đã cho phép, hoặc Piper chạy miễn phí trên GitHub. Mô hình Thorsten nói chuẩn Đức, không tự nhận là giọng bản địa Thụy Sĩ. Cho phép dùng tiếng động/nhạc có quyền được cung cấp riêng và đồng bộ đúng. Không tìm hoặc tạo lại ca khúc được bảo hộ. Không tạo nhạc, Foley hoặc SFX bằng code. Thoại cần nghe rõ; nếu lấy bản gốc để tham chiếu âm lượng, đo riêng các đoạn nói tương đương. Nếu không có nền hợp lệ thì giữ thoại riêng hoặc cảnh tắt tiếng khi duyệt.
7. **Ghép và giao.** Giao video dọc native 1080 × 1920/30 fps, SRT, nội dung đăng tiếng Đức, liên kết tải có thể mở, kèm commit/run và các lỗi chưa xác minh. Xem cả tập để kiểm ý đồ, đường cắt, độ rõ thoại và đồng bộ. Chỉ đánh dấu *đã duyệt* sau khi đúng phiên bản được xem. Khi chỉ còn đợi GitHub, gửi link và dừng theo yêu cầu của chủ kênh.

## Các lệnh thật

Chạy từ gốc repo. Các ví dụ tạo kế hoạch hoặc phụ đề không render.

```bash
python3 redhead-production/tools/motion.py 'đi khom'
python3 redhead-production/tools/plan.py redhead-production/episodes/der-lautlose-snack/plan.json
python3 -m unittest discover -s redhead-production/tests -v
```

Lấy một clip đã chọn bằng `redhead-production/tools/fetch-motion.sh 003-crouch-walk.blend /path/to/new-checkout`. Lệnh checkout nhánh riêng, in kết quả `git branch --show-current`, ghim SHA và chỉ lấy README cùng một file Blender. Catalog dùng để chọn theo công dụng. Mỗi file ở thư viện có một Action R6 @60 fps. Blender tác giả và runtime đã ghim đều là 5.1.2. Kiểm khả năng mở clip trên máy nhập Action trước khi chọn Blender để render scene đã pack. Toàn bộ thư viện đã được chủ kênh thử đạt; điều đó chưa chứng minh một Action đáp ứng đúng bind pose, tỉ lệ hoặc tiếp xúc ở cảnh mới.

Append Action khi rig, tên khớp và bind pose khớp. Khi lệch, retarget có kiểm chứng hoặc tự dựng nhịp đó. Scale vị trí keyframe quanh mốc vào clip theo `FPS cảnh / 60`. Cảnh 30 fps dùng hệ số **0,5**. Sau đó chỉnh nhịp và đường root theo cảnh. Dùng IK đặt bước trên mặt đỡ thật và kiểm trụ, vung chân, đạo cụ trong scene đã lưu. Không chép từng frame video. Không cần dùng thư viện nếu chuyển động hiện có làm sai ý đồ hoặc không tiết kiệm công.

### Từ scene Blender đến preview

- Các khung trong kế hoạch dùng khoảng **[đầu, cuối)** tính theo số khung của tập. `beats`, `dialogue` và `probes` dùng số khung **riêng của cảnh, bắt đầu từ 0**. File Blender chạy từ **1 đến số khung của cảnh**. Thêm `native.file` và `native.sha256` sau khi dựng. Tham khảo [probe mẫu](templates/scene-probes.json).
- Pack texture/font và append rig trước khi tạo native artifact. Dùng đúng kho và quyền truy cập đã được duyệt. Zip/artifact có riêng file native theo tên đã chốt. Không đẩy video nguồn và native hạn chế lên nhánh public. Nếu file không được phép lưu trong GitHub public, dùng kho riêng đã được cấp quyền cho runner hoặc chờ xác nhận đường truyền an toàn.
- [Workflow dùng lại](../.github/workflows/redhead-render.yml) chạy một cảnh, tải đúng input artifact có SHA, chạy QA trên file đã mở, khóa biên nhận rồi render. Dùng [mẫu gọi workflow](templates/scene-call.yml) trong nhánh tập hoặc gọi từ workflow đã có. Mẫu dùng file `.ready` để mở một job thật. Sửa code hoặc tài liệu không kích hoạt render.
- Khi cần master, dùng cùng đường chạy với `profile: master` và có bản duyệt preview đúng SHA. Thêm âm thanh và ghép ở job riêng khi đủ cảnh. Preview có thể tắt tiếng để duyệt hình; ảnh 540p không được phóng thành master.

### Thoại và ghép đăng

Trên runner đã có FFmpeg, có thể dùng `bash redhead-production/tools/setup-voice.sh` rồi gọi:

```bash
"$RUNNER_TEMP/redhead-voice/venv/bin/python" redhead-production/tools/voice.py \
  redhead-production/episodes/der-lautlose-snack/plan.json audio-out \
  --model "$RUNNER_TEMP/redhead-voice/de_DE-thorsten-high.onnx"
```

Nếu dùng `--bed`, cung cấp `--bed-sha256` và bản nền có quyền, đúng timing. Tool xuất thoại riêng, WAV ghép, SRT và báo cáo kiểm đỉnh. Duyệt giọng và độ rõ bằng cách nghe file thật. Lấy WAV đã duyệt cùng các artifact (mỗi thư mục đặt theo scene ID) rồi chạy trên GitHub:

```bash
python3 redhead-production/tools/delivery.py redhead-production/episodes/der-lautlose-snack/plan.json \
  scene-artifacts approved-de-CH.wav --mix-sha256 APPROVED_WAV_SHA --output final
```

Lệnh kiểm số khung, SHA, kích thước và clock trước ghép. Kiểm lại video đã ghép ở kích thước điện thoại. Gói đăng gồm tiêu đề, mô tả, tags, SRT và link GitHub. Quốc gia cư trú chọn theo nơi ở thực, ngôn ngữ video chọn Đức hoặc Đức (Thụy Sĩ) nếu có. Lịch theo giờ Zürich, đổi sang giờ địa phương ở ngày đăng. Tránh đưa nhầm SRT lên trên chữ Đức đã cháy vào hình.

## Trạng thái bản mẫu

*Der lautlose Snack* hiện gồm đề cương, kế hoạch khung, Action gợi ý và SRT dự thảo. Chưa có cảnh .blend, bản thoại đã duyệt hoặc video render. Workflow CI của hệ thống kiểm cả trường hợp đúng và trường hợp chân không chạm sàn trên fixture nhỏ. Fixture dùng riêng để thử công cụ. Workflow CI không xuất hình hoặc video.
