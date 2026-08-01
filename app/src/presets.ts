import type { DesignParams } from "./types";

const STORAGE_KEY = "kumiko-presets";

export interface Preset {
  id: number;
  params: DesignParams;
}

interface PresetStore {
  nextId: number;
  presets: Preset[];
}

function readStore(): PresetStore {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return { nextId: 1, presets: [] };
    const parsed = JSON.parse(raw) as PresetStore;
    if (!Array.isArray(parsed.presets) || typeof parsed.nextId !== "number") {
      return { nextId: 1, presets: [] };
    }
    return parsed;
  } catch {
    return { nextId: 1, presets: [] };
  }
}

function writeStore(store: PresetStore) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
}

export function loadPresets(): Preset[] {
  return readStore().presets;
}

export function addPreset(params: DesignParams): Preset {
  const store = readStore();
  const preset: Preset = { id: store.nextId, params };
  store.presets.push(preset);
  store.nextId += 1;
  writeStore(store);
  return preset;
}

export function deletePreset(id: number): Preset[] {
  const store = readStore();
  store.presets = store.presets.filter((p) => p.id !== id);
  writeStore(store);
  return store.presets;
}
