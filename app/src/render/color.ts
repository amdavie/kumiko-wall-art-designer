export function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace("#", "");
  return [
    parseInt(h.slice(0, 2), 16),
    parseInt(h.slice(2, 4), 16),
    parseInt(h.slice(4, 6), 16),
  ];
}

export function rgbToHex(r: number, g: number, b: number): string {
  const c = (v: number) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0");
  return `#${c(r)}${c(g)}${c(b)}`;
}

export function lerpColor(startHex: string, endHex: string, t: number): string {
  const [r0, g0, b0] = hexToRgb(startHex);
  const [r1, g1, b1] = hexToRgb(endHex);
  const tc = Math.max(0, Math.min(1, t));
  return rgbToHex(r0 + (r1 - r0) * tc, g0 + (g1 - g0) * tc, b0 + (b1 - b0) * tc);
}

export interface GradientStop {
  t: number;
  color: string;
}

/** Piecewise-linear interpolation across an arbitrary number of stops (min 2, sorted by t). */
export function sampleGradient(stops: GradientStop[], t: number): string {
  const tc = Math.max(0, Math.min(1, t));
  if (stops.length === 1) return stops[0].color;
  for (let i = 0; i < stops.length - 1; i++) {
    const a = stops[i];
    const b = stops[i + 1];
    if (tc >= a.t && tc <= b.t) {
      const localT = b.t === a.t ? 0 : (tc - a.t) / (b.t - a.t);
      return lerpColor(a.color, b.color, localT);
    }
  }
  return stops[stops.length - 1].color;
}

export function blendColor(baseHex: string, targetHex: string, amount: number): string {
  return lerpColor(baseHex, targetHex, amount);
}

// Deterministic pseudo-random in [0,1) from integer coordinates, so the
// dither pattern is stable across re-renders for the same cell.
export function seededRandom(col: number, row: number): number {
  let h = col * 374761393 + row * 668265263;
  h = (h ^ (h >>> 13)) * 1274126177;
  h = h ^ (h >>> 16);
  return ((h >>> 0) % 100000) / 100000;
}

export function ditheredT(baseT: number, col: number, row: number, amount: number): number {
  const r = seededRandom(col, row) * 2 - 1; // [-1, 1)
  return Math.max(0, Math.min(1, baseT + r * amount));
}
