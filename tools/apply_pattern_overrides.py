"""
Apply user-requested kumiko pattern swaps on top of the extracted library.

extract_kumiko_library.py derives every placement from the original
artwork's actual piece geometry, so it has no notion of "make this cell use
the same pattern as that cell" - that's a purely manual design choice. This
runs right after extract_kumiko_library.py (before finalize_data.py, which
just copies the placements file through) so the override survives future
re-runs of the pipeline (e.g. after another far/near boundary edit).

A target cell reuses the reference cell's patternId, but keeps its OWN
orientation (its actual physical L/R shape) - reusing the reference's
orientation too would be wrong whenever the two cells are mirror-image
triangle types, per render/geometry.ts::orderVertices.
"""
import json
from pathlib import Path

OUT_PATH = Path(__file__).parent / "out"

# {reference (col,row): [target (col,row), ...]}
PATTERN_OVERRIDES = {
    (17, 22): [
        (18, 21), (19, 21), (19, 20), (20, 20),
        (20, 19), (21, 19), (21, 18), (22, 18),
    ],
    (23, 17): [
        (22, 17),
    ],
}


def main():
    grid = json.loads((OUT_PATH / "grid_classified4.json").read_text(encoding="utf-8"))
    cell_lookup = {(c["col"], c["row"]): c for c in grid["cells"]}

    data = json.loads((OUT_PATH / "kumiko_placements.json").read_text(encoding="utf-8"))
    placements = data["placements"]
    by_coord = {(p["col"], p["row"]): p for p in placements}

    changed = 0
    added = 0
    for ref_coord, targets in PATTERN_OVERRIDES.items():
        ref = by_coord[ref_coord]
        for t_coord in targets:
            cell = cell_lookup[t_coord]
            existing = by_coord.get(t_coord)
            new_entry = {
                "col": t_coord[0],
                "row": t_coord[1],
                "region": cell["region"],
                "patternId": ref["patternId"],
                "orientation": cell["orient"],
                "fillColors": ref["fillColors"],
            }
            if existing:
                placements[placements.index(existing)] = new_entry
                changed += 1
            else:
                placements.append(new_entry)
                by_coord[t_coord] = new_entry
                added += 1

    print("pattern overrides applied - updated:", changed, "added:", added)
    (OUT_PATH / "kumiko_placements.json").write_text(json.dumps(data), encoding="utf-8")


if __name__ == "__main__":
    main()
