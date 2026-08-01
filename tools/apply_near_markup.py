"""
Use the user's hand-scribbled near-range markup (a rough fill/trace over the
near-range mountain shape, drawn in magenta on top of the original PNG) as
ground truth for the far/near split, replacing the earlier best-effort
color-line-fit split.

For each of the 36 grid columns, find the topmost marked pixel (min y) -
that's the column's near-range crest. Cells above it (smaller pixel y) are
reclassified 'far'; cells at/below it (among current far/near cells) are
reclassified 'near'. Columns with no markup (the cactus trunk, cols 10-12,
where the scribble is naturally interrupted) get an interpolated crest from
neighboring columns.
"""
import json
from pathlib import Path
from PIL import Image
import numpy as np

ROOT = Path(__file__).parent.parent
OUT_PATH = Path(__file__).parent / "out"

ORIG_PNG = ROOT / "example" / "kumiko-colored-v2-noborder.png"
MARKUP_PNG = ROOT / "example" / "near-range-markup.png"

SVG_VIEWBOX_W = 3720.0
SVG_VIEWBOX_H = 2082.99
COL_PITCH = 100.0
CONTENT_ORIGIN = 60.0
NUM_COLS = 36

def main():
    orig = np.array(Image.open(ORIG_PNG).convert("RGB")).astype(int)
    mark = np.array(Image.open(MARKUP_PNG).convert("RGB")).astype(int)
    H, W = orig.shape[0], orig.shape[1]
    scale_x = W / SVG_VIEWBOX_W
    scale_y = H / SVG_VIEWBOX_H

    diff = np.abs(orig - mark).sum(axis=2)
    mask = diff > 60
    ys, xs = np.where(mask)

    from collections import defaultdict
    col_min_y = {}
    col_pixels = defaultdict(list)
    for x, y in zip(xs, ys):
        svg_x = x / scale_x
        col = int(round((svg_x - CONTENT_ORIGIN) / COL_PITCH))
        if 0 <= col < NUM_COLS:
            col_pixels[col].append(y)
    for col, v in col_pixels.items():
        col_min_y[col] = min(v)

    # interpolate missing columns
    known_cols = sorted(col_min_y.keys())
    crest_y_px = {}
    for c in range(NUM_COLS):
        if c in col_min_y:
            crest_y_px[c] = col_min_y[c]
        else:
            lo = max([k for k in known_cols if k < c], default=None)
            hi = min([k for k in known_cols if k > c], default=None)
            if lo is None:
                crest_y_px[c] = col_min_y[hi]
            elif hi is None:
                crest_y_px[c] = col_min_y[lo]
            else:
                t = (c - lo) / (hi - lo)
                crest_y_px[c] = col_min_y[lo] + t * (col_min_y[hi] - col_min_y[lo])

    print("crest_y per column (px):")
    for c in range(NUM_COLS):
        print(" ", c, round(crest_y_px[c]))

    grid = json.loads((OUT_PATH / "grid_classified4.json").read_text(encoding="utf-8"))
    changed = 0
    counts_before = {}
    counts_after = {}
    for cell in grid["cells"]:
        if cell["region"] not in ("far", "near"):
            continue
        counts_before[cell["region"]] = counts_before.get(cell["region"], 0) + 1
        cell_px_y = cell["cy"] * scale_y
        crest = crest_y_px[cell["col"]]
        new_region = "near" if cell_px_y >= crest else "far"
        if new_region != cell["region"]:
            changed += 1
        cell["region"] = new_region
        counts_after[new_region] = counts_after.get(new_region, 0) + 1

    print("counts before:", counts_before)
    print("counts after:", counts_after)
    print("cells changed:", changed)

    (OUT_PATH / "grid_classified4.json").write_text(json.dumps(grid), encoding="utf-8")
    print("updated grid_classified4.json")

if __name__ == "__main__":
    main()
