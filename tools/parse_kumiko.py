"""
Step 3a: Parse the kumiko insert piece polygons and assign each piece to
its containing base-triangle cell (by column band + point-in-triangle test).
"""
import json
import re
from pathlib import Path

SVG_PATH = Path(__file__).parent.parent / "example" / "kumiko-colored-v2-noborder.svg"
OUT_PATH = Path(__file__).parent / "out"

def parse_points(s):
    pts = []
    for pair in s.strip().split():
        x, y = pair.split(",")
        pts.append((float(x), float(y)))
    return pts

def sign(p1, p2, p3):
    return (p1[0]-p3[0])*(p2[1]-p3[1]) - (p2[0]-p3[0])*(p1[1]-p3[1])

def point_in_triangle(pt, tri):
    d1 = sign(pt, tri[0], tri[1])
    d2 = sign(pt, tri[1], tri[2])
    d3 = sign(pt, tri[2], tri[0])
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)

def main():
    data = SVG_PATH.read_text(encoding="utf-8")
    g2_start = data.index("<g stroke-linejoin")
    g2_end = data.index("</g>", g2_start)
    block = data[g2_start:g2_end]

    pieces = re.findall(
        r'<polygon points="([^"]+)" fill="(#[0-9A-Fa-f]{6})" stroke="#[0-9A-Fa-f]{6}" stroke-width="([\d.]+)"/>',
        block,
    )
    print("kumiko piece polygons found:", len(pieces))

    grid = json.loads((OUT_PATH / "grid_raw.json").read_text(encoding="utf-8"))
    cells = grid["cells"]
    band_width = grid["meta"]["colPitch"]
    min_x = grid["meta"]["minX"]

    from collections import defaultdict
    cells_by_col = defaultdict(list)
    for c in cells:
        cells_by_col[c["col"]].append(c)

    unassigned = 0
    piece_records = []
    for points_str, fill, sw in pieces:
        pts = parse_points(points_str)
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        col_guess = int((cx - min_x) // band_width)
        found_cell = None
        for col in (col_guess - 1, col_guess, col_guess + 1):
            for c in cells_by_col.get(col, []):
                if point_in_triangle((cx, cy), c["vertices"]):
                    found_cell = c
                    break
            if found_cell:
                break
        if not found_cell:
            unassigned += 1
            continue
        piece_records.append({
            "col": found_cell["col"],
            "row": found_cell["row"],
            "points": pts,
            "fill": fill,
            "strokeWidth": float(sw),
        })

    print("unassigned pieces:", unassigned)

    # group by cell
    cells_pieces = defaultdict(list)
    for p in piece_records:
        cells_pieces[(p["col"], p["row"])].append(p)

    print("num cells with inserts:", len(cells_pieces))
    piece_counts = sorted(len(v) for v in cells_pieces.values())
    from collections import Counter
    print("piece-count histogram:", Counter(piece_counts))

    out = {str(k): v for k, v in cells_pieces.items()}
    (OUT_PATH / "kumiko_pieces_by_cell.json").write_text(
        json.dumps({"cells": [{"col": k[0], "row": k[1], "pieces": v} for k, v in cells_pieces.items()]}),
        encoding="utf-8",
    )
    print("wrote kumiko_pieces_by_cell.json")

if __name__ == "__main__":
    main()
