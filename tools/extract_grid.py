"""
Step 1: Parse the base-fill triangle layer from the source SVG into a
structured grid (col, row, orientation, vertices, fill color).
"""
import json
import re
from pathlib import Path

SVG_PATH = Path(__file__).parent.parent / "example" / "kumiko-colored-v2-noborder.svg"
OUT_PATH = Path(__file__).parent / "out"
OUT_PATH.mkdir(exist_ok=True)

def parse_points(s):
    pts = []
    for pair in s.strip().split():
        x, y = pair.split(",")
        pts.append((float(x), float(y)))
    return pts

def main():
    data = SVG_PATH.read_text(encoding="utf-8")

    g1_start = data.index("<g shape-rendering")
    g1_end = data.index("</g>", g1_start)
    base_block = data[g1_start:g1_end]

    polys = re.findall(r'<polygon points="([^"]+)" fill="(#[0-9A-Fa-f]{6})"/>', base_block)
    print("base fill polygons found:", len(polys))

    cells = []
    for points_str, fill in polys:
        pts = parse_points(points_str)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx = sum(xs) / 3
        cy = sum(ys) / 3
        cells.append({
            "vertices": pts,
            "fill": fill,
            "cx": cx,
            "cy": cy,
        })

    xs_all = sorted(set(round(c["cx"], 1) for c in cells))
    # Determine column bands by clustering cx into 36 bands
    band_width = 100.0
    min_x = min(min(v[0] for v in c["vertices"]) for c in cells)
    print("min_x (should be ~60):", min_x)

    for c in cells:
        c["col"] = round((c["cx"] - min_x) // band_width)
        # orientation: apex-right if two verts share the min x of the triangle
        xs = [round(v[0]) for v in c["vertices"]]
        min_vx = min(xs)
        count_min = xs.count(min_vx)
        c["orient"] = "R" if count_min == 2 else "L"  # apex points Right or Left

    cols = sorted(set(c["col"] for c in cells))
    print("num col bands:", len(cols), "range:", min(cols), max(cols))

    # Within each column band, sort by cy to assign row index
    from collections import defaultdict
    by_col = defaultdict(list)
    for c in cells:
        by_col[c["col"]].append(c)
    row_counts = set()
    for col, lst in by_col.items():
        lst.sort(key=lambda c: c["cy"])
        for i, c in enumerate(lst):
            c["row"] = i
        row_counts.add(len(lst))
    print("row counts per column:", row_counts)

    # y bounds
    min_y = min(min(v[1] for v in c["vertices"]) for c in cells)
    max_y = max(max(v[1] for v in c["vertices"]) for c in cells)
    print("y range of vertices:", min_y, max_y)

    out = {
        "meta": {
            "minX": min_x,
            "colPitch": band_width,
            "minVertexY": min_y,
            "maxVertexY": max_y,
            "numCols": len(cols),
        },
        "cells": cells,
    }
    (OUT_PATH / "grid_raw.json").write_text(json.dumps(out), encoding="utf-8")
    print("wrote", OUT_PATH / "grid_raw.json")

if __name__ == "__main__":
    main()
