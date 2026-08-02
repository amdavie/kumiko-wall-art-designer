import type { DesignParams, Region } from "../types";
import { REGION_LABELS } from "../types";
import { ColorField } from "./ColorField";
import { FilamentColorField } from "./FilamentColorField";

interface Props {
  region: Region;
  params: DesignParams;
  onChange: (region: Region, patch: Partial<DesignParams["regions"][Region]>) => void;
  setParams: (updater: (prev: DesignParams) => DesignParams) => void;
}

function stopLabel(index: number, total: number, t: number): string {
  if (total === 2) return index === 0 ? "Gradient top" : "Gradient bottom";
  return `Gradient @ ${Math.round(t * 100)}%`;
}

export function RegionControls({ region, params, onChange, setParams }: Props) {
  const rp = params.regions[region];

  function setStopColor(index: number, color: string) {
    const stops = rp.gradientStops.map((s, i) => (i === index ? { ...s, color } : s));
    onChange(region, { gradientStops: stops });
  }

  return (
    <fieldset className="region-fieldset">
      <legend>{REGION_LABELS[region]}</legend>
      {rp.gradientStops.map((stop, i) => (
        <ColorField
          key={stop.t}
          label={stopLabel(i, rp.gradientStops.length, stop.t)}
          value={stop.color}
          onChange={(hex) => setStopColor(i, hex)}
        />
      ))}
      <FilamentColorField
        label="Kumiko insert color"
        value={rp.insertColor}
        onChange={(hex) => onChange(region, { insertColor: hex })}
      />
      {region === "desert" && rp.accentInsertColor && (
        <FilamentColorField
          label="Kumiko accent insert color"
          value={rp.accentInsertColor}
          onChange={(hex) => onChange(region, { accentInsertColor: hex })}
        />
      )}
      <label className="number-field">
        Color steps ({rp.colorSteps})
        <input
          type="range"
          min={1}
          max={10}
          step={1}
          value={rp.colorSteps}
          onChange={(e) => onChange(region, { colorSteps: Number(e.target.value) })}
        />
      </label>
      <label className="number-field">
        Dithering ({Math.round(rp.ditherAmount * 100)}%)
        <input
          type="range"
          min={0}
          max={1}
          step={0.05}
          value={rp.ditherAmount}
          onChange={(e) => onChange(region, { ditherAmount: Number(e.target.value) })}
        />
      </label>
      {region === "sky" && (
        <>
          <hr className="region-separator" />
          <h3 className="region-subsection-title">Sun glow</h3>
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
          <label className="number-field">
            Glow steps ({params.sunGlow.steps})
            <input
              type="range"
              min={1}
              max={10}
              step={1}
              value={params.sunGlow.steps}
              onChange={(e) =>
                setParams((p) => ({ ...p, sunGlow: { ...p.sunGlow, steps: Number(e.target.value) } }))
              }
            />
          </label>
        </>
      )}
    </fieldset>
  );
}
