# JAX Storytime — System V1

**Default for new Jax Family productions: English script, English voice, English subtitles and direct V1.1 → V1.2. Vietnamese only for conversation with the owner. Production Blender render only on actual authorized free GitHub Actions runners; [runner workflow](GITHUB_RUNNERS.md).** [Open the executable staged workflow and invariant/QA/audio instructions](STYLIZED_STAGES.md). The exact-source V1 workflow below is reserved for explicitly historic jobs (pinned earlier exact tools for their existing job identities); it is not a compulsory first film before V1.1.

Bộ công cụ thực thi cho Dot điều phối dựng V1. [Current English/recorded-audio/GitHub-only tests](FAMILY_POLICY_TESTED.md). Nhánh hệ thống không dựng tập mới và không đụng tới V2 cũ. Quy trình V1.1/V1.2 mới không có bản V1 y hệt trước hoặc phase pre-render riêng. Nhánh này không sửa các nhánh production cũ.

Đọc [quy trình](OPERATIONS.md) để phân công năm private agent + Root và duyệt cảnh; [pins](pins.json) trỏ đúng nhân vật/rig/Misc gốc; [scene ledger](scene-ledger.example.json) gộp câu chuyện, lỗi, QA và checkpoint. [Release index](release-index.json) chỉ ghi phiên bản V1 đã được duyệt thật, không lấy bản thử làm mặc định.

## Chạy thử đầu vào thật của công cụ

Cần Linux, Python 3.10+ với Pillow, Blender 4.3.2 đã thử và FFmpeg/ffprobe (libx264 + AAC). Dùng GitHub plugin hoặc CLI; giữ đúng hai thư mục bên dưới khi tải có chọn lọc:

```sh
git clone --filter=blob:none --sparse --branch studio/v1-production-system-20261231 \
  https://github.com/18032010thanh-stack/jaxstory.git jax-v1-system
cd jax-v1-system
git sparse-checkout set production-v1-system production-assets/tools/frame-receipt
python3 production-v1-system/smoke_test.py /tmp/jax-v1-smoke-new
```

Nếu Git clone bị chặn, dùng GitHub connector tải các file nhánh đúng commit và thư mục helper; không cần hydrate 1+ GB tài sản cũ. Nếu thiếu Python Pillow/Blender/FFmpeg hoặc runner, báo đúng phần không thể chạy. Production không dùng cloud render fallback; test-only fixture được phép chạy tại môi trường kiểm thử. Test tạo clip/khối 3D tổng hợp, không cần tài sản riêng của bạn. Thư mục output phải chưa tồn tại. Đây không phải benchmark của tập thật.

## Mỗi tập: dữ liệu riêng, không đẩy lên public

1. `mkdir -p private-work/scene-01/try-01`. Dùng
   `python3 production-v1-system/v1.py source /path/to/authorized-source.mp4 private-work/scene-01/try-01/source-clock.json`.
   ffprobe lập bảng PTS thật theo timebase; map mỗi k ở k/30 đến frame nguồn hiện hành. Ví dụ CFR 60 → 30 lấy ordinal 0,2,4…; sai lệch thời lượng do lượng tử hóa cuối tối đa dưới một frame output. Không làm optical interpolation. Cần xác minh riêng nguồn có clock lỗi/thiếu PTS.
2. Producer tạo packed `native.blend` source-specific với active scene camera, animation đã dựng theo mapping, dọc 1080×1920/30; chọn engine cần thiết theo hình thực. Copy [spec mẫu](spec.example.json) sang `spec.json`, sửa inclusive output ordinals 0-based, Blender frame khởi đầu, engine/backend và deps. Deps là **file thật bên trong thư mục job**; thêm authoring scripts, pin/lock, source-related evidence cần phục hồi. Tool không tự chép raw source; nguồn vẫn lưu ở kho private hợp lệ. Đóng và mở lại thử cast/Misc/props cho đúng. Worker chạy autoexec off; phải bake hoặc chuẩn bị rig/data bằng quy trình được phép nếu replay cần handler ngoài. Không nạp script nhúng tùy tiện.
3. (Legacy exact: job production mới phải là scope historic rõ ràng, có language policy/script đã khóa và audio provenance; job synthetic test-only không dùng sản xuất. Để restore job cũ dùng đúng commit tool cũ.) Nếu chạy từ repo root, đặt `V=production-v1-system/v1.py`, `J=private-work/scene-01/try-01`, `B=private-backup-staging`. Dùng:

   ```sh
   # On authorized actual GitHub prepare runner:
   python3 "$V" init "$J"
   python3 "$V" checkpoint "$J" "$B" input-lock
   # Root admission, partition, worker render, aggregate per GITHUB_RUNNERS.md.
   python3 "$V" runner-partition "$J" private/capacity.json private/runner-plan.json --workers 2
   # On the authorized GitHub worker:
   python3 "$V" render "$SHARD_JOB" --threads 2 --limit 16 --runner-plan "$PLAN" --shard shard-01 --runner-proof "$JOB_PROOF"
   python3 "$V" checkpoint "$SHARD_JOB" "$B" chunk-001
   # Root merges actual verified provider results:
   python3 "$V" runner-aggregate "$J" private/runner-plan.json private/provider-results.json private/shard-01 private/shard-02
   python3 "$V" plan "$J" --deep
   python3 "$V" picture "$J" private-work/review-scene-01
   ```

   Trước batch nặng, chuyển snapshot/object của `input-lock` tới kho riêng được phép, tải lại thử và chạy restore sạch. Làm tương tự định kỳ khi có chunk mới; mỗi snapshot tái dùng các object cùng hash. `checkpoint` là staging local, **không** tự upload hoặc chứng minh lưu ngoài máy. Cần giữ cả `snapshots/` và `objects/` trong kho thật. Sử dụng authorized provider; ghi riêng ID/biên nhận tải lại và digest. Lần resume:

   ```sh
   python3 "$V" restore private-downloaded-store private-work/scene-01/try-01-restored chunk-001 MANIFEST_SHA256
   # Resume only assigned missing range on same authorized GitHub runner context;
   # otherwise partition new actual runner job after proof, not cloud.
   python3 "$V" render private-work/scene-01/try-01-restored --threads 2 --runner-plan "$PLAN" --shard shard-01 --runner-proof "$JOB_PROOF"
   ```

   `MANIFEST_SHA256` lấy từ receipt đã sao lưu, không tự đọc hash từ bản tải không tin cậy rồi gọi đó là kiểm chứng. Job lock bao gồm bytes native, deps, clock, engine, backend, executable và tools. Nếu đổi input phải tạo attempt mới; không sửa lock cũ. Tool tách staging (kể cả frame viết dở) khỏi chunk committed đã decode/hash; resume chỉ giữ chunk exact, re-render các ordinal chưa commit. `plan` dùng SHA bytes đối với receipt đã decode; `--deep` kiểm lại decoded RGB. Verifier không thay QA hình.

4. QA5 xem `scene-mute.mp4` tại kích thước điện thoại, root kiểm độc lập, lưu evidence đúng job và video hash; kiểm actual seam khi có cảnh kế. Sau cảnh và cả tập qua review, chuẩn bị mix đã được phép 48 kHz stereo PCM WAV đúng 1600 sample/kênh/frame. Ghép đúng thứ tự (đối với exact historic production, thêm `--audio-evidence private-audio/audio.json` theo policy, không bỏ provenance; chỉ fixture 96×160 được phép numeric test signals):

   ```sh
   python3 "$V" compose /path/to/authorized-mix.wav private-work/V1-output \
     private-work/scene-01/try-01 private-work/scene-02/try-01
   ```

   `compose` yêu cầu phủ đủ source map, không lỗ/chồng; một encode hình từ raw, mux AV không encode lại hình, kiểm decoded picture SHA hai MP4, 30fps PTS và sample clock. `V1-mute.mp4` và `V1-AV.mp4` trước hết là ứng viên kỹ thuật. Chỉ đưa vào release index khi review người thật/AI độc lập trên video thực đã đúng phạm vi; không gán nghe bằng tai từ thông số. Cue sync, loudness/true peak và license cần người làm audio kiểm, tool này không tự xác minh nội dung âm thanh.

## Sửa phạm vi, giữ đúng phần đạt

- Frame chưa xuất hiện trong chunk committed không được đếm, kể cả Blender đã viết file thử. Hai process trên cùng job khóa bằng flock; parallel chỉ trên job độc lập hoặc phối hợp bằng người điều phối, không dùng shared lock host làm distributed lock. Một lần gọi `render` giữ một phiên Blender; `--limit` theo chi phí mất batch, `--only 120:149` dùng cho phạm vi inclusive.
- Attempt mới mặc định không thừa hưởng bất kỳ frame hay kết quả QA nào. Nếu có evidence từ **actual loaded evaluated state** cho toàn bộ ảnh hưởng render (cast, pose, rig/Misc, camera, set/props, material/light, effects, settings, backend), khóa file digest qua spec field `"evaluated_states":"states.json"` và thêm file vào `dependencies` của cả hai attempt. Format tối thiểu: `{"method":"loaded-evaluated-render-state-v1","frame_states":{"0":"SHA256_OF_FULL_EVALUATED_STATE"}}`. Công cụ không tự suy ra equivalence cho một scene thật. Fixture chỉ fingerprint khối/camera/vật liệu đơn giản của test.
- `carry-plan OLD NEW` báo candidate khi state hashes khớp. Producer render fresh witness của attempt mới trong mỗi khoảng sẽ giữ, QA5 và Root so RGB exact qua native/receipt và duyệt phạm vi. `carry OLD NEW EVIDENCE.json` chỉ copy những ordinal chưa render, giữ exact bytes và provenance khi identity, reviewer khác producer, range, hashes và **fresh** matching witness cùng đạt. Mẫu evidence dưới đây. Không tự cấp evidence, không carry nếu ánh sáng toàn cảnh/sim/render deps thay đổi không chứng minh được. Rerender phần còn thiếu rồi xem cả cảnh + seam; PASS cũ không chuyển sang.

```json
{
  "old_job_sha256": "<actual old job.json SHA256>",
  "new_job_sha256": "<actual new job.json SHA256>",
  "producer": "agent-2",
  "independent_qa": "agent-5",
  "root": "coordinator",
  "loaded_state_equivalence_reviewed": true,
  "basis_note": "<actual locked evidence and justification for scope>",
  "ranges": [[0, 32]],
  "witness_ordinals": [0]
}
```

Không chép code/biên nhận làm chứng nhận: thiếu shot, thay rig/camera, nghe chưa kiểm, kho chưa tải lại, runner chưa chạy đều ghi thật. Cấm nhạc/SFX sinh bằng code/procedural/algorithmic. Chỉ dùng vật liệu người dùng cung cấp khi quyền và chất lượng được xác minh, hoặc bản thu/recording hợp pháp trong nguồn được phép; giọng nói từ bản thu có quyền hoặc công cụ speech nếu owner chấp thuận. Code chỉ trim/mix/retime/separate/convert, không compose/synthesize nhạc/SFX. Không truy xuất nhạc bảo hộ từ ngoài.

### Camera and world regression
For all new stylized scene jobs, add the source-specific immutable `cinematic_plan`, covering all output ordinals. See [CINEMATIC_REGRESSION.md](CINEMATIC_REGRESSION.md) and `cinematic-plan.example.json` for the whole-episode preflight and actual loaded-camera/closed-solid/depth checks. The diagnostics support independent review; do not mistake them for visual or story approval.

## Agent activity and runner status

Use [AGENT_STATUS.md](AGENT_STATUS.md) and [agent-status.example.json](agent-status.example.json) for the four-video batch lifecycle, including idle, waiting, paused and stopped agents. For a single video, keep the specialist allocation in [GITHUB_RUNNERS.md](GITHUB_RUNNERS.md); for four, one producer owns each episode and A5 independently reviews all four. Separate actual agent activity from GitHub run status.
