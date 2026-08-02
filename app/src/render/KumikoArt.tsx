import { forwardRef, useMemo } from "react";
import type { DesignParams } from "../types";
import { inchesToUnits, cellPointsAttr } from "./geometry";
import { grid, computeBaseFillPolys, computeInsertPolys } from "./build";

interface Props {
  params: DesignParams;
  /** width of the rendered SVG element in CSS pixels; the drawing itself is vector */
  displayWidth?: number;
}

export const KumikoArt = forwardRef<SVGSVGElement, Props>(function KumikoArt(
  { params, displayWidth },
  ref
) {
  const frameW = inchesToUnits(params.frame.widthIn);
  const latticeW = inchesToUnits(params.lattice.widthIn);
  const insertThicknessW = inchesToUnits(params.insertThicknessIn);
  const { contentWidth, contentHeight } = grid.meta;
  const totalWidth = contentWidth + 2 * frameW;
  const totalHeight = contentHeight + 2 * frameW;

  const baseFillPolys = useMemo(
    () => computeBaseFillPolys(params),
    [params.regions, params.sunGlow]
  );
  const insertPolys = useMemo(
    () => (params.showInserts ? computeInsertPolys(params) : []),
    [params.regions, params.showInserts]
  );

  return (
    <svg
      ref={ref}
      viewBox={`0 0 ${totalWidth} ${totalHeight}`}
      width={displayWidth}
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect x={0} y={0} width={totalWidth} height={totalHeight} fill={params.frame.color} />
      <g transform={`translate(${frameW}, ${frameW})`}>
        <clipPath id="content-clip">
          <rect x={0} y={0} width={contentWidth} height={contentHeight} />
        </clipPath>
        <g clipPath="url(#content-clip)">
          <g shapeRendering="crispEdges">
            {baseFillPolys.map((p) => (
              <polygon key={p.key} points={p.points} fill={p.fill} />
            ))}
          </g>
          <g strokeLinejoin="round">
            {insertPolys.map((p) => (
              <polygon key={p.key} points={p.points} fill={p.fill} stroke={p.fill} strokeWidth={insertThicknessW} />
            ))}
          </g>
          <g fill="none" stroke={params.lattice.color} strokeWidth={latticeW} strokeLinejoin="round">
            {grid.cells.map((cell) => (
              <polygon key={`lat:${cell.col}:${cell.row}`} points={cellPointsAttr(cell)} />
            ))}
          </g>
        </g>
      </g>
    </svg>
  );
});
