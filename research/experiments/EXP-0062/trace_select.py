"""Capture the native VS menu transitions from an EXP-0061 title checkpoint."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0042"))
from drive import PADS, WRITERS, launch, run_steps, start, stop, wait_running

from tools.mednafen.agent import Agent

PAD = PADS["us"]
WRITER = WRITERS["us"]


def sample(agent: Agent, out: Path, name: str) -> None:
    run_steps(
        agent,
        [
            f"shot:{name}",
            f"dump:{name}-state:06080800:300",
            f"dump:{name}-players:06076AB6:980",
        ],
        out,
        PAD,
        WRITER,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("title", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--join-first", action="store_true", help="exercise early P2 Start"
    )
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    process, agent = launch(args.cue, out, None, "none")
    try:
        start(agent, args.title)
        run_steps(agent, ["press:0800", "300"], out, PAD, WRITER)
        sample(agent, out, "select")
        agent.run()
        wait_running(agent)
        agent.savestate(out / "select.mc0")
        agent.pause()
        agent.wait_halted()
        actions = [("p2-join", "press2:0800")] if args.join_first else []
        actions += [
            ("p1-speed", "press:0400"),
            ("p1-cursor", "press:4000"),
            ("p1-picked", "press:0400"),
            ("p1-mode", "press:0400"),
            ("p2-cursor", "press2:4000"),
            ("p2-picked", "press2:0400"),
            ("p2-mode", "press2:0400"),
            ("handicap", "press:0400"),
            ("stage", "press:0400"),
        ]
        for name, action in actions:
            run_steps(agent, [action, "45"], out, PAD, WRITER)
            sample(agent, out, name)
    finally:
        stop(process)


if __name__ == "__main__":
    main()
