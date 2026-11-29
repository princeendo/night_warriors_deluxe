"""Compare Training and ordinary VS under forced controller-presence changes."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from build_pause_fix import PAUSE_RULE, TRAINING_RULES

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0066"))
from check_reset import (
    PADS,
    check_ordinary_vs,
    check_solo,
    expect,
    launch,
    reach_title,
    reset_trial,
    setup_home,
    start,
    steps,
    stop,
    verify_exit,
)

from tools.mednafen.agent import Agent

PAUSE_ROUTINE = 0x0601D474
PAUSE_TOGGLE = 0x0601D500
PAUSED = 0x0609025F
PRESENCE = PADS + 8


def sample_pause(agent: Agent, out: Path, name: str, paused: bool) -> None:
    expect(agent, PAUSED, bytes([paused]))
    steps(agent, out, f"read:{name}:{PAUSED:08X}:1", f"shot:{name}")


def missing_pad(agent: Agent, out: Path, name: str, mask: int, paused: bool) -> None:
    agent.clear_events()
    missing_branch = PAUSE_RULE[0]
    points = (PAUSE_ROUTINE, missing_branch, PAUSE_TOGGLE)
    agent.breakpoints("pc", [f"{pc:08X}-{pc:08X}" for pc in points])
    agent.onhit_write(PAUSE_ROUTINE, PRESENCE, bytes([mask]))
    try:
        steps(agent, out, "8")
        sample_pause(agent, out, name, paused)
        events = agent.events()
        (out / f"{name}.log").write_text("\n".join(events) + "\n")
        if not any(f" PC={missing_branch:08X} " in event for event in events):
            raise ValueError("forced presence mask did not reach the missing branch")
        if sum(f" PC={PAUSE_TOGGLE:08X} " in event for event in events) != int(paused):
            raise ValueError("unexpected automatic pause toggle count")
    finally:
        agent.command("bp pc", "onhit clear")


def check_pause(agent: Agent, out: Path, fixed_training: bool) -> None:
    address, stock, fixed = PAUSE_RULE
    expect(agent, address, fixed if fixed_training else stock)
    expect(agent, 0x06080888, b"\x03")  # both fighters use human input in VS
    expect(agent, 0x0608089A, b"\x02")  # US Enhanced keeps the stock auto-pause rule
    sample_pause(agent, out, "before", False)

    missing_pad(agent, out, "missing-p2", 1, paused=not fixed_training)
    steps(agent, out, "8", "press:0800", "8")
    sample_pause(agent, out, "after-start", fixed_training)
    if fixed_training:
        steps(agent, out, "press:0800", "8")
        sample_pause(agent, out, "after-second-start", False)

    missing_pad(agent, out, "missing-p2-again", 1, paused=not fixed_training)
    if not fixed_training:
        steps(agent, out, "8", "press:0800", "8")
        sample_pause(agent, out, "after-repeated-unpause", False)
    missing_pad(agent, out, "missing-p1", 2, paused=not fixed_training)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("out", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--original-state", type=Path, help="EXP-0067 Training checkpoint"
    )
    mode.add_argument("--ordinary-vs", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    home = setup_home(out, solo=not args.ordinary_vs)
    with (home / "mednafen.cfg").open("a") as config:
        config.write("\nss.dbg_cem full\n")
    process, agent = launch(args.cue, out, home, "none")
    try:
        start(agent, args.original_state)
        if args.original_state is None:
            reach_title(agent, out)
            select = check_ordinary_vs if args.ordinary_vs else check_solo
            select(agent, out)
        fixed_training = args.original_state is None and not args.ordinary_vs
        check_pause(agent, out, fixed_training)
        if fixed_training:
            print("Training pause cases passed, checking reset and exit", flush=True)
            steps(agent, out, "8")
            reset_trial(agent, out / "reset", True, TRAINING_RULES, b"\0\2")
            verify_exit(agent, out, TRAINING_RULES)
        print(f"Pause behavior passed (fixed Training={fixed_training})", flush=True)
    finally:
        stop(process)


if __name__ == "__main__":
    main()
