"""
Step 3b: Normalize each cell's kumiko insert pieces into a local
unit-triangle coordinate frame (independent of the cell's absolute
position/orientation on the canvas), then cluster cells whose normalized
piece geometry matches exactly into a reusable pattern library.

Local frame: point = V0 + u*(V1-V0) + v*(V2-V0), where V0,V1,V2 are the
cell's own 3 vertices in a canonical order determined by orientation
(R: top-left, bottom-left, apex-right / L: top-right, bottom-right, apex-left).
Two cells of the same orientation with the same pattern produce identical
(u,v) point sets.
"""
import json
from pathlib import Path
from collections import defaultdict

OUT_PATH = Path(__file__).parent / "out"

def order_vertices(vertices, orient):
    # vertices: list of 3 (x,y). orient: 'R' (apex right) or 'L' (apex left)
    by_y = sorted(vertices, key=lambda p: p[1])
    # the two vertices sharing the "flat" x side are the ones NOT at the apex.
    if orient == "R":
        left_pts = sorted([p for p in vertices if p != max(vertices, key=lambda q: q[0])], key=lambda p: p[1])
        apex = max(vertices, key=lambda q: q[0])
        top_left, bottom_left = left_pts[0], left_pts[1]
        return [top_left, bottom_left, apex]
    else:
        right_pts = sorted([p for p in vertices if p != min(vertices, key=lambda q: q[0])], key=lambda p: p[1])
        apex = min(vertices, key=lambda q: q[0])
        top_right, bottom_right = right_pts[0], right_pts[1]
        return [top_right, bottom_right, apex]

def to_local(pt, V0, V1, V2):
    # solve pt = V0 + u*(V1-V0) + v*(V2-V0)
    ax, ay = V1[0]-V0[0], V1[1]-V0[1]
    bx, by = V2[0]-V0[0], V2[1]-V0[1]
    px, py = pt[0]-V0[0], pt[1]-V0[1]
    det = ax*by - bx*ay
    u = (px*by - bx*py) / det
    v = (ax*py - px*ay) / det
    return (round(u, 4), round(v, 4))

def main():
    grid = json.loads((OUT_PATH / "grid_classified4.json").read_text(encoding="utf-8"))
    cell_lookup = {(c["col"], c["row"]): c for c in grid["cells"]}

    kumiko = json.loads((OUT_PATH / "kumiko_pieces_by_cell.json").read_text(encoding="utf-8"))

    placements = []
    signature_to_pattern = {}
    pattern_defs = []
    fill_colors_seen = defaultdict(set)

    for entry in kumiko["cells"]:
        col, row = entry["col"], entry["row"]
        cell = cell_lookup[(col, row)]
        orient = cell["orient"]
        V0, V1, V2 = order_vertices(cell["vertices"], orient)

        local_pieces = []
        for piece in entry["pieces"]:
            local_pts = [to_local(p, V0, V1, V2) for p in piece["points"]]
            local_pieces.append(local_pts)
            fill_colors_seen[(col, row)].add(piece["fill"])

        # order-independent signature: sort pieces by their rounded centroid
        def centroid(pts):
            n = len(pts)
            return (round(sum(p[0] for p in pts)/n, 3), round(sum(p[1] for p in pts)/n, 3))
        local_pieces_sorted = sorted(local_pieces, key=centroid)
        sig = (orient, tuple(tuple(pts) for pts in local_pieces_sorted))

        if sig not in signature_to_pattern:
            pattern_id = f"p{len(pattern_defs)}"
            signature_to_pattern[sig] = pattern_id
            pattern_defs.append({
                "id": pattern_id,
                "orientation": orient,
                "pieceCount": len(local_pieces_sorted),
                "pieces": local_pieces_sorted,
            })
        pattern_id = signature_to_pattern[sig]

        colors = fill_colors_seen[(col, row)]
        placements.append({
            "col": col,
            "row": row,
            "region": cell["region"],
            "patternId": pattern_id,
            "orientation": orient,
            "fillColors": sorted(colors),
        })

    print("total placements:", len(placements))
    print("unique pattern shapes:", len(pattern_defs))
    from collections import Counter
    pattern_usage = Counter(p["patternId"] for p in placements)
    print("pattern usage counts:", pattern_usage.most_common())

    # cross-check: which regions use which patterns
    region_patterns = defaultdict(set)
    for p in placements:
        region_patterns[p["region"]].add(p["patternId"])
    for region, pats in region_patterns.items():
        print(region, "-> patterns:", pats, "counts:", {pid: pattern_usage[pid] for pid in pats})

    # cross-check fill colors per region
    region_colors = defaultdict(set)
    for p in placements:
        region_colors[p["region"]].update(p["fillColors"])
    for region, colors in region_colors.items():
        print(region, "fill colors used:", colors)

    (OUT_PATH / "kumiko_patterns.json").write_text(json.dumps({"patterns": pattern_defs}), encoding="utf-8")
    (OUT_PATH / "kumiko_placements.json").write_text(json.dumps({"placements": placements}), encoding="utf-8")
    print("wrote kumiko_patterns.json and kumiko_placements.json")

if __name__ == "__main__":
    main()
