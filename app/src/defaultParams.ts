import type { DesignParams } from "./types";
import defaultPalette from "./data/default-palette.json";

export const defaultParams: DesignParams = defaultPalette as unknown as DesignParams;
