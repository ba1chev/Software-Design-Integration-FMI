import type { OutageKind } from "../api/types";
import { KIND_COLORS, KIND_LABELS } from "../labels";

const ORDER: OutageKind[] = ["accident", "no_heat_supply_zone", "disrupted_heat_supply_zone", "repairs"];

export default function Legend() {
  return (
    <div className="pointer-events-auto rounded-xl bg-white/95 px-3 py-2 text-xs shadow-md ring-1 ring-slate-200 backdrop-blur">
      {ORDER.map((kind) => (
        <div key={kind} className="flex items-center gap-2 py-0.5">
          <span className="size-3 rounded-sm" style={{ backgroundColor: KIND_COLORS[kind], opacity: 0.8 }} />
          {KIND_LABELS[kind]}
        </div>
      ))}
      <div className="flex items-center gap-2 py-0.5">
        <span className="h-0 w-3 border-t-2 border-dashed border-violet-600" />
        Просрочено
      </div>
      <div className="flex items-center gap-2 py-0.5">
        <span className="h-0.5 w-3 bg-cyan-700" />
        Топлопровод
      </div>
    </div>
  );
}
