"""Evidence for the exact render inputs. No automated artistic approval."""
import argparse
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
DOMAINS = {"direction", "character", "motion", "environment"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file(name):
    p = (ROOT / name).resolve()
    require(p.is_relative_to(ROOT) and p.is_file(), f"Thiếu hoặc sai đường dẫn {name}")
    return p


def read(name):
    return json.loads(file(name).read_text(encoding="utf8"))


def note(value):
    return isinstance(value, str) and len(value.strip()) >= 12 and "TODO" not in value


def image(name):
    from PIL import Image
    with Image.open(file(name)) as im:
        im.load()
        require(im.width >= 96 and im.height >= 54, name)
        return im.convert("RGB")


def digest(paths):
    h = hashlib.sha256()
    for name in sorted(set(paths)):
        h.update(name.encode() + b'\0' + hashlib.sha256(file(name).read_bytes()).digest())
    return h.hexdigest()


def catalog():
    rows = read("VISUAL_REVIEW/KNOWN_FAILURES.json")
    rules = {}
    for row in rows:
        key = row["id"]
        require(key not in rules and row["domain"] in DOMAINS, key)
        for field in ("cause", "fix", "prevent"):
            require(note(row[field]), f"{key} {field}")
        image(row["example"])
        rules[key] = row
    require({r["domain"] for r in rows} == DOMAINS, "Thiếu nhóm lỗi")
    return rules


def inspect_plan(name):
    rules = catalog()
    path = f"VISUAL_REVIEW/plans/{name}.json"
    plan = read(path)
    domains = set(plan["domains"])
    require(domains and domains <= DOMAINS and plan["frames"] and plan["inputs"], name)
    relevant = {k for k,v in rules.items() if v["domain"] in domains}
    require(relevant <= set(plan["risks"]) <= set(rules), f"Rà lại {relevant - set(plan['risks'])}")
    require(all(note(s) for s in plan["risks"].values()), "Thiếu cách phòng lỗi")
    paths = [path, "VISUAL_REVIEW/KNOWN_FAILURES.json"]
    for pattern in plan["inputs"]:
        files = [p.relative_to(ROOT).as_posix() for p in ROOT.glob(pattern) if p.is_file()]
        require(files, f"Không thấy {pattern}")
        paths.extend(files)
    for key, ref in plan["frames"].items():
        image(ref)
        paths.append(ref)
    if plan.get("acting"):
        shots = {s["id"] for s in read(plan["acting"])["shots"]}
        require(plan["acting"] in paths and shots == {k.split('-')[0] for k in plan["frames"]},
                "Cần ít nhất một mốc cho từng cú máy")
    return plan, digest(paths)


def compare(name, folder):
    from PIL import Image
    plan, version = inspect_plan(name)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for key, ref in plan["frames"].items():
        right = image(str(folder / (key + ".png")))
        left = image(ref)
        pair = Image.new("RGB", (left.width + right.width, max(left.height, right.height)))
        pair.paste(left)
        pair.paste(right, (left.width, 0))
        pair.save(folder / (key + "-pair.png"))
    (folder / "inputs.sha256").write_text(version + "\n")


def evidence(name, folder):
    from PIL import ImageChops
    plan, version = inspect_plan(name)
    require(file(folder + "/inputs.sha256").read_text().strip() == version,
            "Đầu vào đã đổi, cần thử lại ảnh chốt")
    paths = []
    for key, ref in plan["frames"].items():
        paths.extend([folder + "/" + key + suffix for suffix in (".png", "-pair.png")])
        left, right, pair = map(image, (ref, *paths[-2:]))
        require(left.tobytes() != right.tobytes() and right.convert("L").getextrema()[0] !=
                right.convert("L").getextrema()[1], f"Ảnh thử rỗng hoặc trùng nguồn {key}")
        require(pair.size == (left.width+right.width, max(left.height,right.height)), key)
        for x, im in [(0, left), (left.width, right)]:
            crop = pair.crop((x, 0, x+im.width, im.height))
            require(not ImageChops.difference(crop, im).getbbox(), f"Sai bảng {key}")
    return plan, digest(paths + [folder + "/inputs.sha256"])


def check(name, stage):
    plan, version = inspect_plan(name)
    print(name, version)
    if stage == "preview":
        return
    history = read("VISUAL_REVIEW/REVIEW_HISTORY.json")
    rows = [r for r in history if r["plan"] == name]
    require(rows, "Chưa xem ảnh so sánh")
    row = rows[-1]
    require(row["decision"] == "pass" and row["seen"] is True and isinstance(row["reviewer"],str) and row["reviewer"].strip()
            and row["blockers"] == [], "Chưa duyệt kỹ thuật hoặc còn lỗi")
    require(set(row["notes"]) == set(plan["frames"]) and all(map(note,row["notes"].values())),
            "Thiếu nhận xét từng ảnh")
    require(set(row["checks"]) == set(plan["domains"]) and all(map(note,row["checks"].values())),
            "Thiếu nhận xét theo lĩnh vực")
    _, proof = evidence(name, row["folder"])
    require(proof == row["evidence"], "Ảnh đã đổi sau khi xem")
    if stage == "deliver":
        require(row["final_seen"] is True and note(row["playback"]) and
                row["video_sha256"] == hashlib.sha256(file(plan["video"]).read_bytes()).hexdigest(), "Chưa xem đúng bản phim")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("plan")
    p.add_argument("stage", choices=["preview","compare","proof","render","deliver"])
    p.add_argument("folder", nargs="?")
    a = p.parse_args()
    try:
        if a.stage == "compare":
            compare(a.plan, a.folder)
        elif a.stage == "proof":
            print(evidence(a.plan, a.folder)[1])
        else:
            check(a.plan, a.stage)
    except (OSError, KeyError, ValueError, TypeError, IndexError) as e:
        raise SystemExit(f"VISUAL STOP · {e}")
