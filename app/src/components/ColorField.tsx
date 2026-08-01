import { useEffect, useRef, useState } from "react";
import { HexColorPicker } from "react-colorful";

interface Props {
  label: string;
  value: string;
  onChange: (hex: string) => void;
}

export function ColorField({ label, value, onChange }: Props) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    function onDocClick(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, [open]);

  return (
    <div className="color-field" ref={ref}>
      <span className="color-field-label">{label}</span>
      <button
        type="button"
        className="color-swatch"
        style={{ background: value }}
        onClick={() => setOpen((o) => !o)}
        aria-label={`${label} color swatch`}
      />
      <input
        className="color-hex-input"
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        spellCheck={false}
      />
      {open && (
        <div className="color-popover">
          <HexColorPicker color={value} onChange={onChange} />
        </div>
      )}
    </div>
  );
}
