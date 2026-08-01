"""
Validation: reconstruct the full image from extracted data only
(grid_classified4.json region colors as a stand-in gradient, plus
kumiko_patterns.json + kumiko_placements.json transformed back to
absolute coordinates via each cell's actual vertices) and render to SVG
to visually compare against the source image.
"""
import json
from pathlib import Path
from collections import defaultdict

OUT_PATH = Path(__file__).parent / "out"

REGION_COLORS = {
    "sky": "#b39ddb",
    "far": "#4fc3f7",
    "near": "#01579b",
    "desert": "#d4b483",
    "cactus": "#2e7d32",
}
KUMIKO_COLORS = {
    "sky": "#F7D475",
    "far": "#5D989E",
    "near": "#5D989E",
    "desert": "#AB7449",
    "cactus": "#60AD70",
}

def order_vertices(vertices, orient):
    if orient == "R":
        left_pts = sorted([p for p in vertices if p != max(vertices, key=lambda q: q[0])], key=lambda p: p[1])
        apex = max(vertices, key=lambda q: q[0])
        return [left_pts[0], left_pts[1], apex]
    else:
        right_pts = sorted([p for p in vertices if p != min(vertices, key=lambda q: q[0])], key=lambda p: p[1])
        apex = min(vertices, key=lambda q: q[0])
        return [right_pts[0], right_pts[1], apex]

def to_world(local_pt, V0, V1, V2):
    u, v = local_pt
    x = V0[0] + u*(V1[0]-V0[0]) + v*(V2[0]-V0[0])
    y = V0[1] + u*(V1[1]-V0[1]) + v*(V2[1]-V0[1])
    return (x, y)

def main():
    grid = json.loads((OUT_PATH / "grid_classified4.json").read_text(encoding="utf-8"))
    cell_lookup = {(c["col"], c["row"]): c for c in grid["cells"]}
    patterns = {p["id"]: p for p in json.loads((OUT_PATH / "kumiko_patterns.json").read_text(encoding="utf-8"))["patterns"]}
    placements = json.loads((OUT_PATH / "kumiko_placements.json").read_text(encoding="utf-8"))["placements"]

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3720 2083">']
    for c in grid["cells"]:
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in c["vertices"])
        svg.append(f'<polygon points="{pts}" fill="{REGION_COLORS[c["region"]]}" stroke="#efe3c4" stroke-width="6"/>')

    for pl in placements:
        cell = cell_lookup[(pl["col"], pl["row"])]
        V0, V1, V2 = order_vertices(cell["vertices"], pl["orientation"])
        pattern = patterns[pl["patternId"]]
        color = KUMIKO_COLORS[pl["region"]]
        for piece in pattern["pieces"]:
            world_pts = [to_world(p, V0, V1, V2) for p in piece]
            pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in world_pts)
            svg.append(f'<polygon points="{pts_str}" fill="{color}" stroke="{color}" stroke-width="2"/>')

    svg.append("</svg>")
    (OUT_PATH / "full_validation.svg").write_text("\n".join(svg), encoding="utf-8")
    print("wrote full_validation.svg")

if __name__ == "__main__":
    main()
