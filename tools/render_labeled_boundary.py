"""
Diagnostic: render the far/near mountain band (all 36 columns) with a
col,row text label on every far/near cell, so the user can point at exact
cells that are misclassified instead of us guessing from a flat color image.

col = 0 is the LEFT edge of the grid; row = 0 is the TOP. Labels read
"c<col>,r<row>".
"""
import json
from pathlib import Path

OUT_PATH = Path(__file__).parent / "out"

REGION_COLORS = {
    "sky": "#e4d9f0",
    "far": "#4fc3f7",
    "near": "#01579b",
    "desert": "#ecdcb8",
    "cactus": "#8fbf94",
}
LABEL_COLORS = {
    "far": "#00232f",
    "near": "#ffffff",
}

def main():
    grid = json.loads((OUT_PATH / "grid_classified4.json").read_text(encoding="utf-8"))
    cells = grid["cells"]

    band = [c for c in cells if c["region"] in ("far", "near")]
    rows = [c["row"] for c in band]
    row_lo, row_hi = min(rows) - 3, max(rows) + 3

    context = [c for c in cells if row_lo <= c["row"] <= row_hi]
    ys = [y for c in context for _, y in c["vertices"]]
    xs = [x for c in context for x, _ in c["vertices"]]
    pad = 20
    vb_x0, vb_x1 = min(xs) - pad, max(xs) + pad
    vb_y0, vb_y1 = min(ys) - pad, max(ys) + pad

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_x0:.0f} {vb_y0:.0f} {vb_x1-vb_x0:.0f} {vb_y1-vb_y0:.0f}" font-family="monospace">']

    for c in context:
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in c["vertices"])
        svg.append(f'<polygon points="{pts}" fill="{REGION_COLORS[c["region"]]}" stroke="#7a6a4f" stroke-width="2"/>')

    # column number header along the top of the cropped band
    col_x = {}
    for c in context:
        col_x.setdefault(c["col"], []).extend(x for x, _ in c["vertices"])
    for col, xlist in col_x.items():
        cx = sum(xlist) / len(xlist)
        svg.append(f'<text x="{cx:.1f}" y="{vb_y0+14:.1f}" font-size="20" fill="#333" text-anchor="middle">{col}</text>')

    for c in band:
        cx = sum(x for x, _ in c["vertices"]) / 3
        cy = sum(y for _, y in c["vertices"]) / 3
        label = f'{c["col"]},{c["row"]}'
        svg.append(
            f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="15" fill="{LABEL_COLORS[c["region"]]}" '
            f'text-anchor="middle" dominant-baseline="middle">{label}</text>'
        )

    svg.append("</svg>")
    out = OUT_PATH / "labeled_boundary_full.svg"
    out.write_text("\n".join(svg), encoding="utf-8")
    print("wrote", out, "viewBox", vb_x1 - vb_x0, "x", vb_y1 - vb_y0)

if __name__ == "__main__":
    main()
