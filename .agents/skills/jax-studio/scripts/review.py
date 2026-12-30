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
        if card.get("logic"):
            logic = card["logic"]
            print("Relationship —", logic["relationship"])
            for key, value in logic.get("bullying", {}).items():
                print("  Bullying", key, "—", value)
            for person, row in logic["actors"].items():
                print(f"  {person} — {row['presence']} / {row['goal']}")
                print(f"    Beat {row['seen']} {row['cue']} -> beat {row['acts']} {row['response']}")
            for key in ("cause", "subscription", "without_ending"):
                print(key.replace("_", " ").capitalize(), "—", logic[key])
            print("Read the beats without these notes. Flag unseen clues or a forced change of mind.")
            for index, beat in enumerate(card["beats"], 1):
                print(f"  {index}. {beat}")
        else:
            print("Earlier pair. Review presence, relationships and motives manually before staging.")
        if all(card.get(k) for k in ("risk", "test", "fallback")):
            print("Risk —", card["risk"])
            print("Cheapest test —", card["test"])
            print("Fallback —", card["fallback"])
        else:
            print("Existing pair. Address risk, test and fallback in staging before building.")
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


def preview_budget(plan, focus):
    """Mirror the sample selection in studio/templates/preview.py without any render."""
    spec = plan["spec"]
    scenes = spec["scenes"]
    shots = focus or list(scenes)
    if len(set(shots)) != len(shots) or set(shots) - scenes.keys():
        raise ValueError("Select distinct shot names from this brief")
    def count(names):
        total = 0
        for name in names:
            a, b = scenes[name]["frames"]
            total += len({a, (a+b)//2, b-1} | {f for f in spec["contacts"] if a <= f < b})
        return total
    print(f"Preview scope — {len(shots)}/{len(scenes)} shots, "
          f"{count(shots)}/{count(scenes)} sampled pictures")
    if focus:
        print("Candidate shots in story order", json.dumps([n for n in scenes if n in shots]))
        print("First pass only. All declared critical shots still need current evidence.")
    else:
        print("All shots. For an unresolved risk, compare a smaller --focus list before building.")
    for shot in plan["story"]["shots"]:
        if shot["name"] not in shots:
            continue
        if re.search(r"\b(track\w*|push\w*|follow\w*|pull\w*|dolly|pan|orbit|sweep\w*|crane)\b",
                     shot["camera"], re.I):
            print("Check full camera path —", shot["name"], shot["camera"])
    if plan["clock"]["END"] > 1168:
        print("Verify bed duration and any intended silent tail against the available source.")


def brief(data, pipeline, series, active, focus):
    plan = pipeline.compile_plan(data)
    clock = plan["clock"]
    pov = data.get("format")=="school_pov"
    if not pov and clock["REVEAL"] - clock["CLICK"] != series["click"]["frames"]:
        raise ValueError("Use the current click length for new work")
    if active and active["episode"] == data["episode"] and active["events"]:
        choice = active["events"][0]["choice"]
        if data["premise"] != active.get("pov_treatment", active["proposal"]["ideas"][choice - 1]["premise"]):
            raise ValueError("Premise differs from the recorded choice")
    else:
        print("Standalone draft only. No matching active selection.")
    print(f"\n{data['episode']} · {clock['END']} frames · {clock['END']/30:.2f}s")
    if not pov: print("Load / click / reveal", clock["LOAD"], clock["CLICK"], clock["REVEAL"])
    preview_budget(plan, focus)
    print("Inspect adjacent pictures at each cut and the listed contact windows (inclusive).")
    for shot, start, stop in zip(data["shots"], clock["CUTS"], clock["CUTS"][1:]):
        if focus and shot["name"] not in focus:
            continue
        print(f"{start:4}–{stop-1:4}  {shot['name']}  [{shot['beat']}]  {shot['action']}")
        windows = []
        for offset in shot.get("contacts", []):
            frame = start + offset
            windows.append(f"{max(0, frame-1)}..{min(clock['END']-1, frame+1)}")
        if windows:
            print("           Contact review", ", ".join(windows))
    from prevention import review, interaction
    print("Required interaction shots", sorted(interaction(data)))
    for code, (shot, test) in review(data).items():
        print(code, shot, "—", test)
    if pov:
        print("Review the setup, motivation, response, physical payoff and clean audio without a channel prompt.")
        return
    print("Check the fall, support, deliberate sabotage, mockery and loss. Who changes their action in response?")
    print("Review usable sets, messages inside devices, EP02 stats, voluntary taps and a physical payoff.")
    print("Check actual Actions frames, contact timing, sound and counter progression in the film.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Trusted jaxstory root")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--ideas", type=Path, help="Check an English proposal pair")
    group.add_argument("--brief", type=Path, help="Inspect a new episode brief and map contact frames")
    parser.add_argument("--focus", nargs="+", help="Compare proposed first preview shot names with all shots")
    args = parser.parse_args()
    if args.focus and not args.brief:
        parser.error("--focus requires --brief")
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
        print("New briefs need prevention entries. Search python studio/issues.py find TERM before staging.")
        if args.brief:
            brief(read(args.brief), pipeline, read(studio / "series.json"), active, args.focus)
        elif args.ideas:
            draft = read(args.ideas)
            pipeline.ideas(draft)
            if not active or active["proposal"] != draft:
                logic_checker = getattr(pipeline, "check_logic", None)
                if logic_checker:
                    logic_checker(draft)
                else:
                    print("Older pipeline. Apply references/logic.md manually.")
                checker = getattr(pipeline, "check_risks", None)
                if checker:
                    checker(draft)
                else:
                    print("Older pipeline. Check risk, test and fallback manually for both ideas.")
            ideas(draft)
        elif active and not active["events"]:
            ideas(active["proposal"])
        print("\nAdvisory only. No decision, review, build or archive recorded.")
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
        parser.error(f"Check the project or input file ({error})")


if __name__ == "__main__":
    main()
