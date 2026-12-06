import { useState, type ReactNode } from "react";

import { api, downloadScenario } from "../api/client";
import type { PlanEstimate, PlanRecommendation, PlanScenario } from "../api/types";
import { formatCompact, formatNumber, formatPercent } from "../format";
import { useQuery } from "../hooks/useQuery";
import Eyebrow from "../ui/Eyebrow";
import Segmented from "../ui/Segmented";
import ExportLink from "./ExportLink";

const HORIZONS = [7, 30, 90];

export default function ScenarioCard({ recommendation }: { recommendation: PlanRecommendation | null }) {
  const [replace, setReplace] = useState(true);
  const [cold, setCold] = useState(false);
  const [temperature, setTemperature] = useState(-10);
  const [horizon, setHorizon] = useState(7);

  const replaced = replace && recommendation ? recommendation.recommended.map((piece) => piece.id) : [];
  const scenario: PlanScenario = {
    replaced,
    temperature: cold ? temperature : null,
    horizon_days: horizon
  };
  const simulation = useQuery(() => api.simulate(scenario), JSON.stringify(scenario));
  const result = simulation.data;

  return (
    <section className="space-y-3">
      <div className="flex items-center justify-between">
        <Eyebrow>What-if сценарий</Eyebrow>
        {result && <ExportLink onClick={() => void downloadScenario(scenario)}>CSV</ExportLink>}
      </div>

      <div className="space-y-2 text-sm">
        <Toggle checked={replace} onChange={setReplace}>
          Подмяна по препоръката
          <span className="text-xs text-faint">{formatNumber(recommendation?.recommended_km ?? 0)} км</span>
        </Toggle>
        <Toggle checked={cold} onChange={setCold}>
          Застудяване до
          <span className="font-mono text-cyan">{temperature} °C</span>
          <span className="text-xs text-faint">средна дневна</span>
        </Toggle>
        {cold && (
          <input
            type="range"
            min={-25}
            max={5}
            value={temperature}
            onChange={(event) => setTemperature(Number(event.target.value))}
            className="w-full accent-cyan!"
            aria-label="Температура"
          />
        )}
        <div className="flex items-center justify-between gap-2 pt-1">
          <span className="text-mist">Хоризонт</span>
          <Segmented
            label="Хоризонт"
            options={HORIZONS.map((days) => ({ value: days, label: `${days} дни` }))}
            value={horizon}
            onChange={setHorizon}
          />
        </div>
      </div>

      {result ? (
        <div className={`grid grid-cols-2 gap-2.5 transition ${simulation.loading ? "opacity-60" : ""}`}>
          <Outcome
            label={`Аварии за ${horizon} дни`}
            base={result.base.accidents}
            value={result.result.accidents}
            format={formatNumber}
          />
          <Outcome label="К1, жители-часове" base={result.base.k1} value={result.result.k1} format={formatCompact} />
        </div>
      ) : (
        <div className="tile h-24 animate-pulse" />
      )}

      {result && (
        <p className="text-[11px] leading-snug text-faint">
          Монте Карло, 2000 повторения; в скоби е интервалът 10–90 %. Честота{" "}
          {result.impact.accidents_per_day.toFixed(1).replace(".", ",")} аварии/ден (последните 90 дни), авария
          засяга ~{formatNumber(result.impact.residents_per_accident)} жители за ~{result.impact.hours_per_accident} ч
          (медиани), подмяната маха до {formatPercent(result.impact.trunk_share)} от риска на клетката (аварии до
          100 м от магистрала).{" "}
          <span className="text-amber/80">
            Ефектът на студа (+5 % на градус под 0 °C, ×{result.cold_multiplier.toFixed(2).replace(".", ",")}) е допускане
            до калибриране с живите данни.
          </span>
        </p>
      )}
    </section>
  );
}

function Toggle({ checked, onChange, children }: { checked: boolean; onChange: (value: boolean) => void; children: ReactNode }) {
  return (
    <label className="flex cursor-pointer items-center gap-2.5">
      <input type="checkbox" checked={checked} onChange={(event) => onChange(event.target.checked)} className="peer sr-only" />
      <span
        className={`relative h-4 w-7 shrink-0 rounded-full transition peer-focus-visible:ring-2 peer-focus-visible:ring-cyan ${
          checked ? "bg-amber" : "bg-white/10"
        }`}
      >
        <span
          className={`absolute top-0.5 size-3 rounded-full transition-all ${checked ? "left-3.5 bg-night" : "left-0.5 bg-white/40"}`}
        />
      </span>
      {children}
    </label>
  );
}

interface OutcomeProps {
  label: string;
  base: PlanEstimate;
  value: PlanEstimate;
  format: (value: number) => string;
}

// The scenario against the base, with the change in
// green when it helps and pink when it hurts.
function Outcome({ label, base, value, format }: OutcomeProps) {
  const change = base.mean > 0 ? value.mean / base.mean - 1 : 0;
  const tone = change < -0.005 ? "text-mint" : change > 0.005 ? "text-neon" : "text-dim";
  return (
    <div className="tile p-3.5">
      <div className="text-xs text-mist">{label}</div>
      <div className="mt-1.5 flex items-baseline gap-2">
        <span className="font-display text-xl font-semibold">{format(Math.round(value.mean))}</span>
        <span className={`whitespace-nowrap text-xs font-medium ${tone}`}>
          {change > 0 ? "+" : ""}
          {formatPercent(change)}
        </span>
      </div>
      <div className="mt-0.5 font-mono text-[10px] text-faint">
        ({format(Math.round(value.low))}–{format(Math.round(value.high))})
      </div>
      <div className="mt-1.5 text-[11px] text-dim">
        база {format(Math.round(base.mean))}{" "}
        <span className="font-mono text-faint">
          ({format(Math.round(base.low))}–{format(Math.round(base.high))})
        </span>
      </div>
    </div>
  );
}
