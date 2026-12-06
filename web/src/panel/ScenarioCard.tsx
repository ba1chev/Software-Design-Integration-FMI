import { useState } from "react";

import { api, downloadScenario } from "../api/client";
import type { PlanEstimate, PlanRecommendation, PlanScenario } from "../api/types";
import { formatCompact, formatNumber, formatPercent } from "../format";
import { useQuery } from "../hooks/useQuery";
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
    <section className="space-y-3 px-4 py-3">
      <div className="flex items-center justify-between">
        <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-500">What-if сценарий</h2>
        {result && <ExportLink onClick={() => void downloadScenario(scenario)}>CSV</ExportLink>}
      </div>

      <div className="space-y-2 text-sm">
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={replace}
            onChange={(event) => setReplace(event.target.checked)}
            className="accent-violet-600"
          />
          Подмяна по препоръката
          <span className="text-xs text-slate-400">{formatNumber(recommendation?.recommended_km ?? 0)} км</span>
        </label>
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={cold}
            onChange={(event) => setCold(event.target.checked)}
            className="accent-sky-600"
          />
          Застудяване до
          <span className="font-medium tabular-nums">{temperature} °C</span>
          <span className="text-xs text-slate-400">средна дневна</span>
        </label>
        {cold && (
          <input
            type="range"
            min={-25}
            max={5}
            value={temperature}
            onChange={(event) => setTemperature(Number(event.target.value))}
            className="w-full accent-sky-600"
            aria-label="Температура"
          />
        )}
        <div className="flex items-center gap-2">
          <span>Хоризонт</span>
          <div className="flex rounded-lg bg-slate-100 p-0.5">
            {HORIZONS.map((days) => (
              <button
                key={days}
                type="button"
                onClick={() => setHorizon(days)}
                aria-pressed={horizon === days}
                className={`rounded-md px-2.5 py-0.5 text-xs font-medium ${
                  horizon === days ? "bg-white text-slate-900 shadow-sm" : "text-slate-500"
                }`}
              >
                {days} дни
              </button>
            ))}
          </div>
        </div>
      </div>

      {result ? (
        <div className={`overflow-hidden rounded-xl ring-1 ring-slate-200/70 ${simulation.loading ? "opacity-60" : ""}`}>
          <table className="w-full text-sm tabular-nums">
            <thead className="bg-slate-50 text-[11px] uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-3 py-1.5 text-left font-medium">за {horizon} дни</th>
                <th className="px-2 py-1.5 text-right font-medium">База</th>
                <th className="px-3 py-1.5 text-right font-medium">Сценарий</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              <Row label="Аварии" base={result.base.accidents} value={result.result.accidents} format={formatNumber} />
              <Row label="К1, жит.-часове" base={result.base.k1} value={result.result.k1} format={formatCompact} />
            </tbody>
          </table>
        </div>
      ) : (
        <div className="h-24 animate-pulse rounded-xl bg-slate-100" />
      )}

      {result && (
        <p className="text-[11px] leading-snug text-slate-500">
          Монте Карло, 2000 повторения; в скоби е интервалът 10–90 %. Честота{" "}
          {result.impact.accidents_per_day.toFixed(1).replace(".", ",")} аварии/ден (последните 90 дни), авария
          засяга ~{formatNumber(result.impact.residents_per_accident)} жители за ~{result.impact.hours_per_accident} ч
          (медиани), подмяната маха до {formatPercent(result.impact.trunk_share)} от риска на клетката (аварии до
          100 м от магистрала).{" "}
          <span className="text-amber-700">
            Ефектът на студа (+5 % на градус под 0 °C, ×{result.cold_multiplier.toFixed(2).replace(".", ",")}) е допускане
            до калибриране с живите данни.
          </span>
        </p>
      )}
    </section>
  );
}

interface RowProps {
  label: string;
  base: PlanEstimate;
  value: PlanEstimate;
  format: (value: number) => string;
}

function Row({ label, base, value, format }: RowProps) {
  const change = base.mean > 0 ? value.mean / base.mean - 1 : 0;
  const tone = change < -0.005 ? "text-emerald-700" : change > 0.005 ? "text-red-700" : "text-slate-400";
  return (
    <tr>
      <td className="px-3 py-2 text-slate-700">{label}</td>
      <td className="whitespace-nowrap px-2 py-2 text-right">
        <div>{format(Math.round(base.mean))}</div>
        <div className="text-[10px] text-slate-400">
          ({format(Math.round(base.low))}–{format(Math.round(base.high))})
        </div>
      </td>
      <td className="whitespace-nowrap px-3 py-2 text-right">
        <div className="font-semibold text-slate-900">
          {format(Math.round(value.mean))}{" "}
          <span className={`text-xs font-medium ${tone}`}>
            {change > 0 ? "+" : ""}
            {formatPercent(change)}
          </span>
        </div>
        <div className="text-[10px] text-slate-400">
          ({format(Math.round(value.low))}–{format(Math.round(value.high))})
        </div>
      </td>
    </tr>
  );
}
