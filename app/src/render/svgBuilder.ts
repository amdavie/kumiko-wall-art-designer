import type { DesignParams, Region } from "../types";
import { inchesToUnits, cellPointsAttr } from "./geometry";
import { grid, computeBaseFillPolys, computeInsertPolys } from "./build";

const SVG_HEADER = 'xmlns="http://www.w3.org/2000/svg"';

function polysToSvgGroup(
  polys: { key: string; points: string; fill: string }[],
  extra = ""
): string {
  return polys.map((p) => `<polygon points="${p.points}" fill="${p.fill}" ${extra}/>`).join("\n");
}

function insertPolysToSvgGroup(
  polys: { key: string; points: string; fill: string }[],
  strokeWidth: number
): string {
  return polys
    .map((p) => `<polygon points="${p.points}" fill="${p.fill}" stroke="${p.fill}" stroke-width="${strokeWidth}"/>`)
    .join("\n");
}

/** Full composite artwork, matching the live preview exactly. */
export function buildFullSvg(params: DesignParams): string {
  const frameW = inchesToUnits(params.frame.widthIn);
  const latticeW = inchesToUnits(params.lattice.widthIn);
  const { contentWidth, contentHeight } = grid.meta;
  const totalWidth = contentWidth + 2 * frameW;
  const totalHeight = contentHeight + 2 * frameW;

  const baseFill = computeBaseFillPolys(params);
  const inserts = params.showInserts ? computeInsertPolys(params) : [];
  const latticePolys = grid.cells
    .map((c) => `<polygon points="${cellPointsAttr(c)}"/>`)
    .join("\n");

  return `<svg ${SVG_HEADER} viewBox="0 0 ${totalWidth} ${totalHeight}" width="${totalWidth}" height="${totalHeight}">
<rect x="0" y="0" width="${totalWidth}" height="${totalHeight}" fill="${params.frame.color}"/>
<g transform="translate(${frameW}, ${frameW})">
<clipPath id="content-clip"><rect x="0" y="0" width="${contentWidth}" height="${contentHeight}"/></clipPath>
<g clip-path="url(#content-clip)">
<g shape-rendering="crispEdges">
${polysToSvgGroup(baseFill)}
</g>
<g stroke-linejoin="round">
${insertPolysToSvgGroup(inserts, latticeW * 0.5)}
</g>
<g fill="none" stroke="${params.lattice.color}" stroke-width="${latticeW}" stroke-linejoin="round">
${latticePolys}
</g>
</g>
</g>
</svg>`;
}

/** Kumiko insert pieces for a single region only (for multi-color 3D printing, one file per filament). */
export function buildRegionInsertSvg(params: DesignParams, region: Region): string {
  const { contentWidth, contentHeight } = grid.meta;
  const inserts = computeInsertPolys(params, region);
  const outlines = grid.cells
    .filter((c) => c.region === region)
    .map((c) => `<polygon points="${cellPointsAttr(c)}" fill="none" stroke="#cccccc" stroke-width="1"/>`)
    .join("\n");
  return `<svg ${SVG_HEADER} viewBox="0 0 ${contentWidth} ${contentHeight}" width="${contentWidth}" height="${contentHeight}">
<g>
${outlines}
</g>
<g stroke-linejoin="round">
${insertPolysToSvgGroup(inserts, 1)}
</g>
</svg>`;
}

/** Base-fill (paint) triangles for a single region only, for batching wood-triangle painting. */
export function buildRegionPaintSvg(params: DesignParams, region: Region): string {
  const { contentWidth, contentHeight } = grid.meta;
  const fills = computeBaseFillPolys(params, region);
  return `<svg ${SVG_HEADER} viewBox="0 0 ${contentWidth} ${contentHeight}" width="${contentWidth}" height="${contentHeight}">
<g shape-rendering="crispEdges" stroke="#00000022" stroke-width="1">
${polysToSvgGroup(fills)}
</g>
</svg>`;
}
