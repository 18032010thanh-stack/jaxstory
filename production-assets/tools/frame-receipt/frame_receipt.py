#!/usr/bin/env python3
"""Fail-closed, small immutable PNG receipt helper; not a native/visual QA gate."""
import argparse, hashlib, json, os, re, sys, tempfile
from pathlib import Path
from PIL import Image

VERSION = 1

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def read_lock(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, dict) or not data:
        raise ValueError("lock must be a nonempty JSON object")
    return sha_bytes(raw)

def inspect_image(p):
    data = p.read_bytes()
    with Image.open(p) as im:
        if im.format != "PNG" or im.n_frames != 1:
            raise ValueError("expected single PNG")
        im.load()
        rgb = im.convert("RGB")
        w, h = rgb.size
        return {"file":p.name, "bytes":len(data), "file_sha256":sha_bytes(data),
                "decoded_rgb_sha256":sha_bytes(rgb.tobytes()), "width":w, "height":h}

def read_frame_names(folder, pattern, first, last):
    names = {}
    for p in sorted(folder.iterdir()):
        if not p.is_file():
            continue
        m = pattern.fullmatch(p.name)
        if not m:
            continue
        n = int(m.group("frame"))
        if n < first or n > last:
            continue
        if n in names:
            raise ValueError(f"duplicate ordinal {n}")
        names[n] = p
    return names

def atomic_new(path, payload):
    # An existing revision receipt is immutable. Never overwrite it.
    if path.exists():
        raise FileExistsError("receipt exists; use a new revision name")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(payload, sort_keys=True, indent=2) + "\n").encode()
    fd, tmp = tempfile.mkstemp(prefix=".receipt-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data); out.flush(); os.fsync(out.fileno())
        os.link(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["record", "verify"])
    p.add_argument("--lock", type=Path, required=True, help="exact immutable full revision dependency manifest")
    p.add_argument("--folder", type=Path, required=True)
    p.add_argument("--receipt", type=Path, required=True)
    p.add_argument("--first", type=int, required=True)
    p.add_argument("--last", type=int, required=True)
    p.add_argument("--pattern", default=r"render_(?P<frame>\d+)\.png")
    p.add_argument("--kind", choices=["raw","composite"], required=True)
    p.add_argument("--allow-partial", action="store_true", help="record only independently existing output files")
    a = p.parse_args()
    if a.first > a.last:
        raise ValueError("invalid ordinal range")
    pat = re.compile(a.pattern)
    if "frame" not in pat.groupindex:
        raise ValueError("pattern must contain named frame group")
    key = {"schema":VERSION,"lock_sha256":read_lock(a.lock),"kind":a.kind,
           "first":a.first,"last":a.last,"pattern":a.pattern}
    names = read_frame_names(a.folder, pat, a.first, a.last)
    expected = set(range(a.first, a.last + 1))
    if a.action == "record":
        if not names:
            raise ValueError("no matching frames")
        missing = sorted(expected - names.keys())
        if missing and not a.allow_partial:
            raise ValueError(f"missing ordinals: {missing[:20]} ({len(missing)} total)")
        records = {}
        for n, path in names.items():
            records[str(n)] = inspect_image(path)
        dimensions = {(v["width"], v["height"]) for v in records.values()}
        if len(dimensions) != 1:
            raise ValueError("mixed dimensions")
        out = {**key,"frames":records,"recorded_count":len(records),"missing_at_record":missing,
               "scope":"file/decode integrity only, not source motion or physical/visual QA"}
        atomic_new(a.receipt, out)
        print(json.dumps({"status":"recorded","verified_count":len(records),"missing":len(missing),"lock_sha256":key["lock_sha256"]}))
    else:
        old = json.loads(a.receipt.read_text())
        for k, v in key.items():
            if old.get(k) != v:
                raise ValueError(f"receipt identity mismatch: {k}")
        records = old["frames"]
        if not records:
            raise ValueError("empty receipt")
        verified, bad, absent = [], [], []
        for s, entry in records.items():
            n = int(s)
            path = names.get(n)
            if not (a.first <= n <= a.last):
                raise ValueError("receipt ordinal outside scope")
            if path is None:
                absent.append(n); continue
            try:
                current = inspect_image(path)
                if current != entry:
                    bad.append(n)
                else:
                    verified.append(n)
            except (OSError, ValueError):
                bad.append(n)
        unrecorded = sorted(expected - set(map(int, records)))
        print(json.dumps({"status":"verified" if not bad and not absent else "failed",
                          "verified_count":len(verified),"missing_recorded":absent,"changed_or_corrupt":bad,
                          "unrecorded":unrecorded,"untrusted_extra":sorted(set(names)-set(map(int, records))),
                          "complete":len(verified)==len(expected)}))
        # Any recorded mismatch stops reuse; unrecorded files require a new receipt.
        if bad or absent:
            return 1
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError) as e:
        print(f"FAIL: {e}", file=sys.stderr); sys.exit(2)
