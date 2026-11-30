"""Generate a stereo diagnostic replacement for the S541.BIN music loop."""

from __future__ import annotations

import argparse
import math
import struct
from pathlib import Path

CHANNEL_SAMPLES = 2048
LOOP_BYTES = 5_505_024


def channel(cycles: int) -> bytes:
    """Generate whole cycles in one 4 KiB channel block."""
    samples = [
        round(4096 * math.sin(math.tau * cycles * i / CHANNEL_SAMPLES))
        for i in range(CHANNEL_SAMPLES)
    ]
    return struct.pack(f">{CHANNEL_SAMPLES}h", *samples)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    block = channel(32) + channel(48)
    count, remainder = divmod(LOOP_BYTES, len(block))
    if remainder:
        raise ValueError("the replacement does not fill whole stereo blocks")
    with args.output.open("xb") as stream:
        stream.write(block * count)


if __name__ == "__main__":
    main()
