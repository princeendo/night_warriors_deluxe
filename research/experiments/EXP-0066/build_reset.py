"""Add hold R, tap L to restart the current round during Training."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / name) for name in ("EXP-0062", "EXP-0063")
]
from build_solo import build  # noqa: E402
from build_untimed import TIMER_RULES  # noqa: E402

RESET_RULES = (
    (0x0601FB20, bytes.fromhex("8918"), bytes.fromhex("0009")),  # check held R
    (0x0601FB32, bytes.fromhex("C810"), bytes.fromhex("C808")),  # check pressed L
    (
        0x0601FB36,
        bytes.fromhex("D31A901223D0"),
        # mov #3,r0; bra 06020004 (round task epilogue); mov.w r0,@r12
        bytes.fromhex("E003A2642C01"),
    ),
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    return build(parser.parse_args().out, (*TIMER_RULES, *RESET_RULES))


if __name__ == "__main__":
    raise SystemExit(main())
