import type { DesignParams, Region } from "../types";
import { REGIONS } from "../types";
import { ColorField } from "./ColorField";
import { RegionControls } from "./RegionControls";

interface Props {
  params: DesignParams;
  setParams: (updater: (prev: DesignParams) => DesignParams) => void;
}

export function ControlsPanel({ params, setParams }: Props) {
  function updateRegion(region: Region, patch: Partial<DesignParams["regions"][Region]>) {
    setParams((prev) => ({
      ...prev,
      regions: { ...prev.regions, [region]: { ...prev.regions[region], ...patch } },
    }));
  }

  return (
    <div className="controls-panel">
      <section>
        <h2>Frame &amp; lattice</h2>
        <ColorField
          label="Frame color"
          value={params.frame.color}
          onChange={(hex) => setParams((p) => ({ ...p, frame: { ...p.frame, color: hex } }))}
        />
        <label className="number-field">
          Frame width (in)
          <input
            type="number"
            step={0.05}
            min={0}
            value={params.frame.widthIn}
            onChange={(e) =>
              setParams((p) => ({ ...p, frame: { ...p.frame, widthIn: Number(e.target.value) } }))
            }
          />
        </label>
        <ColorField
          label="Lattice color"
          value={params.lattice.color}
          onChange={(hex) => setParams((p) => ({ ...p, lattice: { ...p.lattice, color: hex } }))}
        />
        <label className="number-field">
          Lattice width (in)
          <input
            type="number"
            step={0.01}
            min={0.02}
            value={params.lattice.widthIn}
            onChange={(e) =>
              setParams((p) => ({ ...p, lattice: { ...p.lattice, widthIn: Number(e.target.value) } }))
            }
          />
        </label>
      </section>

      <section>
        <h2>Kumiko inserts</h2>
        <label className="checkbox-field">
          <input
            type="checkbox"
            checked={params.showInserts}
            onChange={(e) => setParams((p) => ({ ...p, showInserts: e.target.checked }))}
          />
          Show kumiko inserts
        </label>
      </section>

      <section>
        <h2>Sun glow</h2>
        <ColorField
          label="Glow color"
          value={params.sunGlow.color}
          onChange={(hex) => setParams((p) => ({ ...p, sunGlow: { ...p.sunGlow, color: hex } }))}
        />
        <label className="number-field">
          Intensity ({Math.round(params.sunGlow.intensity * 100)}%)
          <input
            type="range"
            min={0}
            max={1.5}
            step={0.05}
            value={params.sunGlow.intensity}
            onChange={(e) =>
              setParams((p) => ({ ...p, sunGlow: { ...p.sunGlow, intensity: Number(e.target.value) } }))
            }
          />
        </label>
      </section>

      <section>
        <h2>Regions</h2>
        {REGIONS.map((region) => (
          <RegionControls key={region} region={region} params={params} onChange={updateRegion} />
        ))}
      </section>
    </div>
  );
}
