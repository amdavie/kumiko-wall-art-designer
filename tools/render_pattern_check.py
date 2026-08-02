"""
Diagnostic: render actual base fill + kumiko inserts + lattice (matching
the live app, dithering off) for a cropped region, to visually verify a
manual pattern override.
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
APP_DATA = ROOT / "app" / "src" / "data"
OUT_PATH = Path(__file__).parent / "out"


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp_color(a, b, t):
    ra, ga, ba = hex_to_rgb(a)
    rb, gb, bb = hex_to_rgb(b)
    return "#%02X%02X%02X" % (
        round(ra + (rb - ra) * t),
        round(ga + (gb - ga) * t),
        round(ba + (bb - ba) * t),
    )


def sample_gradient(stops, t):
    t = max(0.0, min(1.0, t))
    if len(stops) == 1:
        return stops[0]["color"]
    for a, b in zip(stops, stops[1:]):
        if a["t"] <= t <= b["t"]:
            local_t = 0 if b["t"] == a["t"] else (t - a["t"]) / (b["t"] - a["t"])
            return lerp_color(a["color"], b["color"], local_t)
    return stops[-1]["color"]


def order_vertices(vertices, orient):
    if orient == "R":
        apex = max(vertices, key=lambda p: p[0])
        left = sorted([p for p in vertices if p != apex], key=lambda p: p[1])
        return [left[0], left[1], apex]
    else:
        apex = min(vertices, key=lambda p: p[0])
        right = sorted([p for p in vertices if p != apex], key=lambda p: p[1])
        return [right[0], right[1], apex]


def to_world(local_pt, ordered):
    V0, V1, V2 = ordered
    u, v = local_pt
    x = V0[0] + u * (V1[0] - V0[0]) + v * (V2[0] - V0[0])
    y = V0[1] + u * (V1[1] - V0[1]) + v * (V2[1] - V0[1])
    return (x, y)


def main():
    grid = json.loads((APP_DATA / "grid.json").read_text(encoding="utf-8"))
    palette = json.loads((APP_DATA / "default-palette.json").read_text(encoding="utf-8"))
    patterns = {p["id"]: p for p in json.loads((APP_DATA / "kumiko-patterns.json").read_text(encoding="utf-8"))["patterns"]}
    placements = json.loads((APP_DATA / "kumiko-placements.json").read_text(encoding="utf-8"))["placements"]
    cell_lookup = {(c["col"], c["row"]): c for c in grid["cells"]}

    row_lo, row_hi = 25, 34
    col_lo, col_hi = 22, 30
    crop = [c for c in grid["cells"] if row_lo <= c["row"] <= row_hi and col_lo <= c["col"] <= col_hi]
    ys = [y for c in crop for _, y in c["vertices"]]
    xs = [x for c in crop for x, _ in c["vertices"]]
    pad = 20
    vb_x0, vb_x1 = min(xs) - pad, max(xs) + pad
    vb_y0, vb_y1 = min(ys) - pad, max(ys) + pad

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_x0:.0f} {vb_y0:.0f} {vb_x1-vb_x0:.0f} {vb_y1-vb_y0:.0f}" font-family="monospace">']

    for c in crop:
        rp = palette["regions"][c["region"]]
        fill = sample_gradient(rp["gradientStops"], c["gradT"])
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in c["vertices"])
        svg.append(f'<polygon points="{pts}" fill="{fill}"/>')

    crop_coords = {(c["col"], c["row"]) for c in crop}
    for pl in placements:
        coord = (pl["col"], pl["row"])
        if coord not in crop_coords:
            continue
        cell = cell_lookup[coord]
        ordered = order_vertices(cell["vertices"], pl["orientation"])
        pattern = patterns[pl["patternId"]]
        rp = palette["regions"][pl["region"]]
        color = rp.get("accentInsertColor") if pl.get("accent") and rp.get("accentInsertColor") else rp["insertColor"]
        for piece in pattern["pieces"]:
            world_pts = [to_world(p, ordered) for p in piece]
            pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in world_pts)
            svg.append(f'<polygon points="{pts_str}" fill="{color}" stroke="{color}" stroke-width="1.5"/>')

    lattice_w = palette["lattice"]["widthIn"] * (100 / 3)
    for c in crop:
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in c["vertices"])
        svg.append(f'<polygon points="{pts}" fill="none" stroke="{palette["lattice"]["color"]}" stroke-width="{lattice_w:.1f}"/>')

    for c in crop:
        cx = sum(x for x, _ in c["vertices"]) / 3
        cy = sum(y for _, y in c["vertices"]) / 3
        svg.append(
            f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="11" fill="#ff00ff" '
            f'text-anchor="middle" dominant-baseline="middle">{c["col"]},{c["row"]}</text>'
        )

    svg.append("</svg>")
    out = OUT_PATH / "pattern_check.svg"
    out.write_text("\n".join(svg), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
