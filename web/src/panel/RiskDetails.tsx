import type { RiskProperties } from "../api/types";
import { formatNumber } from "../format";
import { FEATURE_LABELS } from "../labels";
import CloseButton from "../ui/CloseButton";
import Eyebrow from "../ui/Eyebrow";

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
  const percentile = Math.round(cell.percentile);

  return (
    <div className="animate-rise space-y-4 p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="text-xs text-amber">
            Клетка 500 × 500 м{cell.district ? ` · район ${cell.district}` : ""}
          </div>
          <h2 className="mt-1.5 font-display text-lg leading-tight font-semibold">
            Рискът е по-висок от {percentile} % от клетките
          </h2>
        </div>
        <CloseButton onClick={onClose} />
      </div>

      <div className="tile p-3.5">
        <div className="flex items-baseline justify-between">
          <span className="font-display text-3xl font-semibold text-neon">P{percentile}</span>
          {cell.top && <span className="text-xs text-pink-200">в топ 20 % · по тях се мери К3</span>}
        </div>
        <div className="relative mt-3 h-2 rounded-full bg-linear-to-r from-white/5 via-amber to-neon">
          <span
            className="absolute -top-1 size-4 -translate-x-1/2 rounded-full border-2 border-night bg-ink shadow-[0_0_12px_white]"
            style={{ left: `${percentile}%` }}
          />
        </div>
      </div>

      <div>
        <Eyebrow>Какво определя риска</Eyebrow>
        <ul className="mt-2.5 space-y-2.5">
          {cell.factors.map((factor) => {
            const up = factor.contribution > 0;
            const width = `${Math.round((Math.abs(factor.contribution) / strongest) * 100)}%`;
            return (
              <li key={factor.feature} className="text-sm">
                <div className="flex justify-between gap-2">
                  <span>{FEATURE_LABELS[factor.feature]?.label ?? factor.feature}</span>
                  <span className="font-mono text-xs text-dim tabular-nums">{formatValue(factor.feature, factor.value)}</span>
                </div>
                <div className="mt-1 flex items-center gap-2">
                  <div className="h-1.5 flex-1 rounded-full bg-white/5">
                    <div
                      className={`h-1.5 rounded-full ${up ? "bg-linear-to-r from-amber to-neon" : "bg-mint"}`}
                      style={{ width }}
                    />
                  </div>
                  <span className={`w-14 text-right text-xs ${up ? "text-pink-300" : "text-mint"}`}>
                    {up ? "↑ риск" : "↓ риск"}
                  </span>
                </div>
              </li>
            );
          })}
        </ul>
      </div>

      <dl className="tile grid grid-cols-2 gap-x-3 gap-y-2 p-3.5 text-sm">
        {CONTEXT.map((feature) => (
          <div key={feature} className="contents">
            <dt className="text-dim">{FEATURE_LABELS[feature].label}</dt>
            <dd className="text-right font-mono tabular-nums">{formatValue(feature, cell.features[feature] ?? null)}</dd>
          </div>
        ))}
      </dl>
      <p className="text-[11px] text-faint">Обясненията са SHAP стойности на модела (LightGBM, TreeSHAP).</p>
    </div>
  );
}
