"""Catalog and still provenance checks. No renderer or network required."""
import hashlib
import json
import struct
from pathlib import Path

import catalog
import registry


def verify():
    folder = catalog.LIB / "jax20"
    index = json.loads((folder / "proof/index.json").read_text())
    assert set(index) == {p.stem for p in (folder / "proof").glob("*.png")}
    for key, item in index.items():
        data = (folder / "proof" / (key + ".png")).read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", data[16:24]) == (360, 640)
        assert item["run"] > 0 and hashlib.sha256(data).hexdigest() == item["sha256"], key
    records = list(catalog.entries())
    items = {p.stem: r for p, r in records if p.stem.startswith("jax20_")}
    usage = registry.usage(records)
    studies = {}
    roles = set()
    outfits = set()
    layouts = set()
    locked = json.loads((catalog.LIB / 'cast_assets.json').read_text())
    for key, r in items.items():
        assert r["episode"] is None and not r["frames"], key
        # Explicit future shot uses are fine. Studies must never invent sample history.
        assert all(u["kind"] == "shot" for u in usage[r["id"]])
        if 'outfit' in r:
            character = items[r['character']]
            assert r['file'] == character['file'] == r['preview']
            assert r['appearance'] == character['appearance'] == 'approved'
            assert r['collection'] == character['collection'] == 'AI1'
            assert r['file'].endswith('/AI1/cast/'+r['outfit']+'.png')
            assert hashlib.sha256((catalog.ROOT / r['file']).read_bytes()).hexdigest() == locked[r['file']]
            assert r['character'] not in outfits
            outfits.add(r['character'])
            continue
        if "role" in r:
            assert r["role"] not in roles
            roles.add(r["role"])
            assert Path(r["preview"]).stem in index
            continue
        plan = catalog.ROOT / r["plan"]
        assert folder in plan.resolve().parents
        d = json.loads(plan.read_text())
        s = d["id"]
        assert s == r["study"] and d["stage"] == "study"
        if r['entry'] == 'backdrop':
            assert s not in layouts and r['collection'] == plan.parent.parent.name
            layouts.add(s)
        if r["entry"] != "compose":
            continue
        assert s not in studies
        studies[s] = d
        assert d["fps"] == 30 and 0 < d["frames"] <= 1200
        assert d["sources"] and d["contacts"][0]["frame"] == 0
        assert d["actions"][0]["start"] == 0 and d["actions"][-1]["end_exclusive"] == d["frames"]
        assert 0 <= d["preview_frame"] < d["frames"]
        assert d["preview_camera"] in d["cameras"]
        assert index[s]["frame"] == d["preview_frame"] and index[s]["camera"] == d["preview_camera"]
        assert Path(r["preview"]).stem == s
        if s + "-open" in index:
            opening = index[s + "-open"]
            assert opening["frame"] == 0 and opening["camera"] in d["cameras"]
    assert {"a", "b", "father_new", "lead_m", "lead_f"} <= roles
    assert {f"S{n:02}" for n in range(1, 16)} <= studies.keys()
    assert layouts == set(studies)
    assert outfits == {k for k, r in items.items() if 'role' in r}
    assert all(r.get('study') in studies for r in items.values() if 'role' not in r and 'outfit' not in r)
    for name in ('mimi','ziggy'):
        old = catalog.lookup(name)[1]
        assert old['appearance'] == 'legacy' and old['replacement'] in outfits
    print(f'AI1 approved looks {len(outfits)}. Independent layouts {len(layouts)}.')
    print(f"JAX20 checked {len(items)} entries, {len(studies)} studies and {len(index)} stills.")


if __name__ == "__main__":
    verify()
