# Teacher V1 — original picture-synchronous score and Foley

This is the exact original separately synthesized sound production for Teacher V1's accepted 2359-picture native 60 Hz timeline. Final vertical picture uses even source ordinals F0, F2, …, F2358, 1180 frames at 30 fps, 39.3333333333 s. Audio is 48 kHz stereo PCM, 16-bit, exactly 1,888,000 samples per channel. It is technical production evidence, not an audio listening approval, separate user-facing audio release or final video gate.

The score is an original 138 BPM D-minor-centered phonk-inspired instrumental with dry oscillator/FM metallic plucks, controlled midrange bass harmonics, synthetic percussion, changing groove and original comic instrumental bathroom/PA phrase. No protected track, artist/model imitation, imported sample, user reference audio, cloned speech, narration or vocal/laughter recording. No external audio assets were downloaded; all Foley and all music were synthesized from original oscillator/noise/envelope coefficients. Credits are to this project's original procedural score and Foley production.

Meaningful individual events are documented in audio_original_manifest.json and audio_cue_picture_evidence.json, including physical red switch F343, original incoming phone, each of nine paper releases and actual support contacts, first grade appearance, coffee recoil/spray, actual microphone reveal, grade marks, PA crackle, original phone release F2314 and actual landing F2324, and harmless original theatrical light/haze flourish. Original non-diegetic accents are explicitly labeled. No invented footsteps, human voices, ambient background noise or laughter. The actual accepted picture action was used to align events; the original reference soundtrack was not used.

The original continuous source clock is preserved exactly: event F has onset sample F×800, and first represented final picture is even ordinal F+F%2; odd source events may precede the next even picture by 1/60 s, with no retiming or drift. Every event timeline, source-even mapping, generated waveform onset and measured score/Foley local RMS is in the manifest and QA receipt.

## Restore the four original WAV files

Requires Python 3 and Zstandard CLI. Transfer parts use ordered checksum-verified deterministic tar.ustar.zstd; each part is ≤3.9 MB.

    python3 scripts/restore_transport.py --group audio --output local-audio

The archive contains exactly the original score stem, original action Foley stem, unmastered synchronized mix, and exact picture-sync mastered WAV. The final master SHA-256 is `25bde2a0be5ac7a63d86906a62ff93bc602e1649dd1050895f3181a18a806060`. All four streams fully decode; every fresh independent deterministic reproduction WAV is byte-identical to its production counterpart.

## Recreate original score and mastering locally

Python 3, NumPy and SciPy; FFmpeg/ffprobe for loudness and decode. No networking, source audio, font, sample pack, sound model or third-party recording is required.

    python3 scripts/create_teacher_score_foley.py --output reproduced-audio
    python3 scripts/master_teacher_audio.py --output reproduced-audio

Master integrated loudness -16.87 LUFS, true peak -1.94 dBTP, 0 clipped PCM samples, stereo-linked mastering without any sample delay, and mono folding -0.004 dB RMS relative to stereo. Signal QA confirms score ducking, meaningful event onsets and full decode; **perceptual listening not verified** because the current processing environment cannot hear the mix. Original creative sound quality may still require listening feedback.

When muxing exact final 1180@30 picture with AAC 192 kb/s stereo, retain `-ar 48000 -movie_timescale 48000` to avoid a movie metadata millisecond rounding loss. The tested exact AAC duration_ts is 1,888,000 at 1/48000. AAC decoding includes 256 expected final codec padding samples; normalized priming-compensated waveform correlation to the exact master is 0.999483, best offset 0 samples. The AAC smoke file is not included. Actual whole final video gate/owner listening is separate. No source reference footage or audio is included.
