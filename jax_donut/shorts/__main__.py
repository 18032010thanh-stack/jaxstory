"""Run in jax_donut. Render pictures only. Sound and delivery remain separate."""
import argparse
import json
from pathlib import Path
from .plan import validate, sample_frames

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["check", "proof", "render"])
    parser.add_argument("plan", type=Path)
    parser.add_argument("--width", type=int, default=540)
    parser.add_argument("--out", type=Path, default=Path("views"))
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf8"))
    names = validate(plan)
    print(f"{len(plan['shots'])} shots | {plan['frames']} frames | R6 HD | {', '.join(names)}")
    if args.mode == "check":
        return
    from .director import Director
    d = Director(plan, args.width)
    frames = sample_frames(plan) if args.mode == "proof" else range(plan["frames"])
    args.out.mkdir(exist_ok=False, parents=True)
    for f in frames:
        d.frame(f).save(args.out/f"{f:06}.png")
    (args.out/"summary.txt").write_text(f"{args.mode} | {len(frames)} frames | {names}\n")

if __name__ == "__main__":
    main()
