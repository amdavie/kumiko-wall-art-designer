import type { DesignParams, Region } from "../types";
import { REGION_LABELS } from "../types";
import { ColorField } from "./ColorField";
import { FilamentColorField } from "./FilamentColorField";

interface Props {
  region: Region;
  params: DesignParams;
  onChange: (region: Region, patch: Partial<DesignParams["regions"][Region]>) => void;
}

function stopLabel(index: number, total: number, t: number): string {
  if (total === 2) return index === 0 ? "Gradient top" : "Gradient bottom";
  return `Gradient @ ${Math.round(t * 100)}%`;
}

export function RegionControls({ region, params, onChange }: Props) {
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
      <label className="number-field">
        Dithering ({Math.round(rp.ditherAmount * 100)}%)
        <input
          type="range"
          min={0}
          max={0.3}
          step={0.01}
          value={rp.ditherAmount}
          onChange={(e) => onChange(region, { ditherAmount: Number(e.target.value) })}
        />
      </label>
    </fieldset>
  );
}
