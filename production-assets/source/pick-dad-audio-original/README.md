# Pick Dad original audio draft
All audio in this package is newly authored procedural synthesis. No reference recording, external protected track/samples, source voice, or real recorded laugh is used. The audio generator plugin was unavailable; the deterministic Python synthesis is the original fallback. There are 58 actual action cues, independently authored 146 BPM phonk-style music, intentional cue ducking, no ambient filler. Visible captions tell the story; narration/laughter are absent because no authorized audio existed.

**Status:** actual PCM/technical signal proof; not perceptual listening or owner approval. The acoustic character of synthesized effects is not a claim that they are real recorded sounds.

- `PD_original_phonk_score_stem.wav`: original score.
- `PD_original_action_Foley_stem.wav`: original synthesized effects.
- `PD_original_picture_sync_mix.wav`: unmastered composite.
- `PD_original_picture_sync_master.wav`: immutable approved-for-technical-mux draft master, 48 kHz, stereo, 37.8 s. Measured integrated loudness -17.01 LUFS, true peak -1.69 dBTP, no PCM clipping.
- `PICK_DAD_AUDIO_CUE_MAP.json` is the original picture-action sync plan, without raw reference footage/audio or caption transcription. Native source f maps to f/60 seconds and 800*f samples at 48 kHz.
- `audio_original_manifest.json` lists actual applied cues and signal stats. `audio_master_signal_QA.json` records 58 verified actual cue onsets.
- No third-party recording attribution; original score/Foley authored for this project. No NCS or Roblox audio assets used.

## Reproduce
Run `python create_pick_dad_score_foley.py` from this directory, with NumPy and SciPy installed. Use `PICK_DAD_AUDIO_OUT=/path/to/output` to preserve frozen WAVs. `PICK_DAD_AUDIO_CUES` may point to the sanitized supplied cue JSON. Then run `./master_original_mix.sh <reproduced_mix.wav> <output_master.wav>`. The exact fixed measurement parameters make this deterministic for the verified FFmpeg version. A separate clean reproduction was compared byte-for-byte, see REPRODUCIBILITY.json.
