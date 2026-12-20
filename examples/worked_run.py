#!/usr/bin/env python3
"""worked_run.py -- <0.1s concrete tour of Law-2 multiplicative collapse & AND-gate SAT contraction."""

if not __debug__:
    raise SystemExit("Refuse optimized Python: all checks must remain active.")

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "explore" / "verification"))
import verify_boolean_collapse_and_contraction as v


def main() -> None:
    print("=== P vs NP: Law-2 Affine Collapse & AND-Gate Witness Contraction Tour ===")
    print("1.", v.check_p1_incidence_split_and_gauge())
    print("2.", v.check_p2_law2_multiplicative_collapse())
    print("3.", v.check_p4_early_forget_and_u59_twins())
    print("WORKED RUN PASSED.")


if __name__ == "__main__":
    main()
