import type { DesignParams } from "../types";
import { grid, placements, computeCellFill } from "./build";
import { findFilamentByHex } from "../filamentColors";

// Row 0 and 36 are fully clipped by the panel's rectangular border (0% of
// their area survives) - not physical pieces at all. Rows 1 and 35 are ~50%
// clipped - genuine half-triangles at the top/bottom edge. See geometry.ts /
// grid.json meta for contentHeight and the clip rect applied at render time.
const EXCLUDED_ROWS = new Set([0, 36]);
const HALF_ROWS = new Set([1, 35]);

/** Fabrication parts list: triangle count by color (full vs half), kumiko insert count by color. */
export function buildPartsListMarkdown(params: DesignParams): string {
  const triangleCounts = new Map<string, { full: number; half: number }>();
  for (const cell of grid.cells) {
    if (EXCLUDED_ROWS.has(cell.row)) continue;
    const fill = computeCellFill(params, cell);
    const entry = triangleCounts.get(fill) ?? { full: 0, half: 0 };
    if (HALF_ROWS.has(cell.row)) entry.half += 1;
    else entry.full += 1;
    triangleCounts.set(fill, entry);
  }

  const insertCounts = new Map<string, number>();
  for (const pl of placements) {
    const rp = params.regions[pl.region];
    const fill = pl.accent && rp.accentInsertColor ? rp.accentInsertColor : rp.insertColor;
    insertCounts.set(fill, (insertCounts.get(fill) ?? 0) + 1);
  }

  let totalFull = 0;
  let totalHalf = 0;
  const lines: string[] = ["## Triangles", ""];
  for (const [hex, { full, half }] of [...triangleCounts].sort((a, b) => a[0].localeCompare(b[0]))) {
    const parts = [];
    if (full) parts.push(`${full} full`);
    if (half) parts.push(`${half} half`);
    lines.push(`- ${hex}: ${parts.join(", ")}`);
    totalFull += full;
    totalHalf += half;
  }
  lines.push(`- **Total**: ${totalFull} full, ${totalHalf} half (${totalFull + totalHalf} triangles)`);

  let totalInserts = 0;
  lines.push("", "## Kumiko Inserts", "");
  for (const [hex, count] of [...insertCounts].sort((a, b) => a[0].localeCompare(b[0]))) {
    const match = findFilamentByHex(hex);
    const label = match ? `${match.name} (${hex})` : hex;
    lines.push(`- ${label}: ${count} insert${count === 1 ? "" : "s"}`);
    totalInserts += count;
  }
  lines.push(`- **Total**: ${totalInserts} inserts`);

  return lines.join("\n") + "\n";
}
