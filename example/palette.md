# Sonoran sunset panel — current spec

Panel: 36 columns x 17 rows of equilateral triangles (35 half-rows, top and
bottom rows cut at the apex line). 3.0" column pitch, 3.46" edge.
Finished size approx. **108" x 58.9"**. Lattice bar width 11.31 design units
= approx. **0.181"**; kumiko insert strips are grown to match exactly.

## Frame and lattice
| element | colour |
|---|---|
| lattice + frame (wood) | `#EFE3C4` |

## Painted solid inserts (base fills)
| region | range | notes |
|---|---|---|
| sky | `#8E6EA4` -> `#F1BC74` | violet -> lavender -> rose -> coral -> amber -> pale gold, per-triangle dither |
| sun glow | -> `#F9DCA8` | radial, centred col 17.9 / row 19.4, in the middle valley |
| far range | `#33574F` -> `#6A9387` | dark crest -> lighter base |
| near range | `#17322C` -> `#668E80` | darker overall; near occludes far |
| desert floor | `#A7A67D` -> `#9A8955` | teal tint `#5E8C7E` at the seam, fading forward |
| cactus | `#46543F` -> `#333F31` | deep desaturated green, subtle light-top / dark-base |

## 3D-printed kumiko insert filaments
| filament | used for | cells | contrast vs base (min / median) |
|---|---|---|---|
| `#F7D475` | sky + sun spokes | 37 | 2.6 / 62.9 |
| `#5D989E` | far range **and** near range | 163 | 1.6 / 50.7 (far), 26.4 / 83.1 (near) |
| `#60AD70` | cactus | 124 | 64.6 / 74.8 |
| `#AB7449` | desert floor | ~20 | 5.1 / 29.3 |
| `#92864F` | floor scrub clumps | ~8 | |

Five filaments. The two mountain ranges share a filament colour and are told
apart by pattern plus base-fill value.

## Kumiko patterns by region
| region | pattern | pieces / cell | cell coverage (as drawn) |
|---|---|---|---|
| cactus | asa-no-ha | 9 | 21.6% |
| far range | goma-gara kikko (dense rosette form) | 9 | 20.7% |
| near range | **goma-gara kikko** (sparse form) | 3 | 13.7% |
| sky / floor | mitsu-kude | 3 | 9.3% |
| sun core | radial spokes | varies | |

The near range was changed from yae asa-no-ha (9 pieces, 27.2%) to goma-gara
kikko (3 pieces, 13.7%) so more of the dark near-range base fill reads through.
Geometry copied piece-for-piece from the existing goma-gara kikko cells in
`kumiko-patterns.pdf` (e.g. col 4 row 23), matched by triangle orientation —
not redrawn.

## Corrections applied to both versions
| cell | was | now | why |
|---|---|---|---|
| col 12 / row 16 | sky | far range | fills the notch between trunk and right arm |
| col 5  / row 23 | far range | near range | `near[5]` 24 -> 23; removes a 2-half-row step between col 4 and col 5 so the near crest descends 1 per column from the left edge |

## Cactus border (printed)
The lattice bars that bound each saguaro silhouette are printed in `#5F6244`
instead of cream wood. Interior bars inside a cactus stay wood.

| | segments | strip length |
|---|---|---|
| main saguaro | 50 | 173.2 in |
| small saguaro | 30 | 103.9 in |
| **total** | **80** | **277.1 in = 23.1 ft** |

Each segment is one full triangle edge: **3.464 in (88.0 mm)** long,
**0.181 in (4.61 mm)** wide - same width as the lattice.
Segments meet at 60/120 degree corners, so ends need mitring.

## Region geometry
Cactus silhouettes are exactly the cells carrying the dense asanoha pattern
in `kumiko-patterns.pdf` (124 cells, 100% agreement):
- main saguaro: trunk cols 10-11 rows 9-35; arms cols 7-8 and 13-14 with
  staggered shoulders at col 9 and col 12
- small saguaro: trunk col 25 rows 19-33; arms col 23 and col 27

Manual correction: cell col 12 / row 16 (between the main trunk and its right
arm) reassigned from sky to far range, so the mountain slope reads continuously
behind the cactus.

Far-range crest and near-range crest were recovered from their pattern cells
plus the luminance break in `candidate.png`; the near-range pattern class
falls 100% inside the near range, the far class 43/52 in the far range
(the other 9 are floor scrub reusing the same motif).

---

# Version 2  (`kumiko-patterns-v2.pdf` -> `kumiko-colored-v2.svg` / `.png`)

Identical to V1 except the small saguaro is removed. Verified: of the 1232 cells
outside the removed saguaro, **1232 have byte-identical base fills to V1** and
zero differ.

## Source transform
`kumiko-patterns-v2.pdf` is the design rotated 90 degrees clockwise into a
portrait page (4104 x 6929.8). Un-rotated with:

    v1_x = 6929.74 - v2_y      v1_y = v2_x

Verified: all 1260 cells map onto unique V1 cells, max centroid error 0.08 units.

## Differences from V1
- Small (right) saguaro removed - 28 cells, now filling naturally as
  20 near range, 6 desert floor, 2 far range.
- Left saguaro **unchanged**: same 96-cell silhouette, same `#46543F`->`#333F31`
  green base ramp, same `#60AD70` asa-no-ha inserts, same 50-segment
  `#5F6244` printed border.
- The left saguaro's tips and shoulders now carry a different motif in the PDF -
  8 pairs of cells at the crown of the trunk, both arms, and the three shoulders.
  These are still cactus cells, so they keep the green base and `#60AD70`
  filament; only the pattern geometry changed (rounded caps).
- Several new motifs elsewhere, including a 26-vertex rosette in the floor.

## V2 inserts
332 cells, 1955 pieces (V1: 352 cells, 2148 pieces), by region:
cactus 96, far range 82, near range 78, floor 40, sky 36.
Filament assignment unchanged from V1 - five colours.

## V2 border variants
- `kumiko-colored-v2.svg` / `.png` - with the `#5F6244` printed border (50 segments)
- `kumiko-colored-v2-noborder.svg` / `.png` - identical apart from the border
