"""
Step 2 (refined): Classify cells into 5 regions.
1. Hue-band family classification: sky / desert / cactus / mountain.
2. Within 'mountain' family, split into far vs near using:
   - hard hints from kumiko insert piece-count (9pc -> far, 3pc -> near)
   - per-column monotonic split fit (far always above near in a column)
     using color nearest-line-fit votes for unconstrained cells.
3. Compute a global top-to-bottom gradient t per cell (same y-basis for
   all regions) for use by the rendering engine.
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
    # sky: ~[240,360) U [0,42]; desert: (42,95]; cactus: (95,135]; mountain: (135,205]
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
    kumiko = json.loads((OUT_PATH / "kumiko_pieces_by_cell.json").read_text(encoding="utf-8"))
    piece_count_by_cell = {(c["col"], c["row"]): len(c["pieces"]) for c in kumiko["cells"]}

    far_line = tuple(hex_to_rgb(x) for x in REGION_LINES_HEX["far"])
    near_line = tuple(hex_to_rgb(x) for x in REGION_LINES_HEX["near"])

    family_counts = Counter()
    for c in cells:
        hue, light, sat = hex_to_hls(c["fill"])
        fam = family_from_hue(hue)
        c["family"] = fam
        c["hue"] = hue
        family_counts[fam] += 1
    print("family counts:", family_counts)

    # --- far/near split for 'mountain' family ---
    by_col = defaultdict(list)
    for c in cells:
        if c["family"] == "mountain":
            by_col[c["col"]].append(c)

    total_corrections = 0
    for col, lst in by_col.items():
        lst.sort(key=lambda c: c["row"])
        n = len(lst)
        votes = []  # True = prefers far
        hard = []   # None, True (must be far), False (must be near)
        for c in lst:
            rgb = hex_to_rgb(c["fill"])
            _, rf = project_resid(rgb, *far_line)
            _, rn = project_resid(rgb, *near_line)
            votes.append(rf <= rn)
            pc = piece_count_by_cell.get((c["col"], c["row"]))
            if pc == 9:
                hard.append(True)
            elif pc == 3:
                hard.append(False)
            else:
                hard.append(None)

        # find split index s (0..n): rows[0:s] = far, rows[s:n] = near
        # minimizing mismatches vs votes, subject to hard constraints
        best_s, best_cost = 0, None
        for s in range(0, n+1):
            cost = 0
            feasible = True
            for i in range(n):
                label_far = i < s
                if hard[i] is not None and hard[i] != label_far:
                    feasible = False
                    break
                if votes[i] != label_far:
                    cost += 1
            if not feasible:
                continue
            if best_cost is None or cost < best_cost:
                best_cost = cost
                best_s = s
        if best_cost is None:
            # no feasible split (conflicting hard constraints) - fall back to hard hints only, ignore ordering
            for i, c in enumerate(lst):
                c["region"] = "far" if hard[i] else ("near" if hard[i] is False else ("far" if votes[i] else "near"))
        else:
            for i, c in enumerate(lst):
                c["region"] = "far" if i < best_s else "near"
            total_corrections += best_cost

    print("total color-vote corrections made by split-fit:", total_corrections)

    for c in cells:
        if c["family"] in ("sky", "desert", "cactus"):
            c["region"] = c["family"]

    region_counts = Counter(c["region"] for c in cells)
    print("final region counts:", region_counts)

    # spot checks from palette.md
    def find(col, row):
        for c in cells:
            if c["col"] == col and c["row"] == row:
                return c
        return None
    print("spot check col12,row16 (expect far):", find(12, 16)["region"], find(12, 16)["fill"])

    # --- global gradient t ---
    content_min_y = grid["meta"]["minVertexY"]
    content_max_y = grid["meta"]["maxVertexY"]
    for c in cells:
        c["gradT"] = (c["cy"] - content_min_y) / (content_max_y - content_min_y)

    (OUT_PATH / "grid_classified2.json").write_text(json.dumps(grid), encoding="utf-8")
    print("wrote grid_classified2.json")

if __name__ == "__main__":
    main()
