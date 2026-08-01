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
  ditherAmount: number;
}

export interface SunGlowParams {
  color: string;
  /** 0 = no glow, 1 = matches the original artwork's intensity. Can go above 1 to exaggerate. */
  intensity: number;
}

export interface DesignParams {
  frame: { color: string; widthIn: number };
  lattice: { color: string; widthIn: number };
  regions: Record<Region, RegionParams>;
  sunGlow: SunGlowParams;
  showInserts: boolean;
}

export const REGIONS: Region[] = ["sky", "far", "near", "desert", "cactus"];

export const REGION_LABELS: Record<Region, string> = {
  sky: "Sky",
  far: "Far mountains",
  near: "Near mountains",
  desert: "Desert floor",
  cactus: "Saguaro cactus",
};
