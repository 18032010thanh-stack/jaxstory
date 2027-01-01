# Thư viện động tác R6 cho Jax Story

Bộ cục bộ có **106 file Blender**, mỗi file chứa **một Action** có thể sửa bằng Dope Sheet hoặc Graph Editor và một rig R6 sáu khớp để xem thử. File được tạo bằng Blender 5.1.2, timeline 60 fps.

## Lấy đúng nhánh

```bash
git clone --single-branch --branch viet/jax-r6-motion https://github.com/18032010thanh-stack/jaxstory.git
cd jaxstory
git branch --show-current
```

Nhánh đúng là `viet/jax-r6-motion`. Thư mục `assets/r6-blender/` chứa danh mục và ba clip đồ uống do **connectos** chia sẻ với quyền sử dụng được ghi trên Creator Store. Bản đầy đủ trên máy xuất nằm tại `D:/Roblox/R6 Blender Transfer/R6 Blender/`. Các dòng ghi «Cục bộ» cần lấy từ bản đầy đủ.

## Mở và ghép động tác

1. Chọn file theo **công dụng** ở bảng dưới. Mở bằng Blender 5.1.2 hoặc bản tương thích rồi nhấn Space để xem trên rig R6 đi kèm.
2. Để ghép vào cảnh, mở file cảnh, chọn **File → Append**, chọn file clip, mở thư mục **Object** và lấy `R6 Rig` cùng các mesh đi kèm. Đây là cách giữ đúng dáng khớp của rig mẫu.
3. Nếu rig đích có cùng khớp **và cùng tư thế bind**, có thể Append thư mục **Action** rồi gán Action trong **Dope Sheet → Action Editor**. Với rig khác tư thế bind, retarget và so lại tay, chân, đầu trước khi dùng.
4. Đặt FPS cảnh thành 60 hoặc scale keyframe theo tỉ lệ `FPS cảnh / 60`. Dời keyframe tới nhịp thoại hoặc vị trí cần diễn. Các pha nhảy, đi và chạy cần đặt thêm đường di chuyển cho rig nếu nhân vật phải đi qua sân. Kiểm tra tiếp xúc khi có ghế, ly, lon hoặc vô lăng.
5. Render chỉ qua **GitHub Actions**. Dùng workflow của cảnh đích sau khi chuẩn bị bố cục, camera và ánh sáng.

## Prompt cho AI

```text
Dùng repo 18032010thanh-stack/jaxstory và nhánh viet/jax-r6-motion.
Kiểm tra git branch --show-current trước khi sửa. Đọc assets/r6-blender/README.md.
Chọn clip theo cột Công dụng. Tra đúng tên file và nguồn trong bảng.
Clip ghi GitHub nằm ngay trong assets/r6-blender/. Clip ghi Cục bộ nằm tại
D:/Roblox/R6 Blender Transfer/R6 Blender/ trên máy có thư viện. Nếu file
cục bộ không có trong môi trường, báo đúng tên file thiếu.
Mỗi file có một Action R6 và timeline 60 fps. Khi ghép, kiểm tra tên khớp,
tư thế bind, tỷ lệ FPS và chạm đạo cụ. Giữ camera và nhịp thoại của cảnh.
Chỉ render bằng GitHub Actions.
```

## Danh mục

Các mô tả emote là gợi ý chọn clip theo tên và nhóm. Thời lượng tính từ keyframe cuối. Tham số nội suy và kênh biến đổi đã được chuyển sang Blender để chỉnh tiếp.

| File | Tên tiếng Việt | Công dụng | Giây | Nguồn | Vị trí |
|---|---|---|---:|---|---|
| `001-climb.blend` | Leo | Leo thang hoặc bám lên bề mặt. | 1.05 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `002-crouch.blend` | Khom người | Hạ thấp người để núp hoặc chui qua vật cản. | 2.00 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `003-crouch-walk.blend` | Đi khom | Tiến trong tư thế thấp. | 1.00 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `004-default-dance.blend` | Điệu nhảy mặc định | Dùng cho tiết mục ngắn hoặc nhóm nhảy đồng bộ. | 6.70 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `005-fall.blend` | Rơi | Diễn pha hạ xuống, ghép với tư thế tiếp đất. | 1.11 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `006-freestylin.blend` | Nhảy tự do | Nhảy trong tiệc hoặc thi nhảy. | 6.17 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `007-godlike.blend` | Tạo dáng siêu nhiên | Màn xuất hiện có hiệu ứng ánh sáng. | 7.13 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `008-head-bop.blend` | Gật đầu theo nhịp | Nhún đầu khi nghe nhạc. | 1.83 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `009-hype.blend` | Điệu Hype | Biểu diễn hoặc ăn mừng. | 3.57 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `010-idle.blend` | Đứng chờ | Tư thế nền khi nhân vật đứng yên. | 7.78 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `011-idle-2.blend` | Đứng chờ 2 | Đổi dáng đứng cho nhân vật phụ. | 6.27 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `012-idle-3.blend` | Đứng chờ 3 | Thêm một tư thế đứng nền. | 10.00 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `013-idle-4.blend` | Đứng chờ 4 | Phân biệt dáng đứng khi nhiều người chung khung. | 5.93 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `014-idle-5.blend` | Đứng chờ 5 | Biến thể đứng yên cho dàn nhân vật. | 8.00 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `015-imaginaaation.blend` | Tưởng tượng | Chuyển vào cảnh tưởng tượng hoặc màn biểu diễn. | 3.83 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `016-jump.blend` | Bật nhảy | Tư thế bật. Ghép quỹ đạo nếu cần cả rig rời sàn. | 0.52 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `017-jump-2.blend` | Bật nhảy 2 | Biến thể tư thế bật nhảy. | 0.60 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `018-land.blend` | Tiếp đất | Nối ngay sau clip nhảy hoặc rơi. | 0.67 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `019-let-s-drive.blend` | Giả lái xe | Căn ghế, vô lăng và tay theo clip. | 11.98 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `020-levitate.blend` | Lơ lửng | Cảnh mơ, bay tại chỗ hoặc mất trọng lực. | 5.88 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `021-orange-justice.blend` | Điệu Orange Justice | Màn nhảy sôi động trong khung rộng. | 6.17 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `022-pumpernickel.blend` | Điệu Pumpernickel | Tiết mục nhảy ngắn hoặc nhảy nhóm. | 3.37 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `023-robot.blend` | Nhảy rô-bốt | Biểu diễn với dáng cứng và nhịp giật. | 9.83 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `024-robot-2.blend` | Nhảy rô-bốt 2 | Biến thể cho tiết mục rô-bốt. | 15.97 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `025-run.blend` | Chạy | Di chuyển nhanh qua khung hình. | 0.65 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `026-run-2.blend` | Chạy 2 | Biến thể chạy cho nhân vật khác. | 0.65 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `027-sick-flip.blend` | Lộn người | Pha nhào lộn khi biểu diễn hoặc chơi thể thao. | 3.47 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `028-stretch.blend` | Vươn vai | Động tác duỗi tay khi nghỉ hoặc khởi động. | 5.20 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `029-swim-idle.blend` | Chờ dưới nước | Giữ tư thế khi ở dưới nước. | 3.29 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `030-walk.blend` | Đi bộ | Đi bình thường trong cảnh. | 1.01 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `031-walk-2.blend` | Đi bộ 2 | Biến thể đi bộ cho nhân vật khác. | 0.98 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `032-worm.blend` | Điệu Con sâu | Nhảy sát sàn. | 0.57 | [Creator Store](https://create.roblox.com/store/asset/72902007749303) | Cục bộ |
| `033-backwardsjump2ndpart.blend` | Nhảy lùi, pha 2 | Pha giữa cú nhảy lùi. | 0.25 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `034-backwardsjump3rdpart.blend` | Nhảy lùi, pha 3 | Nối đoạn giữa sang pha kết. | 0.50 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `035-backwardsjumpend.blend` | Nhảy lùi, kết thúc | Kết động tác rồi chuyển sang dáng tiếp đất. | 0.50 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `036-backwardsjumpstart.blend` | Nhảy lùi, lấy đà | Pha bắt đầu bật ra sau. | 0.25 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `037-crouchidle.blend` | Khom tại chỗ | Giữ thấp người khi đứng yên. | 1.00 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `038-crouchwalk.blend` | Đi khom kiểu platformer | Tiến dưới vật cản hoặc khi núp. | 1.33 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `039-dive1.blend` | Lao người 1 | Pha lao về trước để vượt vật cản. | 0.25 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `040-dive2.blend` | Lao người 2 | Biến thể lao người cho cảnh vượt vật cản. | 0.33 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `041-fall.blend` | Rơi | Diễn pha hạ xuống, ghép với tư thế tiếp đất. | 0.33 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `042-goincrouch.blend` | Vào thế khom | Chuyển từ đứng sang khom. | 0.25 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `043-jump.blend` | Bật nhảy | Tư thế bật. Ghép quỹ đạo nếu cần cả rig rời sàn. | 0.25 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `044-jumpidle.blend` | Tư thế trên không | Giữ tư thế giữa các pha nhảy. | 0.25 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `045-longjump.blend` | Nhảy xa | Vượt khoảng trống. Ghép đường bay tiến về trước. | 0.67 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `046-stopgoincrouch.blend` | Dừng rồi khom | Nối từ di chuyển sang tư thế thấp. | 0.25 | [Creator Store](https://create.roblox.com/store/asset/18306424309) | Cục bộ |
| `047-falling-animation.blend` | Rơi, bản Free R6 | Biến thể rơi trước khi tiếp đất. | 1.00 | [Creator Store](https://create.roblox.com/store/asset/18218383532) | Cục bộ |
| `048-idle-animation.blend` | Đứng chờ, bản Free R6 | Biến thể đứng nền khi chờ. | 2.00 | [Creator Store](https://create.roblox.com/store/asset/18218383532) | Cục bộ |
| `049-jumping-animation.blend` | Nhảy, bản Free R6 | Biến thể bật nhảy. | 0.47 | [Creator Store](https://create.roblox.com/store/asset/18218383532) | Cục bộ |
| `050-running-animation.blend` | Chạy, bản Free R6 | Biến thể chạy qua khung. | 0.80 | [Creator Store](https://create.roblox.com/store/asset/18218383532) | Cục bộ |
| `051-walking-animation.blend` | Đi bộ, bản Free R6 | Biến thể đi ở trường, quán hoặc đường phố. | 0.93 | [Creator Store](https://create.roblox.com/store/asset/18218383532) | Cục bộ |
| `052-around-town.blend` | Điệu Around Town | Nhảy nhóm hoặc biểu diễn ngoài phố. | 7.97 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `053-baby-dance.blend` | Điệu nhảy em bé | Tiết mục nhảy kiểu trẻ con. | 0.87 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `054-bodybuilder.blend` | Khoe cơ | Tạo dáng thể hình. | 10.13 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `055-bone-chillin-pop.blend` | Điệu Bone Chillin’ Pop | Tiết mục Halloween hoặc sân khấu ma quái. | 3.38 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `056-cartwheel.blend` | Nhào bánh xe | Thể dục, xiếc hoặc khoe nhào lộn. | 2.08 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `057-checking-my-angles.blend` | Tìm góc lên hình | Tạo dáng trước gương hoặc máy quay. | 3.98 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `058-dolphin-dance.blend` | Điệu Cá heo | Nhảy theo chủ đề biển. | 1.55 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `059-dorky-dance.blend` | Điệu nhảy vụng | Màn biểu diễn cố tình vụng về. | 8.17 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `060-elevate.blend` | Động tác Elevate | Biểu diễn hoặc cảnh có hiệu ứng nâng người. | 9.08 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `061-ericdoa-dance.blend` | Điệu Ericdoa | Nhảy solo hoặc quay clip. | 4.15 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `062-face-frame.blend` | Tạo khung quanh mặt | Chụp ảnh cận hoặc khoe mặt. | 6.62 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `063-fall-back-to-float.blend` | Ngả rồi lơ lửng | Cảnh mơ hoặc mất trọng lực. | 7.00 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `064-fancy-feet.blend` | Bước chân điệu nghệ | Thi nhảy hoặc quay cận bước chân. | 14.17 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `065-fashion-roadkill.blend` | Tiết mục Fashion Roadkill | Trình diễn thời trang cường điệu. | 8.90 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `066-fashionable.blend` | Tạo dáng thời trang | Giới thiệu bộ đồ mới hoặc chụp ảnh. | 11.47 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `067-fast-hands.blend` | Tay nhanh | Động tác tay khi biểu diễn. Căn lại nếu tay cần chạm vật. | 2.77 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `068-festive-dance.blend` | Điệu nhảy lễ hội | Cảnh tiệc, ngày lễ hoặc nhảy nhóm. | 6.15 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `069-flex-walk.blend` | Đi bộ khoe dáng | Bước qua khung hình với dáng phô trương. | 3.63 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `070-floss-dance.blend` | Điệu Floss | Màn nhảy vung tay qua hai bên người. | 1.97 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `071-flowing-breeze.blend` | Điệu Gió nhẹ | Đoạn biểu diễn mềm hoặc chuyển nhịp. | 8.33 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `072-greatest.blend` | Điệu Greatest | Giới thiệu nhân vật bằng một màn nhảy. | 3.80 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `073-heart-shuffle.blend` | Điệu bước trái tim | Nhảy vui theo cặp hoặc nhóm. | 6.12 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `074-heart-skip.blend` | Điệu Heart Skip | Tiết mục nhảy nhẹ trong cảnh vui. | 4.63 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `075-hero-landing.blend` | Đáp đất kiểu siêu anh hùng | Tư thế sau khi nhân vật đáp xuống. | 3.43 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `076-iconic-it-grrrl.blend` | Điệu Iconic IT Grrrl | Tiết mục thời trang hoặc biểu diễn. | 2.90 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `077-imdyinggg-air-guitar-knee-slide.blend` | Ghita tưởng tượng và trượt gối | Màn rock kết bằng trượt gối. | 5.83 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `078-line-dance.blend` | Nhảy theo hàng | Xếp nhiều nhân vật thành hàng và nhảy đồng bộ. | 10.80 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `079-mean-girls-dance-break.blend` | Đoạn nhảy Mean Girls | Biểu diễn nhóm trong trường hoặc trên sân khấu. | 9.53 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `080-megan-dance.blend` | Điệu Megan | Màn nhảy solo hoặc cảnh nhân vật quay clip. | 7.50 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `081-monkey.blend` | Điệu Khỉ | Biểu diễn bắt chước khỉ. | 6.63 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `082-nba-monster-dunk.blend` | Úp rổ mạnh | Cảnh bóng rổ. Căn bóng, rổ và quỹ đạo bật. | 3.08 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `083-old-town-road-dance.blend` | Điệu Old Town Road | Tiệc hoặc biểu diễn kiểu cao bồi. | 3.50 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `084-piano-hands.blend` | Tay chơi piano | Giả chơi đàn. Căn tay theo phím nếu có đạo cụ. | 1.32 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `085-quiet-waves.blend` | Điệu Sóng nhẹ | Biểu diễn nhẹ hoặc làm chuyển động nền. | 9.58 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `086-rock-out.blend` | Biểu diễn rock | Cảnh ban nhạc hoặc sân khấu. | 6.43 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `087-samba.blend` | Điệu samba | Lễ hội, tiệc hoặc sân khấu. | 6.80 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `088-show-dem-wrists.blend` | Khoe cổ tay | Khoe đồng hồ, vòng tay hoặc tạo dáng. | 4.28 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `089-shuffle.blend` | Bước nhảy shuffle | Cảnh cần bước chân nhịp nhàng và đồng bộ. | 1.00 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `090-side-to-side.blend` | Chuyển động sang hai bên | Lắc người qua lại trong cảnh ca múa. | 3.97 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `091-strut.blend` | Sải bước tự tin | Catwalk hoặc bước vào phòng tự tin. | 8.25 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `092-sturdy.blend` | Điệu Sturdy | Thi nhảy hoặc biểu diễn đường phố. | 5.07 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `093-swan-dance.blend` | Điệu Thiên nga | Múa hoặc tạo dáng sân khấu. | 9.72 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `094-t-pose.blend` | Dáng chữ T | Dang tay ngang khi tạo hình nhóm. | 4.27 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `095-take-me-under.blend` | Điệu Take Me Under | Tiết mục solo hoặc cắt xen trong montage. | 1.88 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `096-the-zabb.blend` | Điệu The Zabb | Thêm kiểu nhảy riêng cho một nhân vật. | 1.00 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `097-tilt.blend` | Nghiêng người | Tạo dáng nghiêng hoặc nối tư thế. | 4.50 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `098-top-rock.blend` | Điệu Top Rock | Mở đầu tiết mục breakdance. | 7.63 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `099-twirl.blend` | Xoay người | Xoay một vòng để khoe đồ hoặc đổi tư thế. | 3.75 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `100-uprise.blend` | Động tác Uprise | Biểu diễn hoặc xuất hiện với chuyển động đi lên. | 2.83 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `101-victory-dance.blend` | Điệu chiến thắng | Ăn mừng thắng một trò chơi. | 5.47 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| `102-yungblud-happier-jump.blend` | Cú nhảy Happier | Đoạn biểu diễn có nhịp bật. | 13.33 | [Creator Store](https://create.roblox.com/store/asset/91551158275178) | Cục bộ |
| [103-mo-do-uong.blend](./103-mo-do-uong.blend) | Mở đồ uống | Mở nắp trước khi cầm hoặc uống. | 2.08 | [Creator Store](https://create.roblox.com/store/asset/11947151263) | GitHub |
| [104-cam-do-uong-cho.blend](./104-cam-do-uong-cho.blend) | Cầm đồ uống chờ | Giữ ly hoặc lon giữa các ngụm hay trong lúc nói chuyện. | 3.32 | [Creator Store](https://create.roblox.com/store/asset/11947151263) | GitHub |
| [105-uong.blend](./105-uong.blend) | Uống | Diễn một ngụm. Căn đạo cụ theo bàn tay. | 2.98 | [Creator Store](https://create.roblox.com/store/asset/11947151263) | GitHub |
| `106-ngoi-cui-dau-nhe.blend` | Ngồi, cúi đầu nhẹ | Ngồi chờ, nghe giảng hoặc nhìn xuống bàn. | 1.73 | [Creator Store](https://create.roblox.com/store/asset/14304628814) | Cục bộ |
