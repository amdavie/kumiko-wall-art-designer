export type Region = "sky" | "far" | "near" | "desert" | "cactus";
export type Orientation = "L" | "R";

export interface Cell {
  col: number;
  row: number;
  orient: Orientation;
  region: Region;
  vertices: [number, number][];
  gradT: number;
}

export interface GridData {
  meta: {
    contentWidth: number;
    contentHeight: number;
    colPitch: number;
    numCols: number;
    numRowsPerCol: number;
  };
  cells: Cell[];
}

export type PatternPiece = [number, number][];

export interface KumikoPattern {
  id: string;
  orientation: Orientation;
  pieceCount: number;
  pieces: PatternPiece[];
}

export interface KumikoPatternsData {
  patterns: KumikoPattern[];
}

export interface KumikoPlacement {
  col: number;
  row: number;
  region: Region;
  patternId: string;
  orientation: Orientation;
  fillColors: string[];
  /** Uses the region's accentInsertColor instead of its insertColor, if set. */
  accent?: boolean;
}

export interface KumikoPlacementsData {
  placements: KumikoPlacement[];
}

export interface GradientStop {
  t: number;
  color: string;
}

export interface RegionParams {
  /** Sorted by t; first stop must be t=0, last must be t=1. Most regions use 2 (a simple top/bottom lerp); sky uses 6 to capture its violet-to-gold sweep. */
  gradientStops: GradientStop[];
  insertColor: string;
  /** Number of distinct output colors sampled along the gradient curve - keeps the region built from a small flat palette instead of a near-continuous blend. */
  colorSteps: number;
  /** 0 = hard bands at each color-step boundary, 1 = full statistical dithering (smoothest approximation of the continuous gradient using only colorSteps colors). */
  ditherAmount: number;
  /** Overrides insertColor for placements flagged `accent: true`. Only meaningful where set (currently just desert). */
  accentInsertColor?: string;
}

export interface SunGlowParams {
  color: string;
  /** 0 = no glow, 1 = matches the original artwork's intensity. Can go above 1 to exaggerate. */
  intensity: number;
  /** Number of discrete blend levels between the base gradient color and the glow color, quantized the same way as colorSteps - otherwise the glow's continuous distance falloff reintroduces a near-unique color per cell. */
  steps: number;
}

export interface DesignParams {
  frame: { color: string; widthIn: number };
  lattice: { color: string; widthIn: number };
  regions: Record<Region, RegionParams>;
  sunGlow: SunGlowParams;
  showInserts: boolean;
  /**
   * Thickness of each insert piece's own leg/arm geometry (not the part's
   * physical depth) - not a true perpendicular-to-arm measurement, since
   * pieces are raw traced polygons rather than centerline+width shapes.
   * Implemented as a same-color fill+stroke overlay per piece, which grows
   * the visible shape outward uniformly on all sides by half this value
   * (SVG stroke straddles the outline, and the fill already covers the
   * inside) - a deliberate approximation, not exact arm-width control.
   */
  insertThicknessIn: number;
}

export const REGIONS: Region[] = ["sky", "far", "near", "desert", "cactus"];

export const REGION_LABELS: Record<Region, string> = {
  sky: "Sky",
  far: "Far mountains",
  near: "Near mountains",
  desert: "Desert floor",
  cactus: "Saguaro cactus",
};
