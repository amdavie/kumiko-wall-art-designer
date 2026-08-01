import type { Cell, Orientation } from "../types";

export const UNITS_PER_INCH = 100 / 3; // column pitch is 3.0in = 100 design units

export function inchesToUnits(inches: number): number {
  return inches * UNITS_PER_INCH;
}

/**
 * Order a cell's 3 vertices into [V0, V1, V2] such that the affine map
 * point = V0 + u*(V1-V0) + v*(V2-V0) matches the local (u,v) frame used
 * when the kumiko pattern library was normalized (tools/extract_kumiko_library.py).
 */
export function orderVertices(vertices: [number, number][], orient: Orientation): [number, number][] {
  if (orient === "R") {
    const apex = vertices.reduce((a, b) => (b[0] > a[0] ? b : a));
    const left = vertices.filter((p) => p !== apex).sort((a, b) => a[1] - b[1]);
    return [left[0], left[1], apex];
  } else {
    const apex = vertices.reduce((a, b) => (b[0] < a[0] ? b : a));
    const right = vertices.filter((p) => p !== apex).sort((a, b) => a[1] - b[1]);
    return [right[0], right[1], apex];
  }
}

export function localToWorld(
  local: [number, number],
  ordered: [number, number][]
): [number, number] {
  const [V0, V1, V2] = ordered;
  const [u, v] = local;
  const x = V0[0] + u * (V1[0] - V0[0]) + v * (V2[0] - V0[0]);
  const y = V0[1] + u * (V1[1] - V0[1]) + v * (V2[1] - V0[1]);
  return [x, y];
}

export function cellPointsAttr(cell: Cell): string {
  return cell.vertices.map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join(" ");
}

export function cellCentroid(cell: Cell): [number, number] {
  const [a, b, c] = cell.vertices;
  return [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3];
}

// The original artwork's "sun glow" - a radial highlight in the sky, centred
// in the gap between the two mountain peaks (palette.md: "centred col 17.9 /
// row 19.4, in the middle valley"). Fixed to match the source; not user-configurable.
export const SUN_CENTER: [number, number] = [1733.33, 1039.23];
export const SUN_RADIUS = 480;

