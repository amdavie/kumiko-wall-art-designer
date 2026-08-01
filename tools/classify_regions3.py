"""
Step 2 (final): Classify cells into 5 regions.
1. Hue-band family classification: sky / desert / cactus / mountain.
2. Within 'mountain' family, split into far vs near using per-cell
   nearest-gradient-line color vote, smoothed with a rolling-median
   filter down each column (removes isolated noisy flips while still
   allowing genuine interleaving between the two ranges).
3. Apply the two documented manual corrections from palette.md.
4. Compute a global top-to-bottom gradient t per cell.
"""
import json
import colorsys
from pathlib import Path
from collections import defaultdict, Counter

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

def median_smooth(votes, window=5):
    n = len(votes)
    half = window // 2
    out = []
    for i in range(n):
        lo, hi = max(0, i-half), min(n, i+half+1)
        window_vals = votes[lo:hi]
        out.append(sum(window_vals) > len(window_vals)/2)
    return out

def main():
    grid = json.loads((OUT_PATH / "grid_raw.json").read_text(encoding="utf-8"))
    cells = grid["cells"]

    far_line = tuple(hex_to_rgb(x) for x in REGION_LINES_HEX["far"])
    near_line = tuple(hex_to_rgb(x) for x in REGION_LINES_HEX["near"])

    for c in cells:
        hue, light, sat = hex_to_hls(c["fill"])
        c["family"] = family_from_hue(hue)

    by_col = defaultdict(list)
    for c in cells:
        if c["family"] == "mountain":
            by_col[c["col"]].append(c)

    for col, lst in by_col.items():
        lst.sort(key=lambda c: c["row"])
        votes = []
        for c in lst:
            rgb = hex_to_rgb(c["fill"])
            _, rf = project_resid(rgb, *far_line)
            _, rn = project_resid(rgb, *near_line)
            votes.append(rf <= rn)  # True = far
        smoothed = median_smooth(votes, window=5)
        for c, v in zip(lst, smoothed):
            c["region"] = "far" if v else "near"

    for c in cells:
        if c["family"] in ("sky", "desert", "cactus"):
            c["region"] = c["family"]

    for (col, row), region in MANUAL_CORRECTIONS.items():
        for c in cells:
            if c["col"] == col and c["row"] == row:
                c["region"] = region

    region_counts = Counter(c["region"] for c in cells)
    print("final region counts:", region_counts)

    def find(col, row):
        for c in cells:
            if c["col"] == col and c["row"] == row:
                return c
        return None
    print("spot check col12,row16 (expect far):", find(12, 16)["region"])
    print("spot check col5,row23 (expect near):", find(5, 23)["region"])
    print("spot check col10,row20 (expect cactus):", find(10, 20)["region"])
    print("spot check col0,row0 (expect sky):", find(0, 0)["region"])
    print("spot check col0,row36 (expect desert):", find(0, 36)["region"])

    content_min_y = grid["meta"]["minVertexY"]
    content_max_y = grid["meta"]["maxVertexY"]
    for c in cells:
        c["gradT"] = (c["cy"] - content_min_y) / (content_max_y - content_min_y)

    (OUT_PATH / "grid_classified3.json").write_text(json.dumps(grid), encoding="utf-8")
    print("wrote grid_classified3.json")

if __name__ == "__main__":
    main()
