import filamentData from "./data/filament-colors.json";

export interface FilamentColor {
  name: string;
  hex: string;
}

export interface FilamentCategory {
  name: string;
  sourceUrl: string;
  colors: FilamentColor[];
}

export const filamentCategories: FilamentCategory[] = filamentData.categories;

const byHex = new Map<string, FilamentColor>();
for (const cat of filamentCategories) {
  for (const c of cat.colors) byHex.set(c.hex.toUpperCase(), c);
}

export function findFilamentByHex(hex: string): FilamentColor | undefined {
  return byHex.get(hex.toUpperCase());
}
