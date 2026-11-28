"""Cold-boot and verify the position reset with real controller input words."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from build_reset import RESET_RULES

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / name)
    for name in ("EXP-0057", "EXP-0062", "EXP-0063", "EXP-0065")
]
from build_solo import PADS  # noqa: E402
from build_training import CombatPatch  # noqa: E402
from check_solo import (  # noqa: E402
    P1_ID,
    P1_X,
    P2_ID,
    P2_X,
    WRITER,
    check_ordinary_vs,
    check_solo,
    expect,
    reach_title,
    setup_home,
    steps,
)
from check_untimed import CLOCK, verify_clock, verify_exit  # noqa: E402
from drive import launch, start, stop  # noqa: E402
from probe import trial as trial_hold  # noqa: E402
from probe_round_restart import CAMERA_X, KO, POSITION_WRITERS, ROUND_PHASE  # noqa: E402
from vsmove import hold  # noqa: E402

from tools.mednafen.agent import Agent  # noqa: E402

CHORD = "0080x4,0088x1,0000x2"
TIME_OVER = 0x0601A2FC
STAGE_ID = 0x06080928


def reset_trial(
    agent: Agent,
    out: Path,
    training: bool,
    rules: tuple[CombatPatch, ...],
    chord_phase: bytes,
) -> None:
    out.mkdir()
    expect(agent, ROUND_PHASE, b"\0\5")
    position = agent.bus_read(P1_X, 4)
    stage = agent.bus_read(STAGE_ID, 2)
    hold(agent, PADS, WRITER, "8000x30,0000x3", [], [])
    if agent.bus_read(P1_X, 4) == position:
        raise ValueError("expected player movement before the reset trial")
    for address, stock, patched in rules:
        expect(agent, address, patched if training else stock)
    steps(agent, out, "shot:before-chord")
    agent.clear_events()
    agent.breakpoints("pc", [f"{pc:08X}-{pc:08X}" for pc in POSITION_WRITERS])
    try:
        hold(agent, PADS, WRITER, "0008x4,0000x4,0080x4,0000x4", [], [])
        expect(agent, ROUND_PHASE, b"\0\5")
        single_buttons = "\n".join(agent.events())
        if any(f" PC={address:08X} " in single_buttons for address in POSITION_WRITERS):
            raise ValueError("a single shoulder button invoked the reset")
        hold(agent, PADS, WRITER, CHORD, [], [])
        expect(agent, ROUND_PHASE, chord_phase if training else b"\0\5")
        steps(agent, out, "shot:after-chord")
        steps(agent, out, "330", "shot:after-330")
        for _ in range(15):
            if agent.bus_read(ROUND_PHASE, 2) == b"\0\5":
                break
            steps(agent, out, "60")
        phase_read = f"read:active-phase:{ROUND_PHASE:08X}:2"
        steps(agent, out, phase_read, "shot:after-round-intro")
        expect(agent, ROUND_PHASE, b"\0\5")
        expect(agent, P1_ID, b"\3")
        expect(agent, P2_ID, b"\x09")
        expect(agent, STAGE_ID, stage)
        expect(agent, KO, b"\0\0")
        if training:
            camera = int.from_bytes(agent.bus_read(CAMERA_X, 2), "big")
            expect(agent, P1_X, (camera + 104).to_bytes(2, "big"))
            expect(agent, P2_X, (camera + 280).to_bytes(2, "big"))
        events = "\n".join(agent.events())
        for address in POSITION_WRITERS:
            if events.count(f" PC={address:08X} ") != int(training):
                raise ValueError(f"unexpected writer count at {address:08X}")
        print(f"{out.name} passed (Training={training})", flush=True)
    finally:
        agent.breakpoints("pc")
        (out / "events.log").write_text("\n".join(agent.events()) + "\n")


def verify_ordinary_timeout(agent: Agent, out: Path) -> None:
    agent.clear_events()
    events = (TIME_OVER, *POSITION_WRITERS)
    agent.breakpoints("pc", [f"{pc:08X}-{pc:08X}" for pc in events])
    agent.bus_write(CLOCK + 1, b"\x01")  # start the control at one timer tick
    try:
        steps(agent, out, "115", "shot:time-over", "540", "shot:next-round")
        expect(agent, ROUND_PHASE, b"\0\5")
        expect(agent, KO, b"\0\0")
        log = "\n".join(agent.events())
        for address in events:
            if log.count(f" PC={address:08X} ") != 1:
                raise ValueError(f"unexpected time-over control count at {address:08X}")
    finally:
        agent.breakpoints("pc")
        (out / "time-over.log").write_text("\n".join(agent.events()) + "\n")


def verify_victor_hold(agent: Agent, out: Path) -> None:
    trial_hold(agent, out, True, None, 1, "8000x115", "8010x3,0000x2", False)
    events = (out / "events.log").read_text()
    reads = (out / "reads.txt").read_text().splitlines()
    if events.count(" PC=0602B8E6 ") < 2 or any(
        not line.endswith("=0000") for line in reads if "-knockout " in line
    ):
        raise ValueError("expected Victor's repeated hold ticks with no KO")


def main(rules: tuple[CombatPatch, ...] = RESET_RULES, phase: bytes = b"\0\4") -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("out", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--ordinary-vs", action="store_true")
    mode.add_argument("--hold-state", type=Path, help="one-pad fight on this image")
    mode.add_argument("--reset-state", type=Path, help="one-pad fight on this image")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    training = not args.ordinary_vs
    process, agent = launch(args.cue, out, setup_home(out, solo=training), "none")
    try:
        if args.hold_state is not None:
            start(agent, args.hold_state)
            verify_victor_hold(agent, out)
            return
        start(agent, args.reset_state)
        if args.reset_state is not None:
            hold(agent, PADS, WRITER, "8000x24,0000x2", [], [])
        else:
            reach_title(agent, out)
            if training:
                check_solo(agent, out)
            else:
                check_ordinary_vs(agent, out)
        reset_trial(agent, out / "first-reset", training, rules, phase)
        if training:
            reset_trial(agent, out / "second-reset", training, rules, phase)
        verify_clock(agent, out, training)
        if training:
            verify_exit(agent, out, rules)
        else:
            verify_ordinary_timeout(agent, out)
    finally:
        stop(process)


if __name__ == "__main__":
    main()
