"""Read-only director's worksheet for a trusted JAX STUDIO checkout, Python 3.10+."""
import argparse
import json
from pathlib import Path
import re
import sys

# Point to lines to read, never grade a story from the presence of a word.
MEDIA = re.compile(r"\b(?:(?:record|film|post|replay|stream|upload)(?:s|ed|ing)?|shar(?:e|ed|es|ing))\b"
                   r"|\b(?:viral|footage|clip|clips|playback|livestream)\b", re.I)
SPECTATORS = re.compile(r"\b(?:viewers?|fans?|crowds?|audiences?|strangers?|visitors?)\b", re.I)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def comparisons(studio):
    cuts = [
        ("EP01", "episodes/ep01.json", "frame_count", "Whose small gesture reaches Jax first?"),
        ("EP02 V2", "episodes/ep02.json", "frame_count", "What does the viewer expect to happen next?"),
        ("EP03 V2.1", "episodes/ep03v2.json", "frame_count", "Who notices, from where, then chooses?"),
        ("EP04 V3.1", "history/ep04_v31/timing.json", "count", "Why do supporters and rivals react differently?"),
        ("EP05 V1", "history/ep05_v1/timing.json", "count", "What survives if the playback is removed?"),
    ]
    print("\nRead references/direction.md. Compare each idea against every row.")
    for cut, path, key, question in cuts:
        frames = read(studio / path)[key]
        print(f"{cut:11} {frames / 30:5.2f}s  {question}")
    print("EP03 uses the shared V2 clock. Inspect the V2.1 lower prompt separately.")
    selected = read(studio / "series.json")["owner_selection"]
    if selected.get("EP05", {}).get("version") != 1:
        print("Owner selection changed. Reconcile the historic EP05 comparison first.")
    for episode, data in selected.items():
        if (number := re.match(r"EP(\d+)", episode)) and int(number[1]) > 5:
            print("Also compare", episode, data["history"])


def ideas(pair):
    mentions = []
    for number, card in enumerate(pair["ideas"], 1):
        print(f"\n{number}. {card['title']} ({card['seconds']}s)")
        print("Opening —", card["hook"])
        print("Payoff —", card["ending"])
        print("Claimed difference —", card["difference"])
        lines = [card["hook"], *card["beats"], card["ending"]]
        mentions.append(any(MEDIA.search(line) for line in lines))
        for line in dict.fromkeys(lines):
            if MEDIA.search(line) or SPECTATORS.search(line):
                print("  Check motive —", line)
    if all(mentions):
        print("\nBoth ideas mention recording or distribution. Is it evidence, a way to find someone, "
              "or just a shortcut to growth? Remove it mentally from each idea.")
    print("Explain each decisive choice without prop names or the final count. "
          "Compare the two answers before recommending one.")


def brief(data, pipeline, series, active):
    plan = pipeline.compile_plan(data)
    clock = plan["clock"]
    if clock["REVEAL"] - clock["CLICK"] != series["click"]["frames"]:
        raise ValueError("Use the current click length for new work")
    if active and active["episode"] == data["episode"] and active["events"]:
        choice = active["events"][0]["choice"]
        if data["premise"] != active["proposal"]["ideas"][choice - 1]["premise"]:
            raise ValueError("Premise differs from the recorded choice")
    else:
        print("Standalone draft only. No matching active selection.")
    print(f"\n{data['episode']} · {clock['END']} frames · {clock['END']/30:.2f}s")
    print("Load / click / reveal", clock["LOAD"], clock["CLICK"], clock["REVEAL"])
    print("Inspect adjacent pictures at each cut and the listed contact windows (inclusive).")
    for shot, start, stop in zip(data["shots"], clock["CUTS"], clock["CUTS"][1:]):
        print(f"{start:4}–{stop-1:4}  {shot['name']}  [{shot['beat']}]  {shot['action']}")
        windows = []
        for offset in shot.get("contacts", []):
            frame = start + offset
            windows.append(f"{max(0, frame-1)}..{min(clock['END']-1, frame+1)}")
        if windows:
            print("           Contact review", ", ".join(windows))
    print("Check actual Actions frames, contact timing, sound and counter progression in the film.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Trusted jaxstory root")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--ideas", type=Path, help="Check an English proposal pair")
    group.add_argument("--brief", type=Path, help="Inspect a new episode brief and map contact frames")
    args = parser.parse_args()
    studio = args.repo.resolve() / "studio"
    if not (studio / "pipeline.py").is_file():
        parser.error("Run from jaxstory on studio/jax-series or supply --repo PATH")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(studio))
    import pipeline

    try:
        state = read(studio / "production.json")
        pipeline.status(state)
        runs = state["runs"]
        active = runs[-1] if runs and len(runs[-1]["events"]) < len(pipeline.STEPS) else None
        comparisons(studio)
        if args.brief:
            brief(read(args.brief), pipeline, read(studio / "series.json"), active)
        elif args.ideas:
            draft = read(args.ideas)
            pipeline.ideas(draft)
            ideas(draft)
        elif active and not active["events"]:
            ideas(active["proposal"])
        print("\nAdvisory only. No decision, review, build or archive recorded.")
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
        parser.error(f"Check the project or input file ({error})")


if __name__ == "__main__":
    main()
