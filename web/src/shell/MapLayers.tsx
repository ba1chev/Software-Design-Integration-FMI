import { useState } from "react";

import type { OutageKind } from "../api/types";
import { KIND_COLORS, KIND_LABELS, NETWORK_COLOR, OVERDUE_COLOR, PLAN_COLORS } from "../labels";
import type { LayerGroup } from "../map/mapLayers";
import Icon from "../ui/Icon";

const LAYERS: { group: LayerGroup; label: string; swatch: string }[] = [
  { group: "outages", label: "Прекъсвания", swatch: "radial-gradient(circle, #ff4d8d 30%, rgb(255 77 141 / 0.2) 70%)" },
  { group: "risk", label: "Риск от аварии", swatch: "linear-gradient(90deg, #ffb547, #ff4d8d, #ff2e63)" },
  { group: "network", label: "Топлопреносна мрежа", swatch: NETWORK_COLOR },
  { group: "districts", label: "Райони", swatch: "#2a3a63" },
  { group: "plan", label: "План за подмяна", swatch: PLAN_COLORS.recommended }
];

const KINDS: OutageKind[] = ["accident", "no_heat_supply_zone", "disrupted_heat_supply_zone", "repairs"];

interface MapLayersProps {
  visible: Record<LayerGroup, boolean>;
  onToggle: (group: LayerGroup) => void;
}

// The layers of the map as switches, with the key
// to the colours of whatever is shown.
export default function MapLayers({ visible, onToggle }: MapLayersProps) {
  const [open, setOpen] = useState(true);

  return (
    <div className="glass absolute top-[92px] left-[104px] z-10 w-60 rounded-2xl p-2 text-xs">
      <button
        type="button"
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        className="flex w-full items-center gap-2 rounded-xl px-2 py-1.5 text-dim hover:text-ink"
      >
        <Icon name="layers" size={16} />
        <span className="flex-1 text-left text-[11px] font-medium tracking-[0.18em] uppercase">Слоеве</span>
        <span className={`transition ${open ? "rotate-180" : ""}`}>▾</span>
      </button>

      {open && (
        <div className="animate-rise">
          {LAYERS.map((layer) => (
            <button
              key={layer.group}
              type="button"
              role="switch"
              aria-checked={visible[layer.group]}
              onClick={() => onToggle(layer.group)}
              className="flex w-full items-center gap-2.5 rounded-xl px-2 py-1.5 text-left transition hover:bg-white/5"
            >
              <span className="h-2.5 w-4 shrink-0 rounded-full" style={{ background: layer.swatch }} />
              <span className={`flex-1 ${visible[layer.group] ? "text-ink" : "text-dim"}`}>{layer.label}</span>
              <span
                className={`relative h-4 w-7 rounded-full transition ${visible[layer.group] ? "bg-amber" : "bg-white/10"}`}
              >
                <span
                  className={`absolute top-0.5 size-3 rounded-full bg-night transition-all ${
                    visible[layer.group] ? "left-3.5" : "left-0.5 bg-white/40"
                  }`}
                />
              </span>
            </button>
          ))}

          {visible.outages && (
            <div className="mt-1 grid grid-cols-2 gap-x-2 gap-y-1 border-t border-white/5 px-2 pt-2 pb-1 text-[11px] text-mist">
              {KINDS.map((kind) => (
                <span key={kind} className="flex items-center gap-1.5">
                  <span className="glow-dot size-2 shrink-0 rounded-full" style={{ backgroundColor: KIND_COLORS[kind], color: KIND_COLORS[kind] }} />
                  {kind === "no_heat_supply_zone" ? "Без топлоподаване" : kind === "disrupted_heat_supply_zone" ? "Нарушено" : KIND_LABELS[kind]}
                </span>
              ))}
              <span className="flex items-center gap-1.5">
                <span className="h-0 w-3 border-t-2 border-dashed" style={{ borderColor: OVERDUE_COLOR }} />
                Просрочено
              </span>
            </div>
          )}
          {visible.risk && (
            <div className="border-t border-white/5 px-2 pt-2 pb-1 text-[11px] text-mist">
              Риск (перцентил на клетката)
              <div className="mt-1 h-1.5 rounded-full bg-linear-to-r from-amber via-neon to-[#ff2e63]" />
              <div className="flex justify-between text-[10px] text-faint">
                <span>50</span>
                <span>80</span>
                <span>100</span>
              </div>
            </div>
          )}
          {visible.plan && (
            <div className="space-y-1 border-t border-white/5 px-2 pt-2 pb-1 text-[11px] text-mist">
              <span className="flex items-center gap-1.5">
                <span className="h-1 w-3 rounded-full" style={{ backgroundColor: PLAN_COLORS.recommended }} />
                Препоръка за подмяна
              </span>
              <span className="flex items-center gap-1.5">
                <span className="h-0 w-3 border-t-2 border-dashed" style={{ borderColor: PLAN_COLORS.age }} />
                Подмяна само по възраст
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
