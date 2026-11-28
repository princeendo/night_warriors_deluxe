"""Log the native writes that return both fighters to their round-start positions."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / name) for name in ("EXP-0061", "EXP-0062")
]
from build_solo import PADS  # noqa: E402
from check_solo import P1_X, P2_X, WRITER, expect, setup_home, steps  # noqa: E402
from check_training import CHAIN  # noqa: E402
from drive import launch, start, stop  # noqa: E402
from probe import P2  # noqa: E402
from vsmove import hold  # noqa: E402

from tools.mednafen.agent import Agent  # noqa: E402

KO = 0x06080981


def sample(agent: Agent, out: Path, label: str) -> None:
    steps(
        agent,
        out,
        f"read:{label}-p1:{P1_X:08X}:4",
        f"read:{label}-p2:{P2_X:08X}:4",
        f"read:{label}-knockout:{KO:08X}:2",
        f"shot:{label}",
    )


def trace(agent: Agent, out: Path) -> None:
    steps(agent, out, "1")
    sample(agent, out, "round-one")
    initial = [agent.bus_read(address, 4) for address in (P1_X, P2_X)]
    agent.bus_write(P2, b"\0\1")  # same controlled KO condition as EXP-0061
    hold(agent, PADS, WRITER, "8000x115", [], [])
    sample(agent, out, "approach")
    if agent.bus_read(P1_X, 4) == initial[0]:
        raise ValueError("the approach did not move P1")
    agent.clear_events()
    watch = [f"{address:08X}-{address + 3:08X}" for address in (P1_X, P2_X)]
    hold(agent, PADS, WRITER, CHAIN, [], watch)
    try:
        steps(agent, out, "20")
        sample(agent, out, "knockout")
        expect(agent, KO, b"\x01\xff")
        steps(agent, out, "180")
        sample(agent, out, "win-pose")
        steps(agent, out, "240")
        sample(agent, out, "round-two")
        expect(agent, KO, b"\0\0")
        expect(agent, P2, b"\0\x90")
        expect(agent, P1_X, bytes.fromhex("02280000"))
        expect(agent, P2_X, bytes.fromhex("02d80000"))
    finally:
        agent.breakpoints("write")
        (out / "position-writes.log").write_text("\n".join(agent.events()) + "\n")
        steps(agent, out, "dump:live-main:06010000:50000")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    process, agent = launch(args.cue, out, setup_home(out, solo=False), "none")
    try:
        start(agent, args.state)
        trace(agent, out)
    finally:
        stop(process)


if __name__ == "__main__":
    main()
