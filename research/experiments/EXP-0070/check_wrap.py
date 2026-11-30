"""Force the experimental music cue in an untimed Training fight and check wrap."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from statistics import median_low

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [
    str(EXPERIMENTS / experiment) for experiment in ("EXP-0066", "EXP-0069", "EXP-0042")
]
from capture import PCS  # noqa: E402
from check_reset import (  # noqa: E402
    CHORD,
    PADS,
    ROUND_PHASE,
    STAGE_ID,
    WRITER,
    expect,
    hold,
    setup_home,
)
from drive import launch, start, stop  # noqa: E402

BGM_SELECTION = 0x0603AA04
BGM_SETTING = 0x06080A26
HUNTER_TABLE = 0x0605D552
STREAM_START = 0x78000
CHANNEL_BYTES = 4096


def locate(buffer: bytes, loop: bytes) -> list[int]:
    """Find the disc positions of complete, matching 4 KiB PCM blocks."""
    offsets = []
    for index in range(0, len(buffer), CHANNEL_BYTES):
        block = buffer[index : index + CHANNEL_BYTES]
        position = loop.find(block)
        if position >= 0 and position % CHANNEL_BYTES == 0:
            offsets.append(position)
    if len(offsets) < 4:
        raise ValueError("fewer than four buffered blocks matched the experiment loop")
    return sorted(offsets)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("loop", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    loop = args.loop.read_bytes()
    out = args.out.resolve()
    out.mkdir(parents=True)

    process, agent = launch(args.cue, out, setup_home(out, solo=True), "none", wav=True)
    try:
        start(agent, args.state)
        expect(agent, ROUND_PHASE, b"\x00\x05")
        stage = agent.bus_read(STAGE_ID, 2)
        stage_index = int.from_bytes(stage, "big")
        if not 0 <= stage_index < 14:
            raise ValueError(f"unexpected stage index {stage_index}")
        agent.bus_write(HUNTER_TABLE + 2 * stage_index, b"\x00\x13")
        hold(agent, PADS, WRITER, CHORD, [], [])
        agent.breakpoints("pc", [f"{pc:08X}" for pc in PCS])
        agent.onhit_write(BGM_SELECTION, BGM_SETTING, b"\x00")

        medians = []
        for label, frames in (
            ("mid", 2100),
            ("before-wrap", 1400),
            ("after-wrap", 1100),
        ):
            agent.frames(frames)
            status = agent.wait_halted(timeout=45)
            expect(agent, ROUND_PHASE, b"\x00\x05")
            expect(agent, STAGE_ID, stage)
            ram = agent.read("scspram", STREAM_START, 8 * CHANNEL_BYTES)
            offsets = locate(ram, loop)
            medians.append(median_low(offsets))
            print(f"{label} frame={status['frame']} offsets={offsets}", flush=True)
            agent.screenshot(out / f"{label}.png")
            (out / f"{label}-stream.bin").write_bytes(ram)
        if not medians[0] < medians[1] > medians[2]:
            raise ValueError(f"missing stream wrap: {medians}")
    finally:
        stop(process)


if __name__ == "__main__":
    main()
