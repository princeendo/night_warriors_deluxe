"""Build Training reset with stock round-transition cleanup."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / name)
    for name in ("EXP-0062", "EXP-0063", "EXP-0066")
]
from build_reset import RESET_RULES  # noqa: E402
from build_solo import build  # noqa: E402
from build_untimed import TIMER_RULES  # noqa: E402

SET_PHASE = RESET_RULES[-1]
CLEAN_RESET_RULES = (
    *RESET_RULES[:-1],
    (SET_PHASE[0], SET_PHASE[1], bytes.fromhex("E002A2642C01")),
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    return build(parser.parse_args().out, (*TIMER_RULES, *CLEAN_RESET_RULES))


if __name__ == "__main__":
    raise SystemExit(main())
