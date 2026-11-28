"""Compare the Training clock with ordinary VS and verify Training exit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from build_untimed import TIMER_RULES

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / name) for name in ("EXP-0061", "EXP-0062")
]
from build_solo import PADS, pad_hook  # noqa: E402
from build_training import COMBAT, TITLE_BASE, CombatPatch, overlay  # noqa: E402
from check_solo import (  # noqa: E402
    WRITER,
    check_ordinary_vs,
    check_solo,
    expect,
    reach_title,
    setup_home,
    steps,
)
from check_training import TITLE_TASK_SLOT  # noqa: E402
from drive import launch, start, stop  # noqa: E402
from vsmove import hold  # noqa: E402

from tools.mednafen.agent import Agent  # noqa: E402

CLOCK = 0x06080976
TIME_LIMIT = 0x06080A21


def verify_clock(agent: Agent, out: Path, training: bool) -> None:
    for address, stock, untimed in TIMER_RULES:
        expect(agent, address, untimed if training else stock)
    samples = []
    for name in ("clock-start", "clock-end"):
        expect(agent, TIME_LIMIT, b"\1")
        samples.append(agent.bus_read(CLOCK, 2))
        steps(
            agent,
            out,
            f"read:{name}:{CLOCK:08X}:2",
            f"read:time-limit:{TIME_LIMIT:08X}:1",
            f"shot:{name}",
        )
        if name == "clock-start":
            steps(agent, out, "420")
    first, second = samples
    if training:
        if first != b"\0\x63" or second != first:
            raise ValueError(f"Training clock should stay at 0063: {samples}")
    elif first[0] != 1 or second[0] != 1 or first[1] <= second[1]:
        raise ValueError(f"ordinary VS clock should count down: {samples}")


def verify_exit(
    agent: Agent, out: Path, extra_rules: tuple[CombatPatch, ...] = ()
) -> None:
    _, enable, disabled = pad_hook()
    rules = (*COMBAT, (enable, disabled, b"\x00\x09"), *TIMER_RULES, *extra_rules)
    _, labels = overlay(rules)
    slot = bytes.fromhex("000004D7") + (labels["title_task"] - TITLE_BASE).to_bytes(
        4, "big"
    )
    # Stock soft reset takes the opening path. Wait for the title task to run.
    hold(agent, PADS, WRITER, "0700x4,0F00x1,0000x2", [], [])
    for index in range(40):
        steps(agent, out, "120")
        if (
            agent.bus_read(TITLE_TASK_SLOT, len(slot)) == slot
            and agent.bus_read(labels["initialized"], 1) == b"\1"
        ):
            for address, stock, _ in rules:
                expect(agent, address, stock)
            expect(agent, TIME_LIMIT, b"\1")
            expect(agent, PADS + 8, b"\1")
            steps(agent, out, "shot:after-exit")
            return
        if index in (29, 31):
            steps(agent, out, "press:0800", "30")
    raise ValueError("the title task did not initialize after the stock reset chord")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--ordinary-vs", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    training = not args.ordinary_vs
    home = setup_home(out, solo=training)
    process, agent = launch(args.cue, out, home, "none")
    try:
        start(agent, None)
        reach_title(agent, out)
        if training:
            check_solo(agent, out)
        else:
            check_ordinary_vs(agent, out)
        verify_clock(agent, out, training)
        if training:
            verify_exit(agent, out)
    finally:
        stop(process)


if __name__ == "__main__":
    main()
