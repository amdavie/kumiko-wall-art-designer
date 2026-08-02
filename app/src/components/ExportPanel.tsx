import { useState } from "react";
import type { DesignParams } from "../types";
import { buildFullSvg } from "../render/svgBuilder";
import { buildPartsListMarkdown } from "../render/partsList";
import { downloadSvg, downloadPng, downloadJson, downloadText } from "../render/download";

interface Props {
  params: DesignParams;
}

const PNG_SCALES = [1, 2, 3, 4];

export function ExportPanel({ params }: Props) {
  const [busy, setBusy] = useState<string | null>(null);

  const [pngScale, setPngScale] = useState(2);

  async function handleFullPng() {
    setBusy("png");
    try {
      const svg = buildFullSvg(params);
      await downloadPng("kumiko-panel.png", svg, pngScale);
    } catch (e) {
      console.error("PNG export failed", e);
    } finally {
      setBusy(null);
    }
  }

  function handleFullSvg() {
    downloadSvg("kumiko-panel.svg", buildFullSvg(params));
  }

  function handleSettings() {
    downloadJson("kumiko-settings.json", params);
  }

  function handlePartsList() {
    downloadText("kumiko-parts-list.md", buildPartsListMarkdown(params), "text/markdown");
  }

  return (
    <div className="export-panel">
      <h2>Export</h2>
      <label className="number-field">
        PNG resolution
        <select value={pngScale} onChange={(e) => setPngScale(Number(e.target.value))}>
          {PNG_SCALES.map((s) => (
            <option key={s} value={s}>
              {s}x
            </option>
          ))}
        </select>
      </label>
      <button type="button" onClick={handleFullPng} disabled={busy !== null}>
        Download PNG (high-res)
      </button>
      <button type="button" onClick={handleFullSvg} disabled={busy !== null}>
        Download SVG (vector)
      </button>
      <button type="button" onClick={handleSettings} disabled={busy !== null}>
        Download settings (.json)
      </button>
      <button type="button" onClick={handlePartsList} disabled={busy !== null}>
        Download parts list (.md)
      </button>
    </div>
  );
}
