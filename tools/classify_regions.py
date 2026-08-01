"""
Step 2: Classify each triangle cell into one of the 5 regions by fitting
its fill color against each region's known gradient line (from palette.md),
in linear RGB space. Assign region = best fit (min perpendicular residual),
plus t = projection parameter along that region's gradient line.
"""
import json
from pathlib import Path

OUT_PATH = Path(__file__).parent / "out"

REGIONS = {
    "sky": ("#8E6EA4", "#F1BC74"),
    "far": ("#33574F", "#6A9387"),
    "near": ("#17322C", "#668E80"),
    "desert": ("#A7A67D", "#9A8955"),
    "cactus": ("#46543F", "#333F31"),
}

def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def project(color, c0, c1):
    # color, c0, c1 are rgb tuples. Returns (t, residual_sq)
    dx = c1[0]-c0[0]; dy = c1[1]-c0[1]; dz = c1[2]-c0[2]
    denom = dx*dx+dy*dy+dz*dz
    if denom == 0:
        t = 0.0
    else:
        t = ((color[0]-c0[0])*dx + (color[1]-c0[1])*dy + (color[2]-c0[2])*dz) / denom
    tc = max(0.0, min(1.0, t))
    px = c0[0] + tc*dx; py = c0[1] + tc*dy; pz = c0[2] + tc*dz
    resid = (color[0]-px)**2 + (color[1]-py)**2 + (color[2]-pz)**2
    return t, tc, resid

def main():
    grid = json.loads((OUT_PATH / "grid_raw.json").read_text(encoding="utf-8"))
    region_lines = {name: (hex_to_rgb(a), hex_to_rgb(b)) for name, (a, b) in REGIONS.items()}

    counts = {name: 0 for name in REGIONS}
    low_confidence = []

    for cell in grid["cells"]:
        rgb = hex_to_rgb(cell["fill"])
        best = None
        results = {}
        for name, (c0, c1) in region_lines.items():
            t, tc, resid = project(rgb, c0, c1)
            results[name] = (t, tc, resid)
            if best is None or resid < results[best][2]:
                best = name
        cell["region"] = best
        cell["gradT"] = results[best][1]
        cell["gradTraw"] = results[best][0]
        cell["residual"] = results[best][2]
        counts[best] += 1

        sorted_r = sorted(results.items(), key=lambda kv: kv[1][2])
        margin = sorted_r[1][1][2] - sorted_r[0][1][2]
        if margin < 50:  # close call between two regions
            low_confidence.append({
                "col": cell["col"], "row": cell["row"], "fill": cell["fill"],
                "best": best, "second": sorted_r[1][0],
                "residBest": sorted_r[0][1][2], "residSecond": sorted_r[1][1][2],
            })

    print("counts:", counts)
    print("total cells:", len(grid["cells"]))
    print("low confidence count:", len(low_confidence))
    for lc in low_confidence[:40]:
        print(lc)

    # residual stats per region
    from collections import defaultdict
    resid_by_region = defaultdict(list)
    for cell in grid["cells"]:
        resid_by_region[cell["region"]].append(cell["residual"])
    for name, lst in resid_by_region.items():
        lst.sort()
        print(name, "n=", len(lst), "median resid=", lst[len(lst)//2], "max resid=", lst[-1])

    (OUT_PATH / "grid_classified.json").write_text(json.dumps(grid), encoding="utf-8")
    print("wrote grid_classified.json")

if __name__ == "__main__":
    main()
