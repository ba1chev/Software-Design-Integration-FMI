import type { OutageKind } from "../api/types";
import { KIND_COLORS, KIND_LABELS, PLAN_COLORS } from "../labels";

const ORDER: OutageKind[] = ["accident", "no_heat_supply_zone", "disrupted_heat_supply_zone", "repairs"];

export default function Legend({ risk, plan }: { risk: boolean; plan: boolean }) {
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
      {plan && (
        <div className="mt-1 border-t border-slate-100 pt-1.5">
          <div className="flex items-center gap-2 py-0.5">
            <span className="h-1 w-3 rounded-full" style={{ backgroundColor: PLAN_COLORS.recommended }} />
            Препоръка за подмяна
          </div>
          <div className="flex items-center gap-2 py-0.5">
            <span className="h-0 w-3 border-t-2 border-dashed" style={{ borderColor: PLAN_COLORS.age }} />
            Подмяна само по възраст
          </div>
        </div>
      )}
      {risk && (
        <div className="mt-1 border-t border-slate-100 pt-1.5">
          <div className="mb-1">Риск от авария (перцентил)</div>
          <div className="h-2 w-36 rounded-full bg-gradient-to-r from-yellow-100 via-orange-400 to-red-900" />
          <div className="flex w-36 justify-between text-[10px] text-slate-500">
            <span>50</span>
            <span>80</span>
            <span>100</span>
          </div>
        </div>
      )}
    </div>
  );
}
