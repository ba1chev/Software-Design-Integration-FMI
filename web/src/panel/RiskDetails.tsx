import type { RiskProperties } from "../api/types";
import { formatNumber } from "../format";
import { FEATURE_LABELS } from "../labels";

interface RiskDetailsProps {
  cell: RiskProperties;
  onClose: () => void;
}

// Facts about the cell, shown next to the factors.
const CONTEXT = ["heated_dwellings", "residents", "built_year", "trunk_distance_m"];

function formatValue(feature: string, value: number | null): string {
  if (value === null) {
    return "—";
  }
  if (feature === "built_year") {
    return String(Math.round(value));
  }
  if (feature === "heated_before_1970") {
    return `${Math.round(value * 100)} %`;
  }
  const unit = FEATURE_LABELS[feature]?.unit;
  const rounded = Number.isInteger(value) ? formatNumber(value) : value.toFixed(1).replace(".", ",");
  return unit ? `${rounded} ${unit}` : rounded;
}

export default function RiskDetails({ cell, onClose }: RiskDetailsProps) {
  const strongest = Math.max(...cell.factors.map((factor) => Math.abs(factor.contribution)), 0.01);

  return (
    <div className="space-y-4 px-4 py-3">
      <div className="flex items-start justify-between gap-2">
        <div>
          <div className="text-xs font-medium text-slate-500">
            Клетка 500 × 500 м{cell.district ? ` · район ${cell.district}` : ""}
          </div>
          <h2 className="mt-1 text-base font-semibold text-slate-900">
            Риск от авария: по-висок от {Math.round(cell.percentile)} % от клетките
          </h2>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="rounded-lg px-2 py-1 text-sm text-slate-500 hover:bg-slate-100"
          aria-label="Затвори"
        >
          ✕
        </button>
      </div>

      {cell.top && (
        <div className="rounded-lg bg-red-50 px-3 py-2 text-xs text-red-800">
          Сред най-рисковите 20 % клетки, по които се мери К3.
        </div>
      )}

      <div>
        <div className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Какво определя риска
        </div>
        <ul className="mt-2 space-y-2">
          {cell.factors.map((factor) => {
            const up = factor.contribution > 0;
            const width = `${Math.round((Math.abs(factor.contribution) / strongest) * 100)}%`;
            return (
              <li key={factor.feature} className="text-sm">
                <div className="flex justify-between gap-2">
                  <span className="text-slate-700">{FEATURE_LABELS[factor.feature]?.label ?? factor.feature}</span>
                  <span className="tabular-nums text-slate-500">{formatValue(factor.feature, factor.value)}</span>
                </div>
                <div className="mt-1 flex items-center gap-2">
                  <div className="h-1.5 flex-1 rounded-full bg-slate-100">
                    <div
                      className={`h-1.5 rounded-full ${up ? "bg-red-500" : "bg-emerald-500"}`}
                      style={{ width }}
                    />
                  </div>
                  <span className={`w-14 text-right text-xs ${up ? "text-red-700" : "text-emerald-700"}`}>
                    {up ? "↑ риск" : "↓ риск"}
                  </span>
                </div>
              </li>
            );
          })}
        </ul>
      </div>

      <dl className="grid grid-cols-2 gap-x-3 gap-y-2 border-t border-slate-100 pt-3 text-sm">
        {CONTEXT.map((feature) => (
          <div key={feature} className="contents">
            <dt className="text-slate-500">{FEATURE_LABELS[feature].label}</dt>
            <dd className="text-right tabular-nums">{formatValue(feature, cell.features[feature] ?? null)}</dd>
          </div>
        ))}
      </dl>
      <p className="text-xs text-slate-400">
        Обясненията са SHAP стойности на модела (LightGBM, TreeSHAP).
      </p>
    </div>
  );
}
