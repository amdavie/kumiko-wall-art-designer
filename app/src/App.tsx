import { useRef, useState } from "react";
import { KumikoArt } from "./render/KumikoArt";
import { ControlsPanel } from "./components/ControlsPanel";
import { ExportPanel } from "./components/ExportPanel";
import { ImportPanel } from "./components/ImportPanel";
import { PresetControls } from "./components/PresetControls";
import { defaultParams } from "./defaultParams";
import type { DesignParams } from "./types";
import "./index.css";

function App() {
  const [params, setParams] = useState<DesignParams>(defaultParams);
  const svgRef = useRef<SVGSVGElement>(null);

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>Kumiko Wall Art Designer</h1>
        <PresetControls params={params} setParams={setParams} />
      </header>
      <div className="app-body">
        <aside className="sidebar">
          <ControlsPanel params={params} setParams={setParams} />
          <ExportPanel params={params} />
          <ImportPanel setParams={setParams} />
        </aside>
        <main className="preview-pane">
          <KumikoArt ref={svgRef} params={params} />
        </main>
      </div>
    </div>
  );
}

export default App;
