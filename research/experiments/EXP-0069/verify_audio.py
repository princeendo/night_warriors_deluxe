"""Check the diagnostic frequencies and stereo routing in paired recordings."""

from __future__ import annotations

import argparse
import cmath
import math
import struct
import wave
from pathlib import Path


def levels(path: Path, second: int) -> tuple[int, ...]:
    """Return the 500 and 750 Hz projections for the left and right channels."""
    with wave.open(str(path)) as recording:
        if recording.getsampwidth() != 2 or recording.getnchannels() != 2:
            raise ValueError(f"expected signed 16-bit stereo WAV: {path}")
        rate = recording.getframerate()
        recording.setpos(second * rate)
        window = rate // 10
        data = list(struct.iter_unpack("<hh", recording.readframes(window)))
        if len(data) != window:
            raise ValueError(f"short recording at {second} seconds: {path}")
    return tuple(
        round(
            abs(
                sum(
                    frame[channel] * cmath.exp(math.tau * 1j * hz * index / rate)
                    for index, frame in enumerate(data)
                )
            )
            / window
        )
        for channel in (0, 1)
        for hz in (500, 750)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock", type=Path)
    parser.add_argument("probe", type=Path)
    args = parser.parse_args()
    for second in (6, 15, 30, 43):
        stock = levels(args.stock, second)
        probe = levels(args.probe, second)
        print(f"{second}s stock={stock} probe={probe}")
        if second in (6, 43) and probe != stock:
            raise ValueError(f"recordings differ at the {second}s control window")
        if second in (15, 30):
            left_500, left_750, right_500, right_750 = probe
            if left_750 <= 4 * max(left_500, stock[1]):
                raise ValueError(f"left channel lacks the 750 Hz marker at {second}s")
            if right_500 <= max(4 * right_750, 3 * stock[2]):
                raise ValueError(f"right channel lacks the 500 Hz marker at {second}s")


if __name__ == "__main__":
    main()
