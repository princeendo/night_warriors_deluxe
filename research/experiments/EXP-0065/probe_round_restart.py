"""Test reentering native round setup from a live cart-free Training bout."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / name) for name in ("EXP-0057", "EXP-0062")
]
from build_solo import PADS  # noqa: E402
from check_solo import (  # noqa: E402
    P1_ID,
    P1_X,
    P2_ID,
    P2_X,
    WRITER,
    expect,
    setup_home,
    steps,
)
from drive import launch, start, stop  # noqa: E402
from probe import P2  # noqa: E402
from vsmove import hold  # noqa: E402

from tools.mednafen.agent import Agent  # noqa: E402

ROUND_PHASE = 0x06080868
KO = 0x06080981
TIMER_STEP = 0x06080976
CAMERA_X = 0x06083240
POSITION_WRITERS = (0x0602145C, 0x06021462)


def sample(agent: Agent, out: Path, name: str) -> None:
    fields = {
        "phase": (ROUND_PHASE, 6),
        "p1-x": (P1_X, 4),
        "p2-x": (P2_X, 4),
        "camera": (CAMERA_X, 8),
        "p2-life": (P2, 2),
        "ko": (KO, 2),
        "clock": (TIMER_STEP, 2),
    }
    reads = [
        f"read:{name}-{key}:{address:08X}:{length}"
        for key, (address, length) in fields.items()
    ]
    steps(agent, out, *reads, f"shot:{name}")


def trial(agent: Agent, state: Path, out: Path, restart: bool) -> None:
    out.mkdir()
    start(agent, state)
    steps(agent, out, "1")
    expect(agent, ROUND_PHASE, b"\0\5")
    initial_x = agent.bus_read(P1_X, 4)
    sample(agent, out, "before-move")
    hold(agent, PADS, WRITER, "8000x56,0000x2", [], [])
    if agent.bus_read(P1_X, 4) == initial_x:
        raise ValueError("P1 did not move before the reset")
    agent.bus_write(P2, b"\0\1")
    sample(agent, out, "before-reset")
    watch = [f"{address:08X}-{address:08X}" for address in POSITION_WRITERS]
    agent.clear_events()
    agent.breakpoints("pc", watch)
    try:
        if restart:
            agent.bus_write(ROUND_PHASE, b"\0\3")
        steps(agent, out, "2")
        sample(agent, out, "after-2")
        steps(agent, out, "330")
        sample(agent, out, "after-332")
        for address, value in ((P1_ID, b"\3"), (P2_ID, b"\x09")):
            expect(agent, address, value)
        expect(agent, ROUND_PHASE, b"\0\5")
        expect(agent, TIMER_STEP, b"\0\x63")
        expect(agent, KO, b"\0\0")
        expect(agent, P2, b"\0\x90" if restart else b"\0\1")
        if restart:
            camera = int.from_bytes(agent.bus_read(CAMERA_X, 2), "big")
            expect(agent, P1_X, (camera + 104).to_bytes(2, "big"))
            expect(agent, P2_X, (camera + 280).to_bytes(2, "big"))
        events = "\n".join(agent.events())
        for address in POSITION_WRITERS:
            if events.count(f" PC={address:08X} ") != int(restart):
                raise ValueError(f"unexpected invocation count at {address:08X}")
    finally:
        agent.breakpoints("pc")
        (out / "events.log").write_text("\n".join(agent.events()) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    process, agent = launch(args.cue, out, setup_home(out, solo=True), "none")
    try:
        trial(agent, args.state, out / "control", restart=False)
        trial(agent, args.state, out / "restart", restart=True)
    finally:
        stop(process)


if __name__ == "__main__":
    main()
