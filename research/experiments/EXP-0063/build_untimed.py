"""Build native Training with the fight timer disabled for Training only."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0062"))
from build_solo import build

TIMER_RULES = (
    (0x0601A1F8, b"\x60\x30", b"\xe0\x00"),  # round initialization
    (0x0601A27A, b"\x60\x20", b"\xe0\x00"),  # clock update
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    return build(parser.parse_args().out, TIMER_RULES)


if __name__ == "__main__":
    raise SystemExit(main())
