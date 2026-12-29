"""EN04 scratch mix, with the two English voices from pilot/read.py."""
from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import resample, resample_poly
import soundfile as sf
from kokoro_onnx import Kokoro

folder = Path(__file__).resolve().parent
out = Path("out/audio")
out.mkdir(parents=True, exist_ok=True)
rate = 24000
track = np.zeros(rate * 40)
actor = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
lines = [
    (.49, 2.96, "Jax", "Our dog got grounded for a crime he didn't commit."),
    (3.28, 5.77, "Mom", "Twelve cookies for tomorrow. Hands off."),
    (6.24, 8.15, "Jax", "One cookie. Half each."),
    (8.40, 9.70, "Jax", "You keep watch."),
    (10.13, 12.98, "Jax", "I picked Dad because he's great under pressure."),
    (16.14, 18.27, "Jax", "Biscuit, please. You'll wake Mom."),
    (20.12, 21.95, "Jax", "Dad? Where's my half?"),
    (22.29, 23.61, "Mom", "Who woke me up?"),
    (23.94, 24.83, "Jax", "Biscuit!"),
    (25.05, 26.32, "Mom", "No couch tonight."),
    (27.06, 28.54, "Mom", "Let's check the camera."),
    (32.16, 34.87, "Mom", "Honey. Those are peanut butter biscuits."),
    (35.02, 35.98, "Mom", "For the dog."),
    (37.52, 38.65, "Mom", "Biscuit, up."),
    (38.84, 39.92, "Mom", "Dad, floor."),
]


def add(at, x, peak):
    start = round(at * rate)
    x = x[:len(track) - start].copy()
    x *= peak / max(.00001, abs(x).max())
    fade = min(120, len(x) // 2)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-fade:] *= np.linspace(1, 0, fade)
    track[start:start + len(x)] += x


def stamp(t):
    return f"00:00:{t:06.3f}".replace(".", ",")


subtitles = []
for start, end, who, text in lines:
    voice = "am_fenrir" if who == "Jax" else "af_heart"
    samples, sr = actor.create(text, voice=voice, speed=1.04, lang="en-us")
    assert sr == rate
    idx = np.flatnonzero(abs(samples) > .009)
    samples = samples[max(0,idx[0]-600):idx[-1]+1150]
    if who == "Jax":
        samples = resample_poly(samples, 100, 108)
    speed = len(samples) / (rate * (end-start))
    if speed > 1.01:
        raw = subprocess.check_output(
            ["ffmpeg","-v","error","-f","f32le","-ar","24000","-i","-",
             "-af",f"atempo={speed:.4f}","-f","f32le","-"],
            input=samples.astype("f").tobytes())
        samples = np.frombuffer(raw, dtype="f")
    print(who, start, len(samples)/rate, text, flush=True)
    add(start, samples, .76)
    subtitles.append(f"{len(subtitles)+1}\n{stamp(start)} --> {stamp(end)}\n{who}: {text}\n")
(out/"EN04.srt").write_text("\n".join(subtitles))


def sample(path):
    wav, sr = sf.read(path)
    if wav.ndim == 2:
        wav = wav.mean(axis=1)
    return resample_poly(wav, rate, sr)


effects = sample(folder / "cues.wav")
bark = effects[int(1.96*rate):int(2.36*rate)]
bark = resample(bark, int(len(bark)*1.34))
for at in (.055, 15.26, 29.26):
    add(at, bark, .75)
add(36.87, effects[int(4.73*rate):int(5.25*rate)], .51)
# A dry two-part crunch, aligned with the cookie disappearing on replay.
rng = np.random.default_rng(711)
crunch = np.zeros(12500)
for offset in (0, 520, 1190, 3800, 4300, 4810, 6170, 7500):
    crack = rng.normal(size=3000) * np.exp(-np.arange(3000)/rng.uniform(140,570))
    crunch[offset:offset+len(crack)] += crack
for at in (17.39, 31.39):
    add(at, crunch, .41)
for time, name, length, volume in [(2.92,'swish',.32,.21),(5.82,'lock',.17,.23),
                                    (15.66,'cloth',.22,.13),(22,'lock',.17,.26),
                                    (28.56,'swish',.28,.20),(38.36,'touch',.2,.15)]:
    fx = sample('pilot/foley/' + name + '.wav')
    add(time, fx[:int(length*rate)], volume)
t = np.arange(8400)/rate
throat = np.sin(2*np.pi*(125*t+12*np.sin(t*9))) * np.sin(np.pi*t/.35)**3
add(26.52, throat, .20)
sf.write(out/'EN04.wav', track, rate)
