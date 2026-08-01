"""
Step 2 (final v2): pure per-cell color nearest-line-fit for far/near split,
no piece-count hints (found unreliable), no column monotonicity assumption.
"""
import json
import colorsys
from pathlib import Path
from collections import Counter

OUT_PATH = Path(__file__).parent / "out"

REGION_LINES_HEX = {
    "sky": ("#8E6EA4", "#F1BC74"),
    "far": ("#33574F", "#6A9387"),
    "near": ("#17322C", "#668E80"),
    "desert": ("#A7A67D", "#9A8955"),
    "cactus": ("#46543F", "#333F31"),
}

MANUAL_CORRECTIONS = {
    (12, 16): "far",
    (5, 23): "near",
}

def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def hex_to_hls(h):
    r, g, b = (v/255 for v in hex_to_rgb(h))
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    return hh*360, l*100, s*100

def project_resid(rgb, c0, c1):
    dx, dy, dz = c1[0]-c0[0], c1[1]-c0[1], c1[2]-c0[2]
    denom = dx*dx+dy*dy+dz*dz
    t = ((rgb[0]-c0[0])*dx+(rgb[1]-c0[1])*dy+(rgb[2]-c0[2])*dz)/denom
    tc = max(0.0, min(1.0, t))
    px, py, pz = c0[0]+tc*dx, c0[1]+tc*dy, c0[2]+tc*dz
    resid = (rgb[0]-px)**2+(rgb[1]-py)**2+(rgb[2]-pz)**2
    return tc, resid

def family_from_hue(hue):
    if 42 < hue <= 95:
        return "desert"
    if 95 < hue <= 135:
        return "cactus"
    if 135 < hue <= 205:
        return "mountain"
    return "sky"

def main():
    grid = json.loads((OUT_PATH / "grid_raw.json").read_text(encoding="utf-8"))
    cells = grid["cells"]

    far_line = tuple(hex_to_rgb(x) for x in REGION_LINES_HEX["far"])
    near_line = tuple(hex_to_rgb(x) for x in REGION_LINES_HEX["near"])

    for c in cells:
        hue, light, sat = hex_to_hls(c["fill"])
        c["family"] = family_from_hue(hue)
        if c["family"] == "mountain":
            rgb = hex_to_rgb(c["fill"])
            _, rf = project_resid(rgb, *far_line)
            _, rn = project_resid(rgb, *near_line)
            c["region"] = "far" if rf <= rn else "near"
        else:
            c["region"] = c["family"]

    for (col, row), region in MANUAL_CORRECTIONS.items():
        for c in cells:
            if c["col"] == col and c["row"] == row:
                c["region"] = region

    region_counts = Counter(c["region"] for c in cells)
    print("final region counts:", region_counts)

    content_min_y = grid["meta"]["minVertexY"]
    content_max_y = grid["meta"]["maxVertexY"]
    for c in cells:
        c["gradT"] = (c["cy"] - content_min_y) / (content_max_y - content_min_y)

    (OUT_PATH / "grid_classified4.json").write_text(json.dumps(grid), encoding="utf-8")
    print("wrote grid_classified4.json")

    # diagnostic SVG colored by region
    region_colors = {
        "sky": "#b39ddb",
        "far": "#4fc3f7",
        "near": "#01579b",
        "desert": "#d4b483",
        "cactus": "#2e7d32",
    }
    min_x = grid["meta"]["minX"]
    svg_parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3720 2083">']
    for c in cells:
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in c["vertices"])
        svg_parts.append(f'<polygon points="{pts}" fill="{region_colors[c["region"]]}" />')
    svg_parts.append("</svg>")
    (OUT_PATH / "region_diagnostic.svg").write_text("\n".join(svg_parts), encoding="utf-8")
    print("wrote region_diagnostic.svg")

if __name__ == "__main__":
    main()
