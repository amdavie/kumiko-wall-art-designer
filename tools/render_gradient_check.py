"""
Diagnostic: render actual gradient-sampled colors (dithering off) for a
cropped region, with col,row labels, to visually verify smoothing of the
per-column gradT normalization for far/near mountain peaks.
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


def main():
    grid = json.loads((APP_DATA / "grid.json").read_text(encoding="utf-8"))
    palette = json.loads((APP_DATA / "default-palette.json").read_text(encoding="utf-8"))

    row_lo, row_hi = 17, 30
    col_lo, col_hi = 1, 12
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
        svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="#00000022" stroke-width="1.5"/>')

    for c in crop:
        cx = sum(x for x, _ in c["vertices"]) / 3
        cy = sum(y for _, y in c["vertices"]) / 3
        svg.append(
            f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="13" fill="#ff00ff" '
            f'text-anchor="middle" dominant-baseline="middle">{c["col"]},{c["row"]}</text>'
        )

    svg.append("</svg>")
    out = OUT_PATH / "gradient_check.svg"
    out.write_text("\n".join(svg), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
