"""
Apply user-confirmed far/near corrections while touching as little else as
possible.

The far/near boundary must obey a hard geometric constraint: in this
triangular grid a 30-degree slope is exactly +/-1 row per column (or flat);
nothing steeper is a valid triangle edge. So the boundary is represented as
one "split" value per column (the first row classified 'near'; rows below
that are 'near', rows above are 'far'), and this script finds the minimal
per-column adjustment (in squared-deviation-from-the-current-state terms)
that (a) satisfies every point the user has confirmed this round and (b)
keeps every column within +/-1 of its neighbors - via DP.

Baseline = the CURRENT region assignment in grid_classified4.json, not a
re-derivation from the hand markup. This is deliberate: re-deriving from
markup every round is what caused unrequested drift on unrelated columns in
earlier rounds. Each round should only move cells the user actually flagged
(plus whatever the +/-1 rule forces in between); everything the user hasn't
objected to should stay exactly as it was.

To apply a new round of corrections: replace POINT_CONSTRAINTS below with
this round's (col, row, 'near'|'far') points only - not the full history,
since the current file state already reflects every prior round.
"""
import json
from pathlib import Path
from collections import defaultdict

OUT_PATH = Path(__file__).parent / "out"
ROW_MIN, ROW_MAX = 0, 37  # split value = first row index classified 'near'; ROW_MAX means "no near in this column"

POINT_CONSTRAINTS = [
    (12, 25, "far"), (13, 25, "far"), (13, 24, "far"), (14, 24, "far"),
    (14, 25, "far"), (15, 25, "far"), (15, 24, "far"), (16, 24, "far"),
    (16, 23, "far"), (17, 23, "far"), (17, 22, "far"), (18, 22, "far"),
    (18, 21, "far"), (19, 21, "far"), (19, 20, "far"), (20, 20, "far"),
    (20, 19, "far"), (21, 19, "far"), (21, 18, "far"), (22, 18, "far"),
]

def main():
    grid = json.loads((OUT_PATH / "grid_classified4.json").read_text(encoding="utf-8"))

    by_col = defaultdict(list)
    for c in grid["cells"]:
        if c["region"] in ("far", "near"):
            by_col[c["col"]].append(c)

    cols = sorted(by_col.keys())

    baseline = {}
    for col in cols:
        near_rows = [c["row"] for c in by_col[col] if c["region"] == "near"]
        far_rows = [c["row"] for c in by_col[col] if c["region"] == "far"]
        if near_rows:
            baseline[col] = min(near_rows)
        elif far_rows:
            # no near cells currently in this column - the split sits
            # somewhere below its visible far cells; use "just past the
            # last one" rather than an extreme fallback like ROW_MAX, which
            # would create a huge, unwarranted pull on neighboring columns.
            baseline[col] = max(far_rows) + 1
        else:
            baseline[col] = ROW_MAX

    bounds = {col: [ROW_MIN, ROW_MAX] for col in cols}
    for col, row, kind in POINT_CONSTRAINTS:
        if kind == "near":
            bounds[col][1] = min(bounds[col][1], row)       # split <= row
        else:
            bounds[col][0] = max(bounds[col][0], row + 1)   # split >= row + 1
    for col, (lo, hi) in bounds.items():
        if lo > hi:
            raise ValueError(f"col {col}: conflicting constraints produced empty range [{lo},{hi}]")

    def allowed_states(col):
        lo, hi = bounds[col]
        return list(range(lo, hi + 1))

    def cost_fn(col, s):
        return (s - baseline[col]) ** 2

    # DP over the contiguous run of columns that have far/near cells at all
    dp = {}
    parent = {}
    first_col = cols[0]
    for s in allowed_states(first_col):
        dp[(first_col, s)] = cost_fn(first_col, s)

    prev_col = first_col
    for col in cols[1:]:
        for s in allowed_states(col):
            best_prev, best_val = None, None
            for ds in (-1, 0, 1):
                sp = s + ds
                if (prev_col, sp) not in dp:
                    continue
                v = dp[(prev_col, sp)]
                if best_val is None or v < best_val:
                    best_val = v
                    best_prev = sp
            if best_val is None:
                continue  # unreachable state given neighbor's allowed range
            dp[(col, s)] = best_val + cost_fn(col, s)
            parent[(col, s)] = best_prev
        prev_col = col

    last_col = cols[-1]
    reachable_last = [s for s in allowed_states(last_col) if (last_col, s) in dp]
    best_s = min(reachable_last, key=lambda s: dp[(last_col, s)])
    path = {last_col: best_s}
    cur_col, cur_s = last_col, best_s
    for col in reversed(cols[:-1]):
        cur_s = parent[(cur_col, cur_s)]
        path[col] = cur_s
        cur_col = col

    print("corrected split per column (first row classified 'near'):")
    changed_cols = 0
    for col in cols:
        marker = ""
        if path[col] != baseline[col]:
            marker = f"  <-- was {baseline[col]}"
            changed_cols += 1
        print(" ", col, path[col], marker)
    print("columns changed:", changed_cols)

    changed_cells = 0
    for col in cols:
        split = path[col]
        for c in by_col[col]:
            new_region = "near" if c["row"] >= split else "far"
            if new_region != c["region"]:
                changed_cells += 1
            c["region"] = new_region

    print("cells changed:", changed_cells)

    (OUT_PATH / "grid_classified4.json").write_text(json.dumps(grid), encoding="utf-8")
    print("updated grid_classified4.json")

if __name__ == "__main__":
    main()
