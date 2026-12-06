import type { ModelRun, PlanBacktest, PlanRecommendation } from "../api/types";
import { formatCompact, formatNumber, formatPercent } from "../format";
import { FEATURE_LABELS, PIPE_LABELS, PLAN_COLORS } from "../labels";
import { exports } from "../api/client";
import Eyebrow from "../ui/Eyebrow";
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
    <div className="animate-rise space-y-6 p-5">
      <section className="space-y-3">
        <div>
          <div className="flex items-end justify-between">
            <label htmlFor="budget">
              <Eyebrow>Бюджет за подмяна</Eyebrow>
            </label>
            <span className="font-display text-2xl leading-none font-semibold text-amber glow-amber">
              {budgetKm} <span className="font-sans text-sm font-normal text-mist">км</span>
            </span>
          </div>
          <input
            id="budget"
            type="range"
            min={1}
            max={MAX_BUDGET_KM}
            value={budgetKm}
            onChange={(event) => onBudget(Number(event.target.value))}
            className="mt-3 w-full"
          />
          <div className="flex justify-between text-[10px] text-faint">
            <span>1 км</span>
            <span>от ~200 км магистрални тръби</span>
            <span>{MAX_BUDGET_KM} км</span>
          </div>
        </div>

        {recommendation ? (
          <Comparison recommendation={recommendation} loading={loading} />
        ) : (
          <div className="tile h-32 animate-pulse" />
        )}
        {backtest && cutoff && <Backtest backtest={backtest} cutoff={cutoff} />}
      </section>

      <ScenarioCard recommendation={recommendation} />

      <RepairWindows districts={districts} />

      {recommendation && (
        <section>
          <div className="flex items-center justify-between pb-2">
            <Eyebrow>Препоръчани участъци</Eyebrow>
            <span className="flex items-center gap-2 text-[11px] text-faint">
              жители-часове / год.
              <ExportLink href={exports.recommendations(budgetKm)}>CSV</ExportLink>
            </span>
          </div>
          <ol className="space-y-1">
            {recommendation.recommended.map((piece, index) => {
              const factor = piece.factors[0];
              const selected = piece.id === selectedId;
              return (
                <li key={piece.id}>
                  <button
                    type="button"
                    onClick={() => onSelect(piece.id)}
                    className={`flex w-full items-center gap-3 rounded-2xl px-3 py-2 text-left transition ${
                      selected ? "bg-mint/10 ring-1 ring-mint/30" : "bg-white/[0.035] hover:bg-white/[0.07]"
                    }`}
                  >
                    <span className="w-5 text-right font-mono text-xs text-mint">{index + 1}</span>
                    <span className="min-w-0 flex-1">
                      <span className="block text-sm">
                        {formatNumber(piece.length_m)} м {PIPE_LABELS[piece.kind]}
                        <span className="text-faint"> · P{Math.round(piece.percentile)}</span>
                      </span>
                      <span className="block truncate text-xs text-dim">
                        {piece.district ? `${piece.district} · ` : ""}
                        {factor ? FEATURE_LABELS[factor.feature]?.label ?? factor.feature : "—"}
                        {piece.built_year ? ` · сгради от ${Math.round(piece.built_year)} г.` : ""}
                      </span>
                    </span>
                    <span className="font-mono text-sm tabular-nums">{formatCompact(piece.value)}</span>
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
    { label: "Препоръка на модела", km: recommendation.recommended_km, value: model, color: PLAN_COLORS.recommended },
    { label: "Само по възраст", km: recommendation.age_km, value: age, color: PLAN_COLORS.age }
  ];
  const ratio = age > 0 ? model / age : null;

  return (
    <div className={`tile p-3.5 transition ${loading ? "opacity-60" : ""}`}>
      <div className="text-xs text-mist">Избегнати жители-часове без парно годишно · К1</div>
      {ratio !== null && ratio >= 1.25 && (
        <div className="mt-2 font-display text-2xl leading-tight font-semibold text-mint">
          ×{ratio.toFixed(1).replace(".", ",")}{" "}
          <span className="font-sans text-sm font-normal text-mist">спрямо подмяната по възраст</span>
        </div>
      )}
      <div className="mt-3 space-y-3">
        {rows.map((row) => (
          <div key={row.label}>
            <div className="flex justify-between text-sm">
              <span>
                {row.label} <span className="text-xs text-faint">{formatNumber(row.km)} км</span>
              </span>
              <span className="font-mono tabular-nums">{formatCompact(row.value)}</span>
            </div>
            <div className="mt-1.5 h-2 rounded-full bg-white/5">
              <div
                className="h-2 rounded-full transition-[width] duration-500"
                style={{
                  width: `${Math.min(100, (row.value / Math.max(model, age, 1)) * 100)}%`,
                  backgroundColor: row.color,
                  boxShadow: row.color === PLAN_COLORS.recommended ? `0 0 12px ${row.color}` : undefined
                }}
              />
            </div>
          </div>
        ))}
      </div>
      <div className="mt-3 text-xs text-dim">
        {formatPercent(model / Math.max(base, 1), 1)} от очакваните {formatCompact(base)} жители-часа годишно
      </div>
    </div>
  );
}

function Backtest({ backtest, cutoff }: { backtest: Record<string, PlanBacktest>; cutoff: string }) {
  return (
    <details className="group tile px-3.5 py-2.5">
      <summary className="cursor-pointer list-none text-xs text-mist">
        <span className="font-medium text-ink">Проверка на реални аварии</span> · отложен период от {cutoff}
        <span className="float-right text-dim transition group-open:rotate-180">▾</span>
      </summary>
      <table className="mt-2.5 w-full font-mono text-xs tabular-nums">
        <thead className="text-dim">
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
              <td className="text-right text-mint">{formatPercent(result.recommended, 1)}</td>
              <td className="text-right text-mist">{formatPercent(result.history, 1)}</td>
              <td className="text-right text-mist">{formatPercent(result.age, 1)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-[11px] leading-snug text-faint">
        Дял от реалните жители-часове на авариите след {cutoff}, които планът, направен с данните до тази
        дата, би избегнал. Броят се само аварии на до 100 м от подменената тръба.
      </p>
    </details>
  );
}
