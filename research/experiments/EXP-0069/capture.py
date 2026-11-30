"""Replay the same pre-music checkpoint and capture the Saturn's audio stream."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path[:0] = [
    str(Path.cwd()),
    str(Path(__file__).resolve().parent.parent / "EXP-0042"),
]
from drive import launch, start, stop, wait_running  # noqa: E402

PCS = (
    0x0603AA04,  # stage music selection
    0x06039798,  # music cue ID in r4
    0x06039836,  # one-file cue
    0x060398E4,  # two-file cue
    0x060395BC,  # sound command parameters
    0x060395C2,
    0x060395C6,
    0x060395CA,
    0x060395CE,
    0x060395D2,
    0x060395D6,
    0x060395D8,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("frames", type=int, nargs="+")
    parser.add_argument("--prepare-frames", type=int)
    parser.add_argument(
        "--hunter", action="store_true", help="force Hunter at cue selection"
    )
    args = parser.parse_args()

    out = args.out.resolve()
    out.mkdir(parents=True)
    process, agent = launch(args.cue, out, None, "none", wav=True)
    try:
        start(agent, args.state)
        if args.prepare_frames is not None:
            agent.frames(args.prepare_frames)
            agent.wait_halted(timeout=70)
            agent.run()
            wait_running(agent)
            agent.command(f"savestate {out / 'before.mc0'}", "pause")
            agent.wait_halted()
        agent.breakpoints("pc", [f"{pc:08X}-{pc:08X}" for pc in PCS])
        if args.hunter:
            agent.onhit_write(0x0603AA04, 0x06080A26, b"\x00")
        for elapsed in args.frames:
            agent.frames(elapsed)
            status = agent.wait_halted(timeout=max(45, elapsed // 40))
            frame = int(status["frame"])
            print(f"{out.name}: frame {frame}, {status['hits']} hits", flush=True)
            agent.screenshot(out / f"f{frame}.png")
            (out / f"f{frame}-scspram.bin").write_bytes(
                agent.read("scspram", 0, 0x80000)
            )
            (out / f"f{frame}-sound-state.bin").write_bytes(
                agent.bus_read(0x060765D4, 0x70)
            )
    finally:
        stop(process)


if __name__ == "__main__":
    main()
