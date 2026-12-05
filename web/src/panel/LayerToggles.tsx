import type { LayerGroup } from "../map/mapLayers";

const LABELS: Record<LayerGroup, string> = {
  outages: "Прекъсвания",
  risk: "Риск от аварии",
  districts: "Райони",
  network: "Топлопреносна мрежа",
  plan: "План за подмяна"
};

interface LayerTogglesProps {
  visible: Record<LayerGroup, boolean>;
  onToggle: (group: LayerGroup) => void;
}

export default function LayerToggles({ visible, onToggle }: LayerTogglesProps) {
  return (
    <div className="flex flex-wrap gap-1.5">
      {(Object.keys(LABELS) as LayerGroup[]).map((group) => (
        <button
          key={group}
          type="button"
          onClick={() => onToggle(group)}
          aria-pressed={visible[group]}
          className={`rounded-full px-3 py-1 text-xs font-medium ring-1 transition ${
            visible[group]
              ? "bg-slate-900 text-white ring-slate-900"
              : "bg-white text-slate-600 ring-slate-300 hover:bg-slate-50"
          }`}
        >
          {LABELS[group]}
        </button>
      ))}
    </div>
  );
}
