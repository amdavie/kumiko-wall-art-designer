import type { DesignParams } from "../types";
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
  const insertThicknessW = inchesToUnits(params.insertThicknessIn);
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
${insertPolysToSvgGroup(inserts, insertThicknessW)}
</g>
<g fill="none" stroke="${params.lattice.color}" stroke-width="${latticeW}" stroke-linejoin="round">
${latticePolys}
</g>
</g>
</g>
</svg>`;
}
