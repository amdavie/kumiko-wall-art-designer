import { useEffect, useRef, useState } from "react";
import { filamentCategories, findFilamentByHex } from "../filamentColors";

interface Props {
  label: string;
  value: string;
  onChange: (hex: string) => void;
}

export function FilamentColorField({ label, value, onChange }: Props) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const match = findFilamentByHex(value);

  useEffect(() => {
    if (!open) return;
    function onDocClick(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, [open]);

  return (
    <div className="color-field filament-field" ref={ref}>
      <span className="color-field-label">{label}</span>
      <button
        type="button"
        className="color-swatch"
        style={{ background: value }}
        onClick={() => setOpen((o) => !o)}
        aria-label={`${label} color swatch`}
        title={match ? match.name : value}
      />
      <span className="filament-name" title={match ? match.name : "Not a catalog color"}>
        {match ? match.name : value}
      </span>
      {open && (
        <div className="color-popover filament-popover">
          {filamentCategories.map((cat) => (
            <div className="filament-category" key={cat.name}>
              <div className="filament-category-name">{cat.name}</div>
              <div className="filament-swatch-grid">
                {cat.colors.map((c) => (
                  <button
                    key={c.hex}
                    type="button"
                    className={`filament-swatch${c.hex.toUpperCase() === value.toUpperCase() ? " selected" : ""}`}
                    style={{ background: c.hex }}
                    title={c.name}
                    onClick={() => {
                      onChange(c.hex);
                      setOpen(false);
                    }}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
