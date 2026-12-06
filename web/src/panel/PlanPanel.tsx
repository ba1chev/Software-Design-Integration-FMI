import type { ModelRun, PlanBacktest, PlanRecommendation } from "../api/types";
import { formatCompact, formatNumber, formatPercent } from "../format";
import { FEATURE_LABELS, PIPE_LABELS, PLAN_COLORS } from "../labels";
import { exports } from "../api/client";
import ExportLink from "./ExportLink";
import RepairWindows from "./RepairWindows";
import ScenarioCard from "./ScenarioCard";

interface PlanPanelProps {
  budgetKm: number;
  onBudget: (km: number) => void;
  recommendation: PlanRecommendation | null;
  loading: boolean;
  models: ModelRun[] | null;
  districts: string[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}

const MAX_BUDGET_KM = 30;

export default function PlanPanel(props: PlanPanelProps) {
  const { budgetKm, onBudget, recommendation, loading, models, districts, selectedId, onSelect } = props;
  const run = models?.find((item) => item.model === "plan");
  const backtest = run?.metrics.budgets as Record<string, PlanBacktest> | undefined;
  const cutoff = run?.metrics.cutoff?.split("-").reverse().slice(0, 2).join(".");

  return (
    <div className="divide-y divide-slate-100">
      <section className="space-y-3 px-4 py-3">
        <div>
          <div className="flex items-baseline justify-between">
            <label htmlFor="budget" className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Бюджет за подмяна
            </label>
            <span className="text-sm font-semibold tabular-nums text-slate-900">{budgetKm} км</span>
          </div>
          <input
            id="budget"
            type="range"
            min={1}
            max={MAX_BUDGET_KM}
            value={budgetKm}
            onChange={(event) => onBudget(Number(event.target.value))}
            className="mt-2 w-full accent-violet-600"
          />
          <div className="flex justify-between text-[10px] text-slate-400">
            <span>1 км</span>
            <span>от ~200 км магистрални тръби</span>
            <span>{MAX_BUDGET_KM} км</span>
          </div>
        </div>

        {recommendation ? (
          <Comparison recommendation={recommendation} loading={loading} />
        ) : (
          <div className="h-28 animate-pulse rounded-xl bg-slate-100" />
        )}
        {backtest && cutoff && <Backtest backtest={backtest} cutoff={cutoff} />}
      </section>

      <ScenarioCard recommendation={recommendation} />

      <RepairWindows districts={districts} />

      {recommendation && (
        <section className="py-3">
          <div className="flex items-baseline justify-between px-4 pb-1">
            <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Препоръчани участъци
            </h2>
            <span className="flex items-center gap-2 text-xs text-slate-400">
              <ExportLink href={exports.recommendations(budgetKm)}>CSV</ExportLink>
              жители-часове / год.
            </span>
          </div>
          <ol>
            {recommendation.recommended.map((piece, index) => {
              const factor = piece.factors[0];
              const selected = piece.id === selectedId;
              return (
                <li key={piece.id}>
                  <button
                    type="button"
                    onClick={() => onSelect(piece.id)}
                    className={`flex w-full items-start gap-3 px-4 py-2 text-left transition ${
                      selected ? "bg-violet-50" : "hover:bg-slate-50"
                    }`}
                  >
                    <span className="mt-0.5 w-5 text-right text-xs font-semibold tabular-nums text-violet-700">
                      {index + 1}
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block text-sm text-slate-800">
                        {formatNumber(piece.length_m)} м {PIPE_LABELS[piece.kind]}
                        <span className="text-slate-400"> · риск P{Math.round(piece.percentile)}</span>
                      </span>
                      <span className="block truncate text-xs text-slate-500">
                        {piece.district ? `${piece.district} · ` : ""}
                        {factor ? FEATURE_LABELS[factor.feature]?.label ?? factor.feature : "—"}
                        {piece.built_year ? ` · сгради от ${Math.round(piece.built_year)} г.` : ""}
                      </span>
                    </span>
                    <span className="text-sm font-medium tabular-nums text-slate-700">
                      {formatCompact(piece.value)}
                    </span>
                  </button>
                </li>
              );
            })}
          </ol>
        </section>
      )}
    </div>
  );
}

function Comparison({ recommendation, loading }: { recommendation: PlanRecommendation; loading: boolean }) {
  const { base_k1: base, avoided_recommended: model, avoided_age: age } = recommendation;
  const rows = [
    { label: "Препоръка (модел)", km: recommendation.recommended_km, value: model, color: PLAN_COLORS.recommended },
    { label: "Само по възраст", km: recommendation.age_km, value: age, color: PLAN_COLORS.age }
  ];
  const ratio = age > 0 ? model / age : null;

  return (
    <div className={`rounded-xl bg-slate-50 px-3 py-2.5 ring-1 ring-slate-200/70 ${loading ? "opacity-60" : ""}`}>
      <div className="text-[11px] font-medium uppercase tracking-wide text-slate-500">
        Избегнати жители-часове без отопление (К1)
      </div>
      <div className="mt-2 space-y-2">
        {rows.map((row) => (
          <div key={row.label}>
            <div className="flex justify-between text-sm">
              <span className="text-slate-700">
                {row.label} <span className="text-xs text-slate-400">{formatNumber(row.km)} км</span>
              </span>
              <span className="font-semibold tabular-nums text-slate-900">
                {formatCompact(row.value)} <span className="text-xs font-normal text-slate-500">/ год.</span>
              </span>
            </div>
            <div className="mt-1 h-1.5 rounded-full bg-slate-200">
              <div
                className="h-1.5 rounded-full"
                style={{ width: `${Math.min(100, (row.value / Math.max(model, age, 1)) * 100)}%`, backgroundColor: row.color }}
              />
            </div>
          </div>
        ))}
      </div>
      <div className="mt-2 text-xs text-slate-500">
        {formatPercent(model / Math.max(base, 1), 1)} от очакваните {formatCompact(base)} жители-часа годишно
        {ratio !== null && ratio >= 1.25 && (
          <>
            {" · "}
            <span className="font-medium text-emerald-700">{ratio.toFixed(1).replace(".", ",")} пъти повече от подмяната по възраст</span>
          </>
        )}
      </div>
    </div>
  );
}

function Backtest({ backtest, cutoff }: { backtest: Record<string, PlanBacktest>; cutoff: string }) {
  return (
    <details className="group rounded-xl px-3 py-2 ring-1 ring-slate-200/70">
      <summary className="cursor-pointer list-none text-xs text-slate-600">
        <span className="font-medium text-slate-700">Проверка на реални аварии</span> · отложен период от {cutoff}
        <span className="float-right text-slate-400 group-open:rotate-180">▾</span>
      </summary>
      <table className="mt-2 w-full text-xs tabular-nums">
        <thead className="text-slate-500">
          <tr>
            <th className="text-left font-normal">Бюджет</th>
            <th className="text-right font-normal">Модел</th>
            <th className="text-right font-normal">История</th>
            <th className="text-right font-normal">Възраст</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(backtest).map(([km, result]) => (
            <tr key={km}>
              <td>{km} км</td>
              <td className="text-right font-semibold text-violet-700">{formatPercent(result.recommended, 1)}</td>
              <td className="text-right">{formatPercent(result.history, 1)}</td>
              <td className="text-right">{formatPercent(result.age, 1)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-[11px] leading-snug text-slate-500">
        Дял от реалните жители-часове на авариите след {cutoff}, които планът, направен с данните до тази
        дата, би избегнал. Броят се само аварии на до 100 м от подменената тръба.
      </p>
    </details>
  );
}
