"""
Flag placements that should use their region's accentInsertColor instead of
its regular insertColor - a manual design choice (which specific inserts
count as "accent" pieces), not something derivable from the extracted
geometry. Runs after extract_kumiko_library.py / apply_pattern_overrides.py,
before finalize_data.py, so it survives future pipeline re-runs.

{col, row} pairs, explicit per-cell - these don't share one pattern id, so
matching by coordinate (not pattern) is the only option.
"""
import json
from pathlib import Path

OUT_PATH = Path(__file__).parent / "out"

ACCENT_COORDS = {
    (28, 28), (28, 29), (28, 30),
    (27, 28), (27, 29), (27, 30),
    (25, 29), (25, 30), (25, 31),
    (24, 29), (24, 30), (24, 31),
}


def main():
    data = json.loads((OUT_PATH / "kumiko_placements.json").read_text(encoding="utf-8"))
    placements = data["placements"]

    flagged = 0
    for p in placements:
        if (p["col"], p["row"]) in ACCENT_COORDS:
            p["accent"] = True
            flagged += 1
        else:
            p.pop("accent", None)

    print("accent-flagged placements:", flagged)
    (OUT_PATH / "kumiko_placements.json").write_text(json.dumps(data), encoding="utf-8")


if __name__ == "__main__":
    main()
