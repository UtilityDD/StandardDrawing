"""Rebuild every transcribed sheet (Pages 38-73) and their data/page_NNN.json records.

Usage (from the project root):  python scripts/build_transcribed.py
Pages 1-37 are produced by gen_p001_005.py ... gen_p032_037.py (hand-drawn figures).
"""
from __future__ import annotations

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

MODULES = [
    "gen_p038_043",
    "gen_p044_046",
    "gen_p047_050",
    "gen_p051_054",
    "gen_p055_058",
    "gen_p059_061",
    "gen_p062_065",
    "gen_p066_073",
    "gen_p067_070",
]


def main() -> None:
    root = os.path.abspath(os.path.join(HERE, ".."))
    os.chdir(root)
    from sheet_builder import build_sheet  # noqa: E402

    built = 0
    for name in MODULES:
        mod = importlib.import_module(name)
        for cfg in mod.CONFIGS:
            if cfg is None:
                continue
            print("Built", cfg["page"], build_sheet(cfg))
            built += 1
    print(f"Done: {built} sheets rebuilt.")


if __name__ == "__main__":
    main()
