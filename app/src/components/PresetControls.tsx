import { useEffect, useRef, useState } from "react";
import type { DesignParams } from "../types";
import { defaultParams } from "../defaultParams";
import { addPreset, deletePreset, loadPresets, type Preset } from "../presets";

interface Props {
  params: DesignParams;
  setParams: (updater: (prev: DesignParams) => DesignParams) => void;
}

export function PresetControls({ params, setParams }: Props) {
  const [presets, setPresets] = useState<Preset[]>(() => loadPresets());
  const [activeId, setActiveId] = useState<number | null>(null);
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    function onDocClick(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, [open]);

  const isOriginal = JSON.stringify(params) === JSON.stringify(defaultParams);
  const activeLabel = activeId === null ? "Original" : `Preset ${activeId}`;
  const activePreset = activeId === null ? null : presets.find((p) => p.id === activeId) ?? null;
  const activeParams = activePreset ? activePreset.params : defaultParams;
  const isDirty = JSON.stringify(params) !== JSON.stringify(activeParams);

  function selectOriginal() {
    setParams(() => defaultParams);
    setActiveId(null);
    setOpen(false);
  }

  function selectPreset(preset: Preset) {
    setParams(() => preset.params);
    setActiveId(preset.id);
    setOpen(false);
  }

  function handleSave() {
    if (isOriginal) return;
    const preset = addPreset(params);
    setPresets((prev) => [...prev, preset]);
    setActiveId(preset.id);
  }

  function handleDelete(id: number) {
    const remaining = deletePreset(id);
    setPresets(remaining);
    if (activeId === id) setActiveId(null);
  }

  function handleReset() {
    setParams(() => activeParams);
  }

  return (
    <div className="preset-controls">
      <button type="button" onClick={handleSave} disabled={isOriginal}>
        Save Preset
      </button>
      <div className="preset-dropdown" ref={ref}>
        <button type="button" className="preset-dropdown-toggle" onClick={() => setOpen((o) => !o)}>
          {activeLabel}
          <span className="preset-dropdown-caret">▾</span>
        </button>
        {open && (
          <div className="preset-popover">
            <div
              className={`preset-option${activeId === null ? " selected" : ""}`}
              onClick={selectOriginal}
            >
              <span className="preset-option-name">Original</span>
            </div>
            {presets.map((p) => (
              <div
                key={p.id}
                className={`preset-option${activeId === p.id ? " selected" : ""}`}
                onClick={() => selectPreset(p)}
              >
                <span className="preset-option-name">Preset {p.id}</span>
                <button
                  type="button"
                  className="preset-delete"
                  aria-label={`Delete Preset ${p.id}`}
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDelete(p.id);
                  }}
                >
                  ×
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
      <button type="button" onClick={handleReset} disabled={!isDirty}>
        Reset
      </button>
    </div>
  );
}
