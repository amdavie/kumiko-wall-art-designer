import { useState, type ChangeEvent } from "react";
import type { DesignParams } from "../types";
import { REGIONS } from "../types";

interface Props {
  setParams: (updater: (prev: DesignParams) => DesignParams) => void;
}

function isValidSettings(data: unknown): data is DesignParams {
  if (typeof data !== "object" || data === null) return false;
  const d = data as Record<string, unknown>;
  if (typeof d.frame !== "object" || d.frame === null) return false;
  if (typeof d.lattice !== "object" || d.lattice === null) return false;
  if (typeof d.sunGlow !== "object" || d.sunGlow === null) return false;
  if (typeof (d.sunGlow as Record<string, unknown>).steps !== "number") return false;
  if (typeof d.showInserts !== "boolean") return false;
  if (typeof d.insertThicknessIn !== "number") return false;
  if (typeof d.regions !== "object" || d.regions === null) return false;
  const regions = d.regions as Record<string, unknown>;
  return REGIONS.every((r) => {
    const rp = regions[r];
    return (
      typeof rp === "object" &&
      rp !== null &&
      Array.isArray((rp as Record<string, unknown>).gradientStops) &&
      typeof (rp as Record<string, unknown>).insertColor === "string" &&
      typeof (rp as Record<string, unknown>).colorSteps === "number"
    );
  });
}

export function ImportPanel({ setParams }: Props) {
  const [error, setError] = useState<string | null>(null);

  async function handleFile(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    try {
      const text = await file.text();
      const data = JSON.parse(text);
      if (!isValidSettings(data)) {
        setError("That file doesn't look like a kumiko settings export.");
        return;
      }
      setParams(() => data);
      setError(null);
    } catch {
      setError("Couldn't read that file as JSON.");
    }
  }

  return (
    <div className="import-panel">
      <h2>Import</h2>
      <input
        type="file"
        accept="application/json,.json"
        onChange={handleFile}
        className="import-file-input"
        id="import-settings-input"
      />
      <label htmlFor="import-settings-input" className="import-file-label">
        Import settings (.json)
      </label>
      {error && <p className="import-error">{error}</p>}
    </div>
  );
}
