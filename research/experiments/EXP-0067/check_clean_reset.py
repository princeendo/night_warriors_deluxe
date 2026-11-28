"""Exercise the cold-boot reset build that includes native cleanup."""

from build_clean_reset import CLEAN_RESET_RULES
from check_reset import main

if __name__ == "__main__":
    main(CLEAN_RESET_RULES, b"\0\2")
