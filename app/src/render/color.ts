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

/**
 * Snaps a continuous [0,1] value to one of `steps` evenly-spaced levels, so
 * output is built from a small, fixed palette instead of a near-continuous
 * blend - matching how the original artwork reads as ~15-20 flat colors
 * rather than a smooth gradient.
 *
 * The value still picks a position continuously, but that position is
 * snapped to the nearer of its two bracketing levels. Snapping alone
 * produces hard banding at each step boundary, so `ditherAmount` (0-1)
 * controls how much of the true fractional position between those two
 * levels is used as the probability of picking the upper one instead of
 * always rounding: amount=0 always rounds (crisp bands), amount=1 uses the
 * exact fraction (classic dithering - statistically approximates the smooth
 * original using only `steps` levels, breaking up the hard edges between
 * them). The per-cell choice is a deterministic pseudo-random draw, so it's
 * stable across re-renders instead of flickering.
 *
 * Shared by gradient sampling (steppedGradientColor) and the sun-glow blend
 * amount, which would otherwise reintroduce a near-unique color per cell.
 */
export function steppedFraction(
  value: number,
  steps: number,
  ditherAmount: number,
  col: number,
  row: number
): number {
  const n = Math.max(1, Math.round(steps) || 1);
  if (n === 1) return 0;

  const vc = Math.max(0, Math.min(1, value));
  const pos = vc * (n - 1);
  const lowerIdx = Math.min(n - 2, Math.floor(pos));
  const frac = pos - lowerIdx;

  const hardChoice = frac >= 0.5 ? 1 : 0;
  const upperProbability = hardChoice + (frac - hardChoice) * Math.max(0, Math.min(1, ditherAmount));
  const useUpper = seededRandom(col, row) < upperProbability;

  return (lowerIdx + (useUpper ? 1 : 0)) / (n - 1);
}

export function steppedGradientColor(
  stops: GradientStop[],
  t: number,
  steps: number,
  ditherAmount: number,
  col: number,
  row: number
): string {
  if ((Math.round(steps) || 1) <= 1) return sampleGradient(stops, 0);
  const levelT = steppedFraction(t, steps, ditherAmount, col, row);
  return sampleGradient(stops, levelT);
}
