# Transport

Each original WAV is independently gzip-compressed with deterministic mtime=0, then split into at most 3 MiB files. Concatenate each .gz.part00, .gz.part01 … in order and gunzip to recover the exact original WAV. TRANSPORT_MANIFEST.json contains source WAV and part SHA256; the complete roundtrip was verified byte-identical. For repository upload, publish these transport parts **instead of** duplicating the four raw WAV masters. Keep original Python source, manifest, cues, signal QA and credits.
