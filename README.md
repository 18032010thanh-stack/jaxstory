# JAX Storytime

**[Hài gia đình qua lời kể của Jax](docs/storytelling.md) · [EN04 · Kịch bản 40 giây](en04/script.md) · [Phim thử EN04](en04/test/README.md) · [Nhà gia đình và ảnh kiểm tra](en04/README.md)**

**[Chuẩn hình và ánh sáng nhà gia đình](docs/environment.md) · [Cách chọn hành động chính](docs/storytelling.md#dựng-hành-động-hài)**

| Jax giao nhiệm vụ | Bố canh bánh | Nhà đầy đủ V2 |
|---|---|---|
| ![Phòng khách](en04/review/Conspiracy.jpg) | ![Bếp](en04/review/Lookout.jpg) | ![So sánh](en04/review/Full.jpg) |

Chuẩn màu và ánh sáng V2 đã duyệt. [Luật hỏi trước khi làm](AGENTS.md). Để dựng tiếp, mở [nhà nội thất vừa phải](en04/JAX-EN04-Balanced.blend). Dùng [nhà đầy đủ](en04/JAX-Family-Home.blend) khi cần lấy lại nội thất. Chờ repo thú cưng để đưa chuyển động vào.

## Thử nghiệm trước đây · Bố bị giật dây

**Đợt 1 · [Video thử 30 giây](review/JAX-Puppet-Pilot-30s.mp4) · [Lời thoại, bản đọc thử và kiểm tra chuyển động](pilot/README.md)**

**Bố bị giật dây** · [Kịch bản tiếng Việt và tình trạng dự án](docs/plan.md) · [9 cảnh Blender](scenes) · [16 ảnh thử](previews)

Nhánh riêng cho JAX Storytime. Phần Puppet Man bên dưới lưu các thử nghiệm bố cục và cảm xúc cũ.

Standalone long-form Blender project. The approved story plan is in [docs/plan.md](docs/plan.md). Original shorts and their production queue are managed separately on studio/jax-series.

## Sources

- JAX R6 parts and accessory data from jax_donut/A/avatars_classic and studio/library/characters. Wardrobe from studio/library/jax20/AI1/cast. See the included engine notice. Character assets retain their original rights.
- Dad V4 is the working Blender rig with Pal Hair 63690008 recolored black.
- Kenney CC0 packs from the pinned shorepine/kenney archive. Keep each kit's Textures directory alongside the GLBs. See assets/kenney/manifest.json and extra.json for paths, Git blob IDs and source URLs.

## Puppet Man • still review 01

Blender 4.3.2, Workbench. This is a staging pack, not a finished film. Open the packed scenes in camera view. Use the full Dad V4 file for the six original reactions. The story scenes add three faces for mind control, rage and grief. The cast and robot tests are rigid hierarchies and posed geometry, not finished animation controls. Echo is shown in its visible inspection state. The two-level image is a continuity guide, not a shot to show before the reveal.

![Family](previews/cast0.png)
![Cast](previews/cast1.png)
![Rescue machines](previews/robots.png)

| Mở đầu | Điểm nhấn | Phản ứng |
|---|---|---|
| ![](previews/pull0.png) | ![](previews/pull1.png) | ![](previews/pull2.png) |
| ![](previews/snap0.png) | ![](previews/snap1.png) | ![](previews/snap2.png) |
| ![](previews/hold0.png) | ![](previews/hold1.png) | ![](previews/hold2.png) |

![Ceiling tethers](previews/strings.png)
![After release](previews/floor.png)
![Through the wall](previews/hole.png)
![Clone continuity](previews/reveal.png)

## Rebuild

Run from this branch only with Blender 4.3.2 on PATH. Keep uncommitted scene edits in a copy, since these commands replace the named outputs.

    bash run cast bots
    bash run pull0 pull1 pull2 hole
    bash run snap0 snap1 snap2
    bash run hold0 hold1 hold2 floor strings reveal
    python3 scripts/check.py
    blender -b --disable-autoexec --python-exit-code 1 -P scripts/check_scenes.py

Files in scenes are the central samples and the cast lineup, not every pose. Rebuild other stills with the named arguments above. No automatic render on push. Keep heavy jobs on free GitHub Actions. No reference movie, borrowed audio or private credentials are included.

## Before motion
- Test clamp tracking through a full stride and the belt release in motion. The three sampled poses do not validate every intermediate contact.
- Add finger curl and wrist compensation, hand withdrawal, shoulder and ear contact for the grief beat. Render the reverse angle.
- Add the invisibility transition, clothesline, scene dressing, damaged states, secondary crowd and transformation. Check readable silhouettes after effects.
- Lock a fresh voice and sound timeline before final animation. Never use these static setups as a production signoff.

## Trước khi dựng phim
Đọc [skill diễn xuất](ACTING_SYSTEM/SKILL.md) và [tiến độ](ACTING_SYSTEM/COVERAGE.json). Tra cứu trước khi tạo mới. Chạy bộ kiểm tra trước khi render.
