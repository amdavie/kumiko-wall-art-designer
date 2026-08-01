import { useState } from "react";
import JSZip from "jszip";
import type { DesignParams } from "../types";
import { REGIONS } from "../types";
import { buildFullSvg, buildRegionInsertSvg, buildRegionPaintSvg } from "../render/svgBuilder";
import { downloadSvg, downloadPng } from "../render/download";

interface Props {
  params: DesignParams;
}

const PNG_SCALES = [1, 2, 3, 4];

async function downloadZip(filename: string, files: Record<string, string>) {
  const zip = new JSZip();
  for (const [name, content] of Object.entries(files)) {
    zip.file(name, content);
  }
  const blob = await zip.generateAsync({ type: "blob" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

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

  async function handleRegionInserts() {
    setBusy("inserts");
    try {
      const files: Record<string, string> = {};
      for (const region of REGIONS) {
        files[`kumiko-inserts-${region}.svg`] = buildRegionInsertSvg(params, region);
      }
      await downloadZip("kumiko-inserts-by-region.zip", files);
    } finally {
      setBusy(null);
    }
  }

  async function handleRegionPaint() {
    setBusy("paint");
    try {
      const files: Record<string, string> = {};
      for (const region of REGIONS) {
        files[`paint-triangles-${region}.svg`] = buildRegionPaintSvg(params, region);
      }
      await downloadZip("paint-layout-by-region.zip", files);
    } finally {
      setBusy(null);
    }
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
      <button type="button" onClick={handleRegionInserts} disabled={busy !== null}>
        Download kumiko inserts (.zip, one SVG per region)
      </button>
      <button type="button" onClick={handleRegionPaint} disabled={busy !== null}>
        Download paint layout (.zip, one SVG per region)
      </button>
    </div>
  );
}
