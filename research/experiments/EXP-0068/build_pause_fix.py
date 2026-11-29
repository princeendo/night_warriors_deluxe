"""Build Training with the stock controller-disconnect pause disabled in Training."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0067"))
from build_clean_reset import CLEAN_RESET_RULES, TIMER_RULES, build

# Report no missing controller to the pause handler, leaving Start handling live.
PAUSE_RULE = (0x0601D4BE, bytes.fromhex("E401"), bytes.fromhex("E400"))
TRAINING_RULES = (*CLEAN_RESET_RULES, PAUSE_RULE)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    return build(parser.parse_args().out, (*TIMER_RULES, *TRAINING_RULES))


if __name__ == "__main__":
    raise SystemExit(main())
