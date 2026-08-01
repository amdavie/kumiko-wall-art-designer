# Kumiko Wall Art Designer

A web app for generating color/pattern variations of the Sonoran-sunset kumiko
wall art panel (36x17 triangle lattice: sky, far mountains, near mountains,
desert floor, saguaro cactus).

## Running it

```
npm --prefix app install   # first time only
npm --prefix app run dev
```

Then open the printed `http://localhost:5173` URL.

## What's configurable in the app

- Frame border width & color
- Lattice bar width & color
- Per-region gradient colors (2 stops for far/near/desert/cactus; sky uses 6
  fixed stops to capture its violet→lavender→rose→coral→amber→gold sweep)
- Per-region kumiko insert color (5 regions) — restricted to real Polymaker
  Panchroma filament colors (Matte / PLA / Starlight, from
  `src/data/filament-colors.json`), grouped by product line in the picker,
  since these get 3D-printed. The gradient/frame/lattice fields stay free-form
  since those are painted, not printed.
- Dithering amount (random jitter along each region's gradient, per triangle)
- Sun glow color & intensity — a radial highlight blended into the sky in the
  valley between the two mountain peaks (center/radius are fixed to match the
  original, per `render/geometry.ts`'s `SUN_CENTER`/`SUN_RADIUS`)

Region *shapes* (which triangle belongs to sky/far/near/desert/cactus) and
kumiko insert *locations* are fixed — they were extracted once from the
original artwork and are not editable in the UI, per the project spec.

## Data files (`app/src/data/`)

These are the "external files" the design geometry lives in, so new kumiko
patterns can be added later without touching the app code.

- **`grid.json`** — the 1332-triangle lattice. Each cell: `{col, row, orient,
  region, vertices, gradT}`. `vertices` are 3 `[x,y]` points in the panel's
  own coordinate space (origin at the grid content's top-left, independent of
  frame width). `gradT` is that cell's position (0-1) within its own region's
  vertical span, used to sample the region's gradient.
- **`kumiko-patterns.json`** — the reusable pattern *shape* library (63
  distinct piece-sets, e.g. mitsu-kude, goma-gara kikko dense/sparse,
  asa-no-ha, the sun-spoke and rosette one-offs). Each pattern: `{id,
  orientation: "L"|"R", pieceCount, pieces}`, where `pieces` is an array of
  polygons, each polygon an array of `[u,v]` points in a **local unit-triangle
  frame**: `point = V0 + u*(V1-V0) + v*(V2-V0)`, with `[V0,V1,V2]` being a
  cell's own 3 vertices ordered by `render/geometry.ts::orderVertices` (this
  is what makes a pattern reusable at any cell of matching orientation).
- **`kumiko-placements.json`** — which cell gets which pattern: `{col, row,
  region, patternId, orientation}` for each of the 332 inserted cells. Color
  is *not* stored here — it's always the containing cell's region's
  `insertColor` param, set live in the app.
- **`default-palette.json`** — the initial `DesignParams`, matching the
  original artwork's colors exactly.

### Adding a new kumiko pattern

Append a new entry to `kumiko-patterns.json` with a unique `id`, its
`orientation`, and `pieces` as `[u,v]` polygons within the unit triangle
`(0,0)-(1,0)-(0,1)`. Then add/edit entries in `kumiko-placements.json`
pointing cells at that `patternId`. No code changes needed.

## How the source data was extracted (`tools/`)

The original `example/kumiko-colored-v2-noborder.svg` (and `palette.md`) were
parsed once by the Python scripts in `tools/` to produce the JSON above:

1. `extract_grid.py` — parse the 1332 base-fill triangle polygons into a
   col/row/orientation grid.
2. `classify_regions4.py` — classify each cell into sky/far/near/desert/cactus
   by hue banding (very clean separation). far/near started as a
   nearest-gradient-line color fit, since their filament colors are nearly
   identical (palette.md: "told apart by pattern plus base-fill value") — but
   `apply_near_markup.py` then overrides that with the real boundary, traced
   by hand over `example/near-range-markup.png` (a magenta scribble over the
   near-range silhouette on top of the original PNG). For each grid column it
   takes the topmost marked pixel as that column's near-range crest and
   reclassifies every far/near cell above/below it accordingly (interpolating
   across the 3 cactus-trunk columns, where the scribble is naturally
   interrupted). This corrected ~85 of 321 mountain cells that the color-only
   fit had wrong, most visibly at peaks where near had been reading almost
   the same color as far.

   Hand-tracing isn't pixel-perfect, so `smooth_near_boundary.py` runs next
   and snaps the boundary to a hard geometric constraint: in this triangular
   grid a 30-degree slope is exactly +/-1 row per column (that's the only
   angle a straight triangle edge can make against the column pitch), so the
   near-range crest can never legitimately jump by more than 1 row from one
   column to the next. It finds, per column, the closest valid crest (a
   simple DP - only adjacent-column steps of -1/0/+1 are considered) to the
   markup-derived one, treating columns with no clean far-then-near pair
   (cactus-interrupted ones) as unknown and interpolating those from their
   neighbors rather than trusting a false "no near here" reading. This is
   the same kind of correction you'd want any time the far/near split looks
   jagged rather than following clean triangle edges.

   Re-run both of these (`apply_near_markup.py` then
   `smooth_near_boundary.py`) after `classify_regions4.py` if the region
   classification is ever regenerated from scratch, and before
   `extract_kumiko_library.py` (which tags each kumiko placement with its
   cell's region at the time it runs).
3. `parse_kumiko.py` + `extract_kumiko_library.py` — parse the 1955 kumiko
   insert piece polygons, assign each to its containing cell, normalize into
   the local unit-triangle frame, and cluster identical shapes into the
   pattern library.
4. `finalize_data.py` — compute per-region gradient `t` (per-column for
   far/near, since each is a row of separate peaks rather than one contiguous
   band — see above), shift coordinates to
   the grid's own origin, and write the final `grid.json` /
   `default-palette.json`.

Re-running these isn't needed unless the source artwork changes — the output
JSON in `app/src/data/` is the checked-in source of truth for the app.
