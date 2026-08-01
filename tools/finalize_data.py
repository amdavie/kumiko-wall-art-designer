"""
Final step: produce clean, app-ready data files.
- grid.json: cells with coordinates relative to the grid content's own
  origin (0,0) - independent of frame border width, which the app applies
  as a margin at render time.
- kumiko-patterns.json / kumiko-placements.json: copied through.
- meta.json: content dimensions, pitch, default palette from palette.md.
"""
import json
from pathlib import Path
import shutil

OUT_PATH = Path(__file__).parent / "out"
CONTENT_ORIGIN_X = 60.0
CONTENT_ORIGIN_Y = 60.0
CONTENT_WIDTH = 3600.0
CONTENT_HEIGHT = 1962.99

def main():
    grid = json.loads((OUT_PATH / "grid_classified4.json").read_text(encoding="utf-8"))

    # Gradient t is computed PER REGION: 0 at the top of that region's own
    # occupied cells, 1 at the bottom of that region's own occupied cells -
    # so a region's full gradientStart..gradientEnd range is always visible
    # regardless of how much vertical space that region happens to occupy.
    #
    # far/near are an exception: each is a row of separate mountain peaks at
    # different absolute heights, not one contiguous band. Normalizing against
    # the region's overall bounding box squeezes every individual peak into a
    # narrow slice of the gradient (peaks barely vary, and end up looking
    # similar to each other). Each peak needs its OWN local top-to-bottom
    # sweep, so those two regions are normalized PER COLUMN instead.
    PER_COLUMN_REGIONS = {"far", "near"}

    region_y_bounds = {}
    region_col_y_bounds = {}
    for c in grid["cells"]:
        r = c["region"]
        lo, hi = region_y_bounds.get(r, (float("inf"), float("-inf")))
        region_y_bounds[r] = (min(lo, c["cy"]), max(hi, c["cy"]))
        key = (r, c["col"])
        clo, chi = region_col_y_bounds.get(key, (float("inf"), float("-inf")))
        region_col_y_bounds[key] = (min(clo, c["cy"]), max(chi, c["cy"]))

    cells_out = []
    for c in grid["cells"]:
        verts = [[round(x - CONTENT_ORIGIN_X, 2), round(y - CONTENT_ORIGIN_Y, 2)] for x, y in c["vertices"]]
        if c["region"] in PER_COLUMN_REGIONS:
            lo, hi = region_col_y_bounds[(c["region"], c["col"])]
        else:
            lo, hi = region_y_bounds[c["region"]]
        grad_t = 0.0 if hi == lo else (c["cy"] - lo) / (hi - lo)
        grad_t = max(0.0, min(1.0, grad_t))
        cells_out.append({
            "col": c["col"],
            "row": c["row"],
            "orient": c["orient"],
            "region": c["region"],
            "vertices": verts,
            "gradT": round(grad_t, 4),
        })

    grid_out = {
        "meta": {
            "contentWidth": CONTENT_WIDTH,
            "contentHeight": CONTENT_HEIGHT,
            "colPitch": grid["meta"]["colPitch"],
            "numCols": grid["meta"]["numCols"],
            "numRowsPerCol": 37,
        },
        "cells": cells_out,
    }
    (OUT_PATH / "grid.json").write_text(json.dumps(grid_out), encoding="utf-8")
    print("wrote grid.json, cells:", len(cells_out))

    shutil.copy(OUT_PATH / "kumiko_patterns.json", OUT_PATH / "kumiko-patterns.json")
    shutil.copy(OUT_PATH / "kumiko_placements.json", OUT_PATH / "kumiko-placements.json")

    default_palette = {
        "frame": {"color": "#EFE3C4", "widthIn": 1.0},
        "lattice": {"color": "#EFE3C4", "widthIn": 0.15},
        "regions": {
            # Sky's 6 stops were sampled (median color, sun-glow cells excluded)
            # from the real extracted sky cells at t = 0, 0.2, ..., 1.0 - see
            # the analysis in the project chat history / README.
            "sky": {"gradientStops": [
                {"t": 0.0, "color": "#9070A4"},
                {"t": 0.2, "color": "#A57EA5"},
                {"t": 0.4, "color": "#C77880"},
                {"t": 0.6, "color": "#DE8C5D"},
                {"t": 0.8, "color": "#E8A05B"},
                {"t": 1.0, "color": "#E9A45C"},
            ], "insertColor": "#F7D475", "ditherAmount": 0.08},
            "far":    {"gradientStops": [{"t": 0.0, "color": "#33574F"}, {"t": 1.0, "color": "#6A9387"}], "insertColor": "#5D989E", "ditherAmount": 0.15},
            "near":   {"gradientStops": [{"t": 0.0, "color": "#17322C"}, {"t": 1.0, "color": "#668E80"}], "insertColor": "#5D989E", "ditherAmount": 0.20},
            # desert has a teal-tinted seam where it meets the mountains
            # (palette.md: "teal tint #5E8C7E at the seam, fading forward"),
            # sampled from the real extracted top-of-desert cells.
            "desert": {"gradientStops": [
                {"t": 0.0, "color": "#8DA080"},
                {"t": 0.15, "color": "#A7A67D"},
                {"t": 1.0, "color": "#9A8955"},
            ], "insertColor": "#AB7449", "ditherAmount": 0.25},
            "cactus": {"gradientStops": [{"t": 0.0, "color": "#46543F"}, {"t": 1.0, "color": "#333F31"}], "insertColor": "#60AD70", "ditherAmount": 0.15},
        },
        "sunGlow": {"color": "#F9DCA8", "intensity": 1.0},
        "showInserts": True,
    }
    (OUT_PATH / "default-palette.json").write_text(json.dumps(default_palette, indent=2), encoding="utf-8")
    print("wrote default-palette.json")

if __name__ == "__main__":
    main()
