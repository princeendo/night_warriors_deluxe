"""Pack a local Pyron sound-test recording in the Saturn Hunter cue's two extents."""

from __future__ import annotations

import argparse
import struct
import wave
from pathlib import Path

BLOCK = 2048
INTRO_FRAMES = 245_760
LOOP_FRAMES = 1_720_320
SATURN_PITCH_RATE = 44_100 * (1 + 462 / 1024) / 2


def pack_region(
    source: bytes, first: int, last: int, length: int, output: Path
) -> None:
    step = (last - first) / length
    with output.open("xb") as stream:
        for block in range(0, length, BLOCK):
            left, right = [], []
            for index in range(block, block + BLOCK):
                position = first + index * step
                before = int(position)
                fraction = position - before
                l0, r0, l1, r1 = struct.unpack_from("<hhhh", source, before * 4)
                left.append(round(l0 + (l1 - l0) * fraction))
                right.append(round(r0 + (r1 - r0) * fraction))
            stream.write(struct.pack(f">{BLOCK}h", *right))
            stream.write(struct.pack(f">{BLOCK}h", *left))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--loop-start", type=int, required=True, help="WAV frame index")
    parser.add_argument("--loop-end", type=int, required=True, help="WAV frame index")
    args = parser.parse_args()
    with wave.open(str(args.recording)) as recording:
        if recording.getnchannels() != 2 or recording.getsampwidth() != 2:
            parser.error("expected a 16-bit stereo PCM WAV")
        if not 0 < args.loop_start < args.loop_end < recording.getnframes():
            parser.error("invalid loop frames for the input recording")
        frames = recording.readframes(args.loop_end + 1)
        rate = recording.getframerate()

    print(
        f"intro duration {args.loop_start / rate:.6f} s; "
        f"loop duration {(args.loop_end - args.loop_start) / rate:.6f} s; "
        f"packed Saturn loop {LOOP_FRAMES / SATURN_PITCH_RATE:.6f} s"
    )
    args.out.mkdir(parents=True, exist_ok=False)
    pack_region(frames, 0, args.loop_start, INTRO_FRAMES, args.out / "S130.BIN")
    pack_region(
        frames, args.loop_start, args.loop_end, LOOP_FRAMES, args.out / "S131.BIN"
    )


if __name__ == "__main__":
    main()
