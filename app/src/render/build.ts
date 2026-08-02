import type { Cell, DesignParams, GridData, KumikoPatternsData, KumikoPlacementsData, Region } from "../types";
import { blendColor, steppedGradientColor, steppedFraction } from "./color";
import { orderVertices, localToWorld, cellPointsAttr, cellCentroid, SUN_CENTER, SUN_RADIUS } from "./geometry";

import gridData from "../data/grid.json";
import patternsData from "../data/kumiko-patterns.json";
import placementsData from "../data/kumiko-placements.json";

export const grid = gridData as unknown as GridData;
export const patternsById = new Map(
  (patternsData as unknown as KumikoPatternsData).patterns.map((p) => [p.id, p])
);
export const placements = (placementsData as unknown as KumikoPlacementsData).placements;

export const cellById = new Map(grid.cells.map((c) => [`${c.col}:${c.row}`, c]));

export interface Poly {
  key: string;
  points: string;
  fill: string;
}

export function computeCellFill(params: DesignParams, cell: Cell): string {
  const rp = params.regions[cell.region];
  let fill = steppedGradientColor(rp.gradientStops, cell.gradT, rp.colorSteps, rp.ditherAmount, cell.col, cell.row);

  if (cell.region === "sky" && params.sunGlow.intensity > 0) {
    const [cx, cy] = cellCentroid(cell);
    const [sx, sy] = SUN_CENTER;
    const dist = Math.hypot(cx - sx, cy - sy);
    const falloff = Math.max(0, 1 - dist / SUN_RADIUS);
    const amount = Math.min(1, falloff * params.sunGlow.intensity);
    if (amount > 0) {
      const steppedAmount = steppedFraction(amount, params.sunGlow.steps, rp.ditherAmount, cell.col, cell.row + 10000);
      if (steppedAmount > 0) fill = blendColor(fill, params.sunGlow.color, steppedAmount);
    }
  }

  return fill;
}

export function computeBaseFillPolys(params: DesignParams, regionFilter?: Region): Poly[] {
  const out: Poly[] = [];
  for (const cell of grid.cells) {
    if (regionFilter && cell.region !== regionFilter) continue;
    const fill = computeCellFill(params, cell);
    out.push({ key: `${cell.col}:${cell.row}`, points: cellPointsAttr(cell), fill });
  }
  return out;
}

export function computeInsertPolys(params: DesignParams, regionFilter?: Region): Poly[] {
  const out: Poly[] = [];
  for (const pl of placements) {
    if (regionFilter && pl.region !== regionFilter) continue;
    const cell = cellById.get(`${pl.col}:${pl.row}`);
    const pattern = patternsById.get(pl.patternId);
    if (!cell || !pattern) continue;
    const ordered = orderVertices(cell.vertices, pl.orientation);
    const rp = params.regions[pl.region];
    const fill = pl.accent && rp.accentInsertColor ? rp.accentInsertColor : rp.insertColor;
    pattern.pieces.forEach((piece, i) => {
      const pts = piece.map((p) => localToWorld(p, ordered));
      const pointsAttr = pts.map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join(" ");
      out.push({ key: `${pl.col}:${pl.row}:${i}`, points: pointsAttr, fill });
    });
  }
  return out;
}
