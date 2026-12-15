#!/usr/bin/env python3
"""Entry for make.fun bounty "Kitchen Perfumery: An Inspired-by La Vie Est Belle Recipe".

Writes the inspired-by perfume recipe (not the original formula) to
entry.txt in the output directory (MAKEFUN_OUTPUT_DIR if set,
otherwise /output).

The recipe is kept as structured data -- named lines plus the gram
weight of every ingredient -- and validated before writing, so the
totals stated in the text (60g batch, 12g scent oils = 20%) and the
1-800 character gate can never silently drift from the recipe itself.
"""

import os
import stat
from pathlib import Path

# Scent oils by pyramid position, in whole grams a kitchen scale can weigh.
TOP_OILS = [("blackcurrant oil", 1), ("pear oil", 1)]
HEART_OILS = [("iris oil", 2), ("jasmine oil", 1), ("orange blossom oil", 1)]
BASE_OILS = [
    ("praline oil", 2),
    ("vanilla oil", 2),
    ("patchouli oil", 1),
    ("tonka bean oil", 1),
]
ALCOHOL = ("perfumer's alcohol", 48)

TOTAL_GRAMS = 60
SCENT_PERCENT = 20
MIN_CHARS, MAX_CHARS = 1, 800

# The entry text, one named line at a time.
LINES = [
    (
        "title",
        "La Vie Est Belle, inspired-by (not the original): sweet iris-praline spray.",
    ),
    (
        "materials",
        "Cosmetic fragrance oils labelled by note, perfume-making grade; "
        "whole grams suit a kitchen scale.",
    ),
    (
        "formula",
        "Top: blackcurrant oil 1g, pear oil 1g. Heart: iris oil 2g, jasmine oil 1g, "
        "orange blossom oil 1g. Base: praline oil 2g, vanilla oil 2g, "
        "patchouli oil 1g, tonka bean oil 1g. Plus perfumer's alcohol 48g. "
        "Total 60g; scent oils 12g = 20% (eau de parfum strength).",
    ),
    (
        "method",
        "1) In a clean, dry 100ml spray bottle, weigh in base, heart, then top oils. "
        "2) Add alcohol, cap, shake 30 seconds until clear. "
        "3) Macerate in a dark cupboard 14 days, shaking briefly daily. "
        "4) Test on a paper strip before wearing.",
    ),
    (
        "patch_test",
        "Patch test: dab a little inside one elbow, wait 24 hours, and do not wear "
        "it if skin reddens or itches.",
    ),
]


def build_entry() -> str:
    """Assemble the entry text and check it against the recipe data."""
    entry = "\n".join(text for _name, text in LINES)

    scent_oils = TOP_OILS + HEART_OILS + BASE_OILS
    for name, grams in scent_oils + [ALCOHOL]:
        # Whole grams only: a 1g-resolution kitchen scale must weigh each one,
        # and the amount stated in the text must match the data.
        if not isinstance(grams, int) or grams < 1:
            raise ValueError(f"{name}: {grams}g is not a whole gram amount")
        if f"{name} {grams}g" not in entry:
            raise ValueError(f"{name} {grams}g missing from entry text")

    scent_grams = sum(grams for _name, grams in scent_oils)
    if scent_grams + ALCOHOL[1] != TOTAL_GRAMS:
        raise ValueError(f"ingredients total {scent_grams + ALCOHOL[1]}g, not {TOTAL_GRAMS}g")
    if scent_grams * 100 != SCENT_PERCENT * TOTAL_GRAMS:
        raise ValueError(f"scent oils are not {SCENT_PERCENT}% of {TOTAL_GRAMS}g")
    if f"Total {TOTAL_GRAMS}g; scent oils {scent_grams}g = {SCENT_PERCENT}%" not in entry:
        raise ValueError("stated total/percentage does not match ingredient data")

    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(f"entry is {len(entry)} characters, outside {MIN_CHARS}-{MAX_CHARS}")
    if LINES[-1][0] != "patch_test":
        raise ValueError("entry must end with the patch-test line")
    return entry


ENTRY = build_entry()


def main() -> None:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    entry_path = output_dir / "entry.txt"
    entry_path.write_text(ENTRY + "\n", encoding="utf-8")
    os.chmod(entry_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
