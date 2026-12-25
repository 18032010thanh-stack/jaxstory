"""Assemble a contiguous image sequence and check the decoded delivery file."""
import json
import os
from pathlib import Path
import subprocess
import sys
import wave


def frames(folder, n):
    if not 2 <= n <= 1800:
        raise ValueError("Invalid frame count")
    actual = {p.name for p in folder.glob("*.png")}
    if actual != {f"{i:04d}.png" for i in range(1, n + 1)}:
        raise ValueError("Unexpected or missing frames")


def check_mix(path, n):
    with wave.open(str(path), "rb") as src:
        if (src.getframerate(), src.getnchannels(), src.getnframes()) != (48000, 2, n * 1600):
            raise ValueError("Need stereo PCM 48 kHz with 1600 samples per frame")
        if len(src.readframes(n*1600)) != n*1600*2*src.getsampwidth():
            raise ValueError("Truncated audio")


def meter_check(target):
    # The bar is centered at y=300 in the 270 x 480 calibration frame.
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", target,
        "-vf", "crop=270:12:0:294", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ])
    size = 270 * 12 * 3
    if len(raw) != 30 * size:
        raise ValueError("Expected 30 calibration frames")
    counts = [sum(raw[j] - raw[j+1] > 70 for j in range(k, k+size, 3))
              for k in range(0, len(raw), size)]
    if counts[-1] - counts[0] < 500 or sum(b > a for a,b in zip(counts,counts[1:])) < 23:
        raise ValueError("Calibration motion missing or incorrect")
    print("Meter motion verified", counts[0], counts[-1])


def main(mode):
    width = {"phone": 540, "smoke": 270, "silent": 540, "preview": 540, "final": 1080}[mode]
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Encoding is reserved for GitHub Actions")
    out = Path("out")
    n = int((out / "count").read_text())
    frames(out / "frames", n)
    if mode == "phone":
        if n != 144:
            raise ValueError("Invalid phone timeline")
        for f in (53, 77, 103):
            data = (out / "frames" / f"{f:04d}.png").read_bytes()
            (out / f"phone-{f}.png").write_bytes(data)
    target = str(out / "video.mp4")
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-framerate", "30",
           "-start_number", "1", "-i", "out/frames/%04d.png"]
    if mode in ("preview", "final"):
        check_mix("public/mix.wav", n)
        cmd.extend(["-i", "public/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:a", "aac", "-b:a", "192k"])
    subprocess.run(cmd + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                          "-movflags", "+faststart", target], check=True)
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames",
                                   "-show_streams", "-of", "json", target])
    streams = json.loads(raw)["streams"]
    v = streams[0]
    if (v["codec_name"], v["width"], v["height"], v["avg_frame_rate"], int(v["nb_read_frames"])) != (
            "h264", width, width * 16 // 9, "30/1", n):
        raise ValueError("Bad video stream")
    if mode in ("preview", "final"):
        a = streams[1]
        if (a["codec_name"], a["sample_rate"], a["channels"]) != ("aac", "48000", 2) or abs(
                float(a["duration"]) - n / 30) > 1 / 30:
            raise ValueError("Bad audio stream")
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", target, "-f", "null", "-"], check=True)
    if mode == "smoke":
        meter_check(target)
    (out / "probe.json").write_bytes(raw)
    print(f"PASS {mode}: {width}x{width*16//9}, {n} frames at 30 fps")


if __name__ == "__main__":
    main(sys.argv[1])
